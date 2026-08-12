from odoo import api, fields, models
from odoo.exceptions import UserError


class RestOrderLine(models.Model):
    _name = 'rest.order.line'
    _description = 'Cafe Order Line'

    name = fields.Char(string='Name', compute='_compute_name', store=True)
    order_id = fields.Many2one('rest.order', string='Order', required=True, ondelete='cascade')
    dish_id = fields.Many2one('rest.dish', string='Dish', required=True)
    qty = fields.Float(string='Quantity', default=1.0, required=True)
    price_unit = fields.Float(string='Unit Price', digits=(16, 2))
    price_subtotal = fields.Float(
        string='Subtotal',
        compute='_compute_price_subtotal',
        store=True,
        digits=(16, 2),
    )
    check_number = fields.Integer(
        string='Check #',
        default=1,
        help='Number of the receipt this line is assigned to when the bill is split.',
    )

    @api.depends('dish_id.name', 'qty')
    def _compute_name(self):
        for line in self:
            line.name = f'{line.qty} x {line.dish_id.name}'

    @api.depends('qty', 'price_unit')
    def _compute_price_subtotal(self):
        for line in self:
            line.price_subtotal = line.qty * line.price_unit

    @api.onchange('dish_id')
    def _onchange_dish_id(self):
        if self.dish_id:
            self.price_unit = self.dish_id.price

    def _check_order_not_paid(self):
        paid_orders = self.order_id.filtered(lambda o: o.state == 'paid')
        if paid_orders:
            raise UserError(
                self.env._(
                    'Lines of the paid order %(name)s cannot be modified.',
                    name=paid_orders[0].name,
                )
            )

    @api.model_create_multi
    def create(self, vals_list):
        if 'install_demo' in self.env.context:
            return super().create(vals_list)
        for vals in vals_list:
            if vals.get('order_id'):
                order = self.env['rest.order'].browse(vals['order_id'])
                if order.state == 'paid':
                    raise UserError(
                        self.env._(
                            'Lines of the paid order %(name)s cannot be added.',
                            name=order.name,
                        )
                    )
        return super().create(vals_list)

    def write(self, vals):
        self._check_order_not_paid()
        return super().write(vals)

    def unlink(self):
        self._check_order_not_paid()
        return super().unlink()
