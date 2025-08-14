{
    'name': 'Ventas Mod',
    'version': '1.0',
    'category': 'Sales/Sales',
    'summary': 'Extensión del módulo ventas.',
    'description': """
        Módulo de extensión de ventas para tarifas y lista de precios.
    """,
    'author': 'Juan Marcos Verdeguer y David Carreres',
    'website': '',
    'depends': ['base', 'product', 'sale', 'stock','delivery','website_sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_pricelist_views.xml',
        'views/product_pricing_views.xml',
        'views/sale_order_views.xml',
        'views/_menu.xml',
        'views/delivery_carrier_views.xml',
    ],
    'icon': 'ventas_mod/static/img/icons/ventas.png',
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}