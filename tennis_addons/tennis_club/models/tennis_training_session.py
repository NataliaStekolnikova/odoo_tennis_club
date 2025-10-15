# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TennisTrainingSession(models.Model):
    """Tennis Training Session."""
    
    _name = "tennis.training.session"
    _description = "Tennis Training Session"
    _order = "date desc, time_from desc"

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        readonly=True,
        default="New"
    )
    
    center_id = fields.Many2one(
        comodel_name="tennis.center",
        string="Center",
        required=True,
        help="Tennis center"
    )
    
    court_id = fields.Many2one(
        comodel_name="tennis.court",
        string="Court",
        required=True,
        domain="[('center_id', '=', center_id)]",
        help="Tennis court"
    )
    
    trainer_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Trainer",
        required=True,
        domain="[('is_trainer', '=', True)]",
        help="Trainer"
    )
    
    client_ids = fields.Many2many(
        comodel_name="res.partner",
        relation="training_session_client_rel",
        column1="session_id",
        column2="client_id",
        string="Clients",
        domain="[('is_client', '=', True)]",
        help="Training clients"
    )
    
    training_type_id = fields.Many2one(
        comodel_name="tennis.training.type",
        string="Training Type",
        required=True,
        help="Type of training"
    )
    
    date = fields.Date(
        string="Date",
        required=True,
        default=fields.Date.context_today,
        help="Training date"
    )
    
    time_from = fields.Datetime(
        string="Start Time",
        required=True,
        help="Training start time"
    )
    
    time_to = fields.Datetime(
        string="End Time",
        required=True,
        help="Training end time"
    )
    
    duration = fields.Float(
        string="Duration (hours)",
        compute="_compute_duration",
        store=True,
        help="Training duration in hours"
    )
    
    price = fields.Monetary(
        string="Price",
        currency_field="currency_id",
        help="Training price"
    )
    
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        default=lambda self: self.env.company.currency_id
    )
    
    status = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("completed", "Completed"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        help="Training session status"
    )
    
    payment_status = fields.Selection(
        selection=[
            ("unpaid", "Unpaid"),
            ("partial", "Partially Paid"),
            ("paid", "Paid"),
        ],
        string="Payment Status",
        default="unpaid",
        required=True,
        help="Payment status"
    )
    
    notes = fields.Text(
        string="Notes",
        help="Additional notes"
    )
    
    _sql_constraints = [
        (
            "check_time_order",
            "CHECK(time_to > time_from)",
            "End time must be after start time!"
        ),
    ]
    
    @api.model
    def create(self, vals):
        """Generate sequence number."""
        if vals.get("name", "New") == "New":
            vals["name"] = self.env["ir.sequence"].next_by_code("tennis.training.session") or "New"
        return super().create(vals)
    
    @api.depends("time_from", "time_to")
    def _compute_duration(self):
        """Compute training duration in hours."""
        for session in self:
            if session.time_from and session.time_to:
                delta = session.time_to - session.time_from
                session.duration = delta.total_seconds() / 3600
            else:
                session.duration = 0.0
    
    @api.constrains("time_from", "time_to", "date")
    def _check_times(self):
        """Validate times are on the same date."""
        for session in self:
            if session.time_from.date() != session.date:
                raise ValidationError("Start time must be on the selected date!")
            if session.time_to.date() != session.date:
                raise ValidationError("End time must be on the selected date!")
            if session.time_from >= session.time_to:
                raise ValidationError("End time must be after start time!")
    
    @api.constrains("client_ids", "training_type_id")
    def _check_client_count(self):
        """Validate number of clients matches training type."""
        for session in self:
            client_count = len(session.client_ids)
            if session.training_type_id:
                if client_count < session.training_type_id.min_clients:
                    raise ValidationError(
                        f"Minimum {session.training_type_id.min_clients} clients required for {session.training_type_id.name}!"
                    )
                if client_count > session.training_type_id.max_clients:
                    raise ValidationError(
                        f"Maximum {session.training_type_id.max_clients} clients allowed for {session.training_type_id.name}!"
                    )
    
    @api.constrains("court_id", "date", "time_from", "time_to")
    def _check_court_availability(self):
        """Check court is not already booked."""
        for session in self:
            overlapping = self.search([
                ("court_id", "=", session.court_id.id),
                ("date", "=", session.date),
                ("status", "in", ["draft", "confirmed"]),
                ("id", "!=", session.id),
                "|",
                "&", ("time_from", "<=", session.time_from), ("time_to", ">", session.time_from),
                "&", ("time_from", "<", session.time_to), ("time_to", ">=", session.time_to),
            ])
            if overlapping:
                raise ValidationError(
                    f"Court {session.court_id.name} is already booked at this time!"
                )
