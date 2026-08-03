from odoo import api, fields, models
from odoo.exceptions import UserError


class RestOrder(models.Model):
    _name = 'rest.order'
    _description = 'Cafe Order'
    _order = 'date_order desc'

    name = fields.Char(
        string='Order Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: self.env._('New'),
    )
    table_id = fields.Many2one('rest.table', string='Table')
    partner_id = fields.Many2one('res.partner', string='Customer')
    waiter_id = fields.Many2one(
        'hr.employee',
        string='Waiter',
        domain=[('role', '=', 'waiter')],
        default=lambda self: self._default_waiter(),
    )
    date_order = fields.Datetime(string='Order Date', required=True, default=fields.Datetime.now)
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('cooking', 'Cooking'),
            ('ready', 'Ready to Serve'),
            ('served', 'Served'),
            ('paid', 'Paid'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
        group_expand=True,
    )
    order_line_ids = fields.One2many('rest.order.line', 'order_id', string='Order Lines')
    tip_percent = fields.Float(string='Tip %', default=0.0)
    vat_percent = fields.Float(string='VAT %', default=20.0)

    amount_subtotal = fields.Float(string='Subtotal', compute='_compute_amounts', store=True)
    amount_tip = fields.Float(string='Tip Amount', compute='_compute_amounts', store=True)
    amount_vat = fields.Float(string='VAT Amount', compute='_compute_amounts', store=True)
    amount_total = fields.Float(string='Total', compute='_compute_amounts', store=True)

    split_from_id = fields.Many2one('rest.order', string='Split From', readonly=True, copy=False)

    # Allowed next states for each current state. Enforced in write() so that
    # any state change - kanban drag & drop included, not just the header
    # buttons - has to follow this order and can never skip a step.
    _ALLOWED_STATE_TRANSITIONS = {
        'draft': {'confirmed', 'cancelled'},
        'confirmed': {'cooking', 'cancelled'},
        'cooking': {'ready', 'cancelled'},
        'ready': {'served', 'cancelled'},
        'served': {'paid', 'cancelled'},
        'paid': set(),
        'cancelled': set(),
    }

    @api.depends('order_line_ids.price_subtotal', 'tip_percent', 'vat_percent')
    def _compute_amounts(self):
        for order in self:
            subtotal = sum(order.order_line_ids.mapped('price_subtotal'))
            tip = subtotal * order.tip_percent / 100.0
            vat = subtotal * order.vat_percent / 100.0
            order.amount_subtotal = subtotal
            order.amount_tip = tip
            order.amount_vat = vat
            order.amount_total = subtotal + tip + vat

    def _default_waiter(self):
        """Return the current user's employee card if that employee is a waiter."""
        return (
            self.env['hr.employee']
            .search(
                [
                    ('user_id', '=', self.env.uid),
                    ('role', '=', 'waiter'),
                ],
                limit=1,
            )
            .id
        )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', self.env._('New')) == self.env._('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('rest.order') or self.env._('New')
            if not vals.get('waiter_id'):
                vals['waiter_id'] = self._default_waiter()
        return super().create(vals_list)

    def write(self, vals):
        new_state = vals.get('state')
        orders_becoming_paid = self.env['rest.order']
        if new_state:
            for order in self:
                if order.state == new_state:
                    continue
                allowed = self._ALLOWED_STATE_TRANSITIONS.get(order.state, set())
                if new_state not in allowed:
                    raise UserError(
                        self.env._(
                            "Order %(name)s cannot move from '%(from_state)s' to '%(to_state)s'.",
                            name=order.name,
                            from_state=order.state,
                            to_state=new_state,
                        )
                    )
            if new_state == 'paid':
                orders_becoming_paid = self.filtered(lambda o: o.state != 'paid')

        res = super().write(vals)

        for order in orders_becoming_paid:
            if order.partner_id:
                order.partner_id.add_loyalty_points(order.amount_total)

        return res

    def unlink(self):
        for order in self:
            if order.state not in ('draft', 'cancelled'):
                raise UserError(
                    self.env._(
                        "Order %(name)s cannot be deleted in '%(state)s' state. Cancel it first.",
                        name=order.name,
                        state=order.state,
                    )
                )
        return super().unlink()

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_cooking(self):
        self.write({'state': 'cooking'})

    def action_ready(self):
        self.write({'state': 'ready'})

    def action_serve(self):
        self.write({'state': 'served'})

    def action_pay(self):
        # Loyalty points are granted from write() so they are credited the
        # same way whether the order is paid from this button or by
        # dragging the card to the "Paid" kanban column.
        self.write({'state': 'paid'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_open_split_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Split Bill',
            'res_model': 'rest.order.split.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_order_id': self.id},
        }
