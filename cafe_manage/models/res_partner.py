from odoo import api, fields, models

VIP_THRESHOLD = 100


class ResPartner(models.Model):

    _inherit = 'res.partner'

    loyalty_points = fields.Integer(
        default=0, groups='cafe_manage.group_cafe_admin'
    )
    is_vip = fields.Boolean(
        string="VIP Customer", compute='_compute_is_vip', store=True,
        groups='cafe_manage.group_cafe_admin',
    )
    cafe_order_ids = fields.One2many(
        'rest.order', 'partner_id', string="Cafe Orders"
    )
    cafe_order_count = fields.Integer(
        string="Cafe Orders Count", compute='_compute_cafe_order_count'
    )

    @api.depends('loyalty_points')
    def _compute_is_vip(self):
        for partner in self:
            partner.is_vip = partner.loyalty_points >= VIP_THRESHOLD

    @api.depends('cafe_order_ids')
    def _compute_cafe_order_count(self):
        for partner in self:
            partner.cafe_order_count = len(partner.cafe_order_ids)

    def add_loyalty_points(self, amount):
        """Accrue loyalty points: 1 point for every 10 UAH of the paid amount.

        The field is restricted to the Cafe / Administrator group, so the
        write is done with sudo(): the flow is triggered by a trusted order
        state transition while the waiter must not be able to edit points
        manually.

        :param amount: the paid order amount (float)
        """
        for partner in self:
            points = int(amount // 10)
            if points:
                partner.sudo().loyalty_points += points

    def action_view_cafe_orders(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': "Cafe Orders",
            'res_model': 'rest.order',
            'view_mode': 'kanban,list,form',
            'domain': [('partner_id', '=', self.id)],
        }
