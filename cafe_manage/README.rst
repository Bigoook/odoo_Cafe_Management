Cafe Management
===============

An Odoo 19.0 module for automating cafe operations: menu and recipes, tables,
customer orders with order lines, a kitchen kanban board, a customer loyalty
program, staff roles (waiter / cook / administrator) and receipt printing.

Features
--------

* Menu: dishes, ingredients, recipes (dish <-> ingredients with quantities).
* Dining room: tables (displayed as "Table N").
* Orders: order lines, statuses (draft -> confirmed -> cooking -> ready to
  serve -> served -> paid / cancelled), a kitchen kanban board with card
  drag & drop between statuses. Status transitions are validated (a step
  cannot be skipped or reverted), VAT and tips are computed.
* Data protection: lines of a paid order cannot be added or modified; only
  orders in "draft" or "cancelled" state can be deleted.
* Analytics: popularity chart of dishes (number of ordered portions).
* Loyalty program: 1 point for every 10 UAH of a paid order, automatic VIP
  status at 100 points (the fields are visible to administrators only).
* Split bill wizard: equally between guests or manually by line. New orders
  inherit the status of the source one, the original order is cancelled.
* Printable PDF report "Order Receipt".
* Three access roles: User (waiter), Cook, Administrator (Administrator
  inherits User's rights). Record rules: a waiter sees only their own orders
  and own employee card; reference data (dishes, ingredients, tables) is
  read-only for waiters; a cook manages the menu but cannot modify orders.
* Automatic waiter assignment in orders (based on the current user).
* Demo data and a full Ukrainian translation of the interface
  (``i18n/uk.po``), including the names of demo dishes and ingredients.
* Tests: 28 (at_install + post_install) covering the main business processes.

Installation
------------

1. Copy the ``cafe_manage`` folder into ``addons_path``.
2. Update the apps list (``Apps -> Update Apps List``).
3. Install the "Cafe Management" module from ``Apps`` (search for "Cafe").
4. To use the Ukrainian interface, enable the "Ukrainian (Ukraine)" language.

Dependencies: ``base``, ``hr``.

Module structure
----------------

::

    cafe_manage/
    ├── models/          # rest.dish, rest.ingredient, rest.recipe.line,
    │                    # rest.table, rest.order, rest.order.line,
    │                    # res.partner (inherit), hr.employee (inherit)
    ├── wizards/         # rest.order.split.wizard (+ .line)
    ├── views/           # list/form/kanban/graph/search + menus
    ├── report/          # QWeb PDF report "Order Receipt"
    ├── security/        # groups, ir.model.access.csv, record rules
    ├── data/            # ir.sequence for order numbering
    ├── demo/            # demo data (>=3 records per model)
    ├── i18n/            # uk.po - Ukrainian translation (147 terms)
    ├── static/description/  # index.html, icon.png, banner.png
    └── tests/           # test_cafe_manage.py

Authors
-------
Kapusta Oleg
Course work, educational ODOO project.

License
-------

LGPL-3
