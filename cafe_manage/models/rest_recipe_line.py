from odoo import api, fields, models


class RestRecipeLine(models.Model):
    _name = 'rest.recipe.line'
    _description = 'Cafe Recipe Line'

    name = fields.Char(string='Name', compute='_compute_name', store=True)
    dish_id = fields.Many2one('rest.dish', string='Dish', required=True, ondelete='cascade')
    ingredient_id = fields.Many2one('rest.ingredient', string='Ingredient', required=True, ondelete='restrict')
    qty = fields.Float(string='Quantity', required=True, default=1.0)
    uom = fields.Selection(related='ingredient_id.uom', string='Unit of Measure', readonly=True)

    @api.depends('dish_id.name', 'ingredient_id.name')
    def _compute_name(self):
        for line in self:
            line.name = f'{line.dish_id.name}: {line.ingredient_id.name}'

    _dish_ingredient_uniq = models.Constraint(
        'unique(dish_id, ingredient_id)',
        "This ingredient is already part of the dish's recipe.",
    )
