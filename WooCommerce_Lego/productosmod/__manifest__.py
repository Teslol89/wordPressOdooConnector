{
    'name': 'Modulo Mod de Productos',
    'version': '23052025',
    'description': 'Este modulo unicamente se utiliza para la mejora del modulo de productos',
    'author': 'David Carreres y Juan Marcos Verdeguer',
    'category': 'Tools',
    'license': 'AGPL-3',
    'website': '',
    'depends': [
        'product',
    ],
    'data': [
        'views/product_template_views.xml',
        'views/product_custom_price_views.xml',
        'views/product_category_views.xml',
        'security/ir.model.access.csv',
    ],
    "icon": "productosmod/static/img/icons/carrito.png",
    'installable': True,
    'auto_install': False,
}
