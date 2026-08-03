from odoo import fields, models


class RestIngredient(models.Model):

    _name = 'rest.ingredient'
    _description = 'Cafe Ingredient'
    _order = 'name'

    name = fields.Char(required=True, translate=True)
    uom = fields.Selection(
        selection=[
            ('g', 'Grams'),
            ('kg', 'Kilograms'),
            ('ml', 'Milliliters'),
            ('l', 'Liters'),
            ('unit', 'Units'),
        ],
        string="Unit of Measure",
        required=True,
        default='g',
    )
    active = fields.Boolean(default=True)

    _name_uniq = models.Constraint(
        'unique(name)',
        "An ingredient with this name already exists.",
    )
