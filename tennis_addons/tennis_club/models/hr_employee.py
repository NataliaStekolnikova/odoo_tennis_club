# -*- coding: utf-8 -*-

from odoo import fields, models


class HrEmployee(models.Model):
    """Extend HR Employee for Tennis Trainers."""
    
    _inherit = "hr.employee"

    is_trainer = fields.Boolean(
        string="Is Trainer",
        default=False,
        help="Check if this employee is a tennis trainer"
    )
    
    training_type_ids = fields.Many2many(
        comodel_name="tennis.training.type",
        relation="trainer_training_type_rel",
        column1="trainer_id",
        column2="training_type_id",
        string="Training Types",
        help="Types of training this trainer can conduct"
    )
    
    hourly_rate = fields.Monetary(
        string="Hourly Rate",
        currency_field="currency_id",
        help="Trainer's hourly rate"
    )
    
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        default=lambda self: self.env.company.currency_id
    )
    
    trainer_notes = fields.Text(
        string="Trainer Notes",
        help="Additional information about the trainer"
    )
    
    availability_ids = fields.One2many(
        comodel_name="tennis.trainer.availability",
        inverse_name="trainer_id",
        string="Availability",
        help="Trainer availability schedule"
    )
