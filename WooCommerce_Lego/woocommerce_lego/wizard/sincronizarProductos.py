from odoo import models, fields # type: ignore
import logging

_logger = logging.getLogger(__name__)

class SincronizarProductosWizard(models.TransientModel):
    _name = 'sincronizar.productos.wizard'
    _description = 'Wizard para sincronización de productos y pedidos'

    woocommerce_lego_id = fields.Many2one('woocommerce.lego', string='Conector WooCommerce', required=True)
    message = fields.Text(
        string='Mensaje',
        default='¿Estás seguro de que deseas sincronizar los pedidos y productos? '
                'Esto sincronizará primero los pedidos de WooCommerce a Odoo (creando pedidos de venta o cancelándolos si están cancelados/reembolsados en WooCommerce), '
                'y luego actualizará los productos en WooCommerce con el stock pronosticado de Odoo. '
                'Los productos que no existan en Odoo serán eliminados de WooCommerce.',
        readonly=True
    )

    def confirmarSincronizacion(self):
        """Ejecuta la sincronización completa de pedidos y productos en el conector WooCommerce."""
        _logger.info("confirmarSincronizacion llamado")
        conector = self.woocommerce_lego_id or self.env['woocommerce.lego'].browse(self._context.get('active_id'))
        if not conector:
            _logger.error("No se encontró el registro woocommerce.lego en el contexto")
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': 'No se encontró el registro de WooCommerce.',
                    'type': 'danger',
                    'sticky': True,
                }
            }

        try:
            # Ejecutar sincronización completa (pedidos primero, luego productos)
            result = conector.sincronizarTodo()
            _logger.info(f"Sincronización completa finalizada para {conector.name}")
            return result
        except Exception as e:
            _logger.error(f"Error al sincronizar: {str(e)}")
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error en Sincronización',
                    'message': f'Error al sincronizar: {str(e)}',
                    'type': 'danger',
                    'sticky': True,
                }
            }