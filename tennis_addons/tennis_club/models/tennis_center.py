# -*- coding: utf-8 -*-

import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TennisCenter(models.Model):
    """Sports Center model."""
    
    _name = "tennis.center"
    _description = "Sports Center"
    _order = "name"

    name = fields.Char(
        string="Name",
        required=True,
        help="Sports center name"
    )
    
    code = fields.Char(
        string="Code",
        help="Unique code for the center"
    )
    
    address = fields.Text(
        string="Address",
        help="Physical address"
    )
    
    phone = fields.Char(
        string="Phone"
    )
    
    email = fields.Char(
        string="Email"
    )
    
    active = fields.Boolean(
        string="Active",
        default=True
    )
    
    manager_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Manager",
        help="Center manager"
    )
    
    court_ids = fields.One2many(
        comodel_name="tennis.court",
        inverse_name="center_id",
        string="Courts",
        help="Courts in this center"
    )
    
    court_count = fields.Integer(
        string="Courts Count",
        compute="_compute_court_count"
    )
    
    working_hours_ids = fields.One2many(
        comodel_name="tennis.center.working.hours",
        inverse_name="center_id",
        string="Working Hours",
        help="Center working hours by day"
    )
    
    notes = fields.Text(
        string="Notes"
    )
    
    _sql_constraints = [
        ("code_unique", "UNIQUE(code)", "Code must be unique!"),
    ]

    @api.depends("court_ids")
    def _compute_court_count(self):
        """Compute number of courts in the center."""
        for center in self:
            center.court_count = len(center.court_ids)
    
    @api.constrains("email")
    def _check_email(self):
        """Validate email format."""
        for record in self:
            if record.email:
                email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
                if not re.match(email_pattern, record.email):
                    raise ValidationError("Invalid email format! Please enter a valid email address.")
    
    @api.constrains("phone")
    def _check_phone(self):
        """Validate phone format."""
        for record in self:
            if record.phone:
                digits_only = re.sub(r"[^\d]", "", record.phone)
                if len(digits_only) < 10:
                    raise ValidationError("Phone number must contain at least 10 digits!")
