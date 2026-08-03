from odoo import api, fields, models

class HrEmployee(models.Model):

    _inherit = 'hr.employee'

    role = fields.Selection(
        selection=[
            ('waiter', 'Waiter'),
            ('cook', 'Cook'),
            ('other', 'Other'),
        ],
        string="Cafe Role",
    )
    cafe_order_ids = fields.One2many(
        'rest.order', 'waiter_id', string="Cafe Orders"
    )
    active_order_count = fields.Integer(
        string="Active Orders", compute='_compute_active_order_count'
    )

    @api.depends('cafe_order_ids.state')
    def _compute_active_order_count(self):
        for employee in self:
            employee.active_order_count = len(
                employee.cafe_order_ids.filtered(
                    lambda o: o.state not in ('paid', 'cancelled')
                )
            )

    def action_view_active_orders(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': "Active Orders",
            'res_model': 'rest.order',
            'view_mode': 'kanban,list,form',
            'domain': [
                ('waiter_id', '=', self.id),
                ('state', 'not in', ('paid', 'cancelled')),
            ],
        }
