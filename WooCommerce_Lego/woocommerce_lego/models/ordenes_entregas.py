from odoo import models, fields # pyright: ignore[reportMissingImports]

class OrdenesEntregas(models.Model):    
    _inherit = 'stock.picking'
    
    woo_order_id = fields.Char(string='Número de Pedido', help="ID del pedido en WooCommerce")
    update_in_woo = fields.Boolean(string='Actualizar en WooCommerce', help="Indica si la orden de entrega debe actualizarse en WooCommerce")