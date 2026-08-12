from odoo import api, fields, models


class RestTable(models.Model):
    _name = 'rest.table'
    _description = 'Cafe Table'
    _order = 'number'
    _rec_name = 'number'

    number = fields.Integer(string='Table Number', required=True)
    seats = fields.Integer(default=2)
    active = fields.Boolean(default=True)

    _number_uniq = models.Constraint(
        'unique(number)',
        'A table with this number already exists.',
    )

    @api.depends('number')
    def _compute_display_name(self):
        for record in self:
            record.display_name = f'{self.env._("Table")} {record.number}'
