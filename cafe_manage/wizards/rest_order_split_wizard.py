from odoo import api, fields, models
from odoo.exceptions import UserError


class RestOrderSplitWizard(models.TransientModel):
    """Wizard for splitting an order bill into several new receipts.

    Two modes:
      * equal  — each line is proportionally divided among guest_count guests,
                 guest_count new orders are created;
      * manual — the user manually assigns each line to a new receipt number
                 (via wizard lines), lines are grouped by receipt number
                 and form separate orders.
    """

    _name = 'rest.order.split.wizard'
    _description = 'Split Cafe Order Bill'

    order_id = fields.Many2one('rest.order', string='Order', required=True)
    mode = fields.Selection(
        selection=[('equal', 'Equally Between Guests'), ('manual', 'Manually by Line')],
        string='Split Mode',
        default='equal',
        required=True,
    )
    guest_count = fields.Integer(string='Number of Guests', default=2)
    line_ids = fields.One2many('rest.order.split.wizard.line', 'wizard_id', string='Lines')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        order_id = res.get('order_id') or self.env.context.get('default_order_id')
        if order_id:
            order = self.env['rest.order'].browse(order_id)
            res['line_ids'] = [
                fields.Command.create(
                    {
                        'order_line_id': line.id,
                        'check_number': 1,
                    }
                )
                for line in order.order_line_ids
            ]
        return res

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['line_ids'] = self._clean_line_commands(vals.get('line_ids'))
        return super().create(vals_list)

    def write(self, vals):
        if 'line_ids' in vals:
            vals = dict(vals)
            vals['line_ids'] = self._clean_line_commands(vals.get('line_ids'))
        return super().write(vals)

    def _clean_line_commands(self, commands):
        if not commands:
            return commands
        return [cmd for cmd in commands if cmd[0] != 0 or cmd[2].get('order_line_id')]

    def action_split(self):
        self.ensure_one()
        order = self.order_id
        if not order.order_line_ids:
            raise UserError(self.env._('The order has no lines to split.'))

        if self.mode == 'equal':
            self._split_equal(order)
        else:
            self._split_manual(order)

        order.write({'state': 'cancelled'})
        return {'type': 'ir.actions.act_window_close'}

    def _split_equal(self, order):
        if self.guest_count < 1:
            raise UserError(self.env._('Number of guests must be at least 1.'))

        order_model = self.env['rest.order']
        for _guest in range(self.guest_count):
            new_lines = [
                (
                    0,
                    0,
                    {
                        'dish_id': line.dish_id.id,
                        'qty': line.qty / self.guest_count,
                        'price_unit': line.price_unit,
                    },
                )
                for line in order.order_line_ids
            ]
            order_model.create(
                {
                    'table_id': order.table_id.id,
                    'partner_id': order.partner_id.id,
                    'waiter_id': order.waiter_id.id,
                    'tip_percent': order.tip_percent,
                    'vat_percent': order.vat_percent,
                    'split_from_id': order.id,
                    'state': order.state,
                    'order_line_ids': new_lines,
                }
            )

    def _split_manual(self, order):
        if not self.line_ids:
            raise UserError(self.env._('No lines to split.'))
        if any(not line.order_line_id for line in self.line_ids):
            raise UserError(self.env._('Every split line must reference an order line.'))

        check_numbers = sorted(set(self.line_ids.mapped('check_number')))
        order_model = self.env['rest.order']
        for check_number in check_numbers:
            wizard_lines = self.line_ids.filtered(lambda wl, cn=check_number: wl.check_number == cn)
            new_lines = [
                (
                    0,
                    0,
                    {
                        'dish_id': wl.order_line_id.dish_id.id,
                        'qty': wl.order_line_id.qty,
                        'price_unit': wl.order_line_id.price_unit,
                        'check_number': check_number,
                    },
                )
                for wl in wizard_lines
            ]
            order_model.create(
                {
                    'table_id': order.table_id.id,
                    'partner_id': order.partner_id.id,
                    'waiter_id': order.waiter_id.id,
                    'tip_percent': order.tip_percent,
                    'vat_percent': order.vat_percent,
                    'split_from_id': order.id,
                    'state': order.state,
                    'order_line_ids': new_lines,
                }
            )


class RestOrderSplitWizardLine(models.TransientModel):
    """Auxiliary model for the manual mode: linking an order line
    to the number of a new receipt."""

    _name = 'rest.order.split.wizard.line'
    _description = 'Split Cafe Order Bill Line'

    wizard_id = fields.Many2one('rest.order.split.wizard', string='Wizard', required=True, ondelete='cascade')
    order_line_id = fields.Many2one('rest.order.line', string='Order Line', required=True)
    dish_id = fields.Many2one(related='order_line_id.dish_id', string='Dish', readonly=True)
    qty = fields.Float(related='order_line_id.qty', string='Quantity', readonly=True)
    price_subtotal = fields.Float(related='order_line_id.price_subtotal', string='Subtotal', readonly=True)
    check_number = fields.Integer(string='Check #', default=1)
