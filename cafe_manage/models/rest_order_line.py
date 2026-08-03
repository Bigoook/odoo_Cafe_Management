from odoo import api, fields, models


class RestOrderLine(models.Model):

    _name = 'rest.order.line'
    _description = 'Cafe Order Line'

    order_id = fields.Many2one(
        'rest.order', string="Order", required=True, ondelete='cascade'
    )
    dish_id = fields.Many2one('rest.dish', string="Dish", required=True)
    qty = fields.Float(string="Quantity", default=1.0, required=True)
    price_unit = fields.Float(string="Unit Price", digits=(16, 2))
    price_subtotal = fields.Float(
        string="Subtotal", compute='_compute_price_subtotal', store=True,
        digits=(16, 2),
    )
    check_number = fields.Integer(
        string="Check #", default=1,
        help="Number of the receipt this line is assigned to when the bill is split.",
    )

    @api.depends('qty', 'price_unit')
    def _compute_price_subtotal(self):
        for line in self:
            line.price_subtotal = line.qty * line.price_unit

    @api.onchange('dish_id')
    def _onchange_dish_id(self):
        if self.dish_id:
            self.price_unit = self.dish_id.price
