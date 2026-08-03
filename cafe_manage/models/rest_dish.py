from odoo import api, fields, models


class RestDish(models.Model):

    _name = 'rest.dish'
    _description = 'Cafe Dish'
    _order = 'category, name'

    name = fields.Char(required=True, translate=True)
    price = fields.Float(required=True, digits=(16, 2))
    category = fields.Selection(
        selection=[
            ('starter', 'Starter'),
            ('main', 'Main Course'),
            ('dessert', 'Dessert'),
            ('drink', 'Drink'),
        ],
        string="Category",
        required=True,
        default='main',
    )
    active = fields.Boolean(default=True)
    recipe_line_ids = fields.One2many(
        'rest.recipe.line', 'dish_id', string="Recipe Lines"
    )
    order_line_count = fields.Integer(
        string="Times Ordered", compute='_compute_order_line_count'
    )

    @api.depends()
    def _compute_order_line_count(self):
        line_model = self.env['rest.order.line']
        for dish in self:
            dish.order_line_count = line_model.search_count(
                [('dish_id', '=', dish.id)]
            )

    def action_view_orders(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': "Orders",
            'res_model': 'rest.order.line',
            'view_mode': 'list,form',
            'domain': [('dish_id', '=', self.id)],
        }
