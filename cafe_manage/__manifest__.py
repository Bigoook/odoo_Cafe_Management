# -*- coding: utf-8 -*-
{
    'name': "Cafe Management",
    'version': '19.0.1.0.0',
    'summary': "Manage cafe menu, tables, orders, kitchen kanban and loyalty program",
    'description': """
Cafe Management
================
Module for automating cafe operations:

* Menu and recipes (dishes, ingredients, recipe lines)
* Tables management
* Customer orders with order lines
* Kitchen kanban board (order status workflow)
* Customer loyalty program (loyalty points, VIP status)
* Staff roles (waiter / cook)
* Split bill wizard (equal / manual)
* Printable order receipt (PDF)
    """,
    'author': 'Kapusta Oleg',
    'license': 'LGPL-3',
    'category': 'Services/Restaurant',
    'depends': ['base', 'hr'],
    'data': [
        'security/cafe_manage_groups.xml',
        'security/res_users_data.xml',
        'security/ir.model.access.csv',
        'security/rest_order_security.xml',
        'security/hr_employee_security.xml',
        'data/ir_sequence_data.xml',
        'report/rest_order_report_templates.xml',
        'report/rest_order_report.xml',
        'views/rest_dish_views.xml',
        'views/rest_ingredient_views.xml',
        'views/rest_table_views.xml',
        'views/rest_order_views.xml',
        'views/res_partner_views.xml',
        'views/hr_employee_views.xml',
        'wizards/rest_order_split_wizard_views.xml',
        'views/cafe_menu.xml',
    ],
    'demo': [
        'demo/cafe_manage_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'cafe_manage/static/src/scss/rest_order_kanban.scss',
        ],
        'web.report_assets_common': [
            'cafe_manage/static/src/scss/report.scss',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
}
