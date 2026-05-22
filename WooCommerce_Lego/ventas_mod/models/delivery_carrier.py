from odoo import models, fields, api # type: ignore

class DeliveryCarrier(models.Model):
    _inherit = 'delivery.carrier'

    metododeEnvio = fields.Char(string='Método de Envío', required=True)
    proveedor = fields.Selection(
        string='Proveedor',
        selection=[
            ('fijo', 'Precio Fijo'),
            ('conbase', 'Con base a Reglas'),
            ('cex', 'CEX'),
            ('gls', 'GLS'),
        ],
        required=True,
        default='fijo'
    )
    estado = fields.Boolean(string='Activo', default=True)
    amazoncarrier = fields.Selection(
        string='Amazon Carrier Code',
        selection=[
            ('blue', 'Blue package'),
            ('usps', 'USPS'),
            ('ups', 'UPS'),
            ('upsmi', 'UPSMI'),
            ('fedex', 'FedEx'),
            ('dhl', 'DHL'),
            ('dhlgm', 'DHL Global Mail'),
            ('fastway', 'Fastway'),
            ('upsmail', 'UPS Mail Innovations'),
            ('laser', 'LaserShip'),
            ('royalmail', 'Royal Mail'),
            ('fedexsmartpost', 'FedEx SmartPost'),
            ('osm', 'OSM'),
            ('ontrac', 'OnTrac'),
            ('streamlite', 'Streamlite'),
            ('newgistics', 'New gistics'),
            ('canadapost', 'Canada Post'),
            ('citylink', 'City Link'),
            ('gls', 'GLS'),
            ('go', 'Go!'),
            ('hermes', 'Hermes Logistics Group'),
            ('parcelforce', 'Parcelforce'),
            ('tnt', 'TNT'),
            ('target', 'Target'),
            ('sagawaexpress', 'Sagawa Express'),
            ('niponexpress', 'Nippon Express'),
            ('yamato', 'Yamato Transport'),
            ('other', 'Otro')
        ],
    )
    amazoncarrierMethod = fields.Selection(
        string='Amazon Shipping Method (FBM, FBA)',
        selection=[
            ('expedited', 'Expedited'),
            ('nextday', 'Next Day'),
            ('secondday', 'Second Day'),
            ('standard', 'Standard'),
            ('free', 'Free Economy'),
            ('priority', 'Priority'),
            ('shulerdelivery', 'Scheduled Delivery'),
            ('sameday', 'Same Day'),
            ('scheduled', 'Scheduled')
        ],
    )
    servicelevel = fields.Selection(
        string='Shipment Service Level Category (Outbound Orders)',
        selection=[
            ('expedited', 'Expedited'),
            ('standard', 'Standard'),
            ('priority', 'Priority')
        ],
    )
    fbm = fields.Char(string='FBM Shipping Method')
    envioproducto = fields.Many2one(
        string='Envío de Producto',
        comodel_name='product.product',
        required=False,  # Cambiado a False para evitar errores de inicialización
        domain="[('type', '=', 'service')]"  # Limitar a productos de tipo servicio
    )
    margentarifa = fields.Float(string='Margen en la Tarifa', default=0.0)
    free = fields.Boolean(string='Gratuito si el importe del pedido es superior a', default=False)
    carrierRelated = fields.Many2one(
        string='Carrier Related',
        comodel_name='delivery.carrier',
        domain="[('id', '!=', id)]"  # Evitar que el transportista se relacione consigo mismo
    )
    ontimeShipping = fields.Float(string='On Time Shipping Days', default=0.0)
    tpv = fields.Boolean(string='Recogida en TPV', default=False)