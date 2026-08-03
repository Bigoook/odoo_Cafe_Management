from odoo.tests.common import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged('standard', 'at_install', 'post_install')
class TestCafeManage(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ingredient = cls.env['rest.ingredient'].create(
            {
                'name': 'Test Cheese',
                'uom': 'g',
            }
        )
        cls.dish = cls.env['rest.dish'].create(
            {
                'name': 'Test Pizza',
                'category': 'main',
                'price': 100.0,
            }
        )
        cls.table = cls.env['rest.table'].create(
            {
                'number': 42,
                'seats': 4,
            }
        )
        cls.partner = cls.env['res.partner'].create({'name': 'Test Customer'})
        cls.employee = cls.env['hr.employee'].create(
            {
                'name': 'Test Waiter',
                'role': 'waiter',
            }
        )

    # ------------------------------------------------------------------
    # One creation test per new model (6 models)
    # ------------------------------------------------------------------
    def test_01_create_ingredient(self):
        self.assertEqual(self.ingredient.name, 'Test Cheese')
        self.assertTrue(self.ingredient.active)

    def test_02_create_dish(self):
        self.assertEqual(self.dish.category, 'main')
        self.assertEqual(self.dish.price, 100.0)

    def test_03_create_recipe_line(self):
        line = self.env['rest.recipe.line'].create(
            {
                'dish_id': self.dish.id,
                'ingredient_id': self.ingredient.id,
                'qty': 150,
            }
        )
        self.assertEqual(line.uom, 'g')

    def test_04_create_table(self):
        self.assertEqual(self.table.number, 42)

    def test_05_create_order(self):
        order = self.env['rest.order'].create(
            {
                'table_id': self.table.id,
                'waiter_id': self.employee.id,
            }
        )
        self.assertNotEqual(order.name, 'New')

    def test_06_create_order_line(self):
        order = self.env['rest.order'].create({'table_id': self.table.id})
        line = self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 2,
                'price_unit': 100.0,
            }
        )
        self.assertEqual(line.price_subtotal, 200.0)

    # ------------------------------------------------------------------
    # Business logic
    # ------------------------------------------------------------------
    def test_10_order_amount_total(self):
        order = self.env['rest.order'].create(
            {
                'table_id': self.table.id,
                'tip_percent': 10,
                'vat_percent': 20,
            }
        )
        self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 2,
                'price_unit': 100.0,
            }
        )
        # subtotal = 200, tip = 20, vat = 40, total = 260
        self.assertEqual(order.amount_subtotal, 200.0)
        self.assertEqual(order.amount_tip, 20.0)
        self.assertEqual(order.amount_vat, 40.0)
        self.assertEqual(order.amount_total, 260.0)

    def test_11_loyalty_points_and_vip(self):
        order = self.env['rest.order'].create(
            {
                'table_id': self.table.id,
                'partner_id': self.partner.id,
            }
        )
        self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 15,
                'price_unit': 100.0,
            }
        )
        # subtotal = 1500, VAT 20% -> total = 1800 -> 180 loyalty points
        # -> VIP (threshold 100)
        order.action_confirm()
        order.action_cooking()
        order.action_ready()
        order.action_serve()
        order.action_pay()
        self.assertEqual(order.state, 'paid')
        self.assertEqual(self.partner.loyalty_points, 180)
        self.assertTrue(self.partner.is_vip)

    def test_12_employee_active_order_count(self):
        order1 = self.env['rest.order'].create(
            {
                'table_id': self.table.id,
                'waiter_id': self.employee.id,
            }
        )
        self.env['rest.order'].create(
            {
                'table_id': self.table.id,
                'waiter_id': self.employee.id,
                'state': 'paid',
            }
        )
        self.assertEqual(self.employee.active_order_count, 1)
        order1.action_cancel()
        self.assertEqual(self.employee.active_order_count, 0)

    def test_13_split_wizard_equal(self):
        order = self.env['rest.order'].create({'table_id': self.table.id})
        self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 4,
                'price_unit': 100.0,
            }
        )
        wizard = self.env['rest.order.split.wizard'].create(
            {
                'order_id': order.id,
                'mode': 'equal',
                'guest_count': 2,
            }
        )
        wizard.action_split()
        self.assertEqual(order.state, 'cancelled')
        new_orders = self.env['rest.order'].search([('split_from_id', '=', order.id)])
        self.assertEqual(len(new_orders), 2)
        for new_order in new_orders:
            self.assertEqual(new_order.order_line_ids.qty, 2)

    def test_14_split_wizard_manual(self):
        order = self.env['rest.order'].create({'table_id': self.table.id})
        line_1 = self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 1,
                'price_unit': 100.0,
            }
        )
        line_2 = self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 1,
                'price_unit': 100.0,
            }
        )
        wizard = self.env['rest.order.split.wizard'].create(
            {
                'order_id': order.id,
                'mode': 'manual',
                'line_ids': [
                    (0, 0, {'order_line_id': line_1.id, 'check_number': 1}),
                    (0, 0, {'order_line_id': line_2.id, 'check_number': 2}),
                ],
            }
        )
        wizard.action_split()
        self.assertEqual(order.state, 'cancelled')
        new_orders = self.env['rest.order'].search([('split_from_id', '=', order.id)])
        self.assertEqual(len(new_orders), 2)

    def test_15_recipe_line_uniqueness(self):
        self.env['rest.recipe.line'].create(
            {
                'dish_id': self.dish.id,
                'ingredient_id': self.ingredient.id,
                'qty': 10,
            }
        )
        with self.assertRaises(Exception), mute_logger('odoo.sql_db'):
            self.env['rest.recipe.line'].create(
                {
                    'dish_id': self.dish.id,
                    'ingredient_id': self.ingredient.id,
                    'qty': 20,
                }
            )

    def test_16_state_transition_guard(self):
        order = self.env['rest.order'].create({'table_id': self.table.id})
        # draft -> served is not an allowed transition, it must skip
        # confirmed/cooking/ready first.
        with self.assertRaises(Exception):
            order.write({'state': 'served'})
        self.assertEqual(order.state, 'draft')
        # a paid order can no longer be moved anywhere, not even cancelled.
        order.action_confirm()
        order.action_cooking()
        order.action_ready()
        order.action_serve()
        order.action_pay()
        with self.assertRaises(Exception):
            order.write({'state': 'cancelled'})

    def test_17_loyalty_points_on_direct_write(self):
        # Simulates a kanban drag & drop, which calls write() directly
        # instead of going through action_pay().
        order = self.env['rest.order'].create(
            {
                'table_id': self.table.id,
                'partner_id': self.partner.id,
            }
        )
        self.env['rest.order.line'].create(
            {
                'order_id': order.id,
                'dish_id': self.dish.id,
                'qty': 10,
                'price_unit': 100.0,
            }
        )
        order.action_confirm()
        order.action_cooking()
        order.action_ready()
        order.write({'state': 'served'})
        order.write({'state': 'paid'})
        self.assertEqual(self.partner.loyalty_points, 120)
