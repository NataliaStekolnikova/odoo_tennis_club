# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TennisCenterWorkingHours(models.Model):
    """Tennis Center Working Hours model."""
    
    _name = "tennis.center.working.hours"
    _description = "Tennis Center Working Hours"
    _order = "center_id, day_of_week, time_from"

    center_id = fields.Many2one(
        comodel_name="tennis.center",
        string="Center",
        required=True,
        ondelete="cascade",
        help="Tennis center"
    )
    
    day_of_week = fields.Selection(
        selection=[
            ("0", "Monday"),
            ("1", "Tuesday"),
            ("2", "Wednesday"),
            ("3", "Thursday"),
            ("4", "Friday"),
            ("5", "Saturday"),
            ("6", "Sunday"),
        ],
        string="Day of Week",
        required=True,
        help="Day of the week"
    )
    
    time_from = fields.Float(
        string="From",
        required=True,
        help="Opening time (e.g., 9.0 for 9:00, 13.5 for 13:30)"
    )
    
    time_to = fields.Float(
        string="To",
        required=True,
        help="Closing time (e.g., 21.0 for 21:00, 18.5 for 18:30)"
    )
    
    is_closed = fields.Boolean(
        string="Closed",
        default=False,
        help="Center is closed on this day"
    )
    
    _sql_constraints = [
        (
            "unique_center_day",
            "UNIQUE(center_id, day_of_week)",
            "Working hours for this day already exist!"
        ),
    ]
    
    @api.constrains("time_from", "time_to")
    def _check_times(self):
        """Validate opening and closing times."""
        for record in self:
            if not record.is_closed:
                if record.time_from < 0 or record.time_from >= 24:
                    raise ValidationError("Opening time must be between 0:00 and 23:59!")
                if record.time_to < 0 or record.time_to >= 24:
                    raise ValidationError("Closing time must be between 0:00 and 23:59!")
                if record.time_from >= record.time_to:
                    raise ValidationError("Closing time must be after opening time!")
    
    def name_get(self):
        """Custom display name."""
        result = []
        days = dict(self._fields["day_of_week"].selection)
        for record in self:
            if record.is_closed:
                name = f"{record.center_id.name} - {days[record.day_of_week]}: Closed"
            else:
                name = f"{record.center_id.name} - {days[record.day_of_week]}: {record.time_from:05.2f}-{record.time_to:05.2f}"
            result.append((record.id, name))
        return result
