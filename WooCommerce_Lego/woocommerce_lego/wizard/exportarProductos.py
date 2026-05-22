from odoo import models, fields # type: ignore
import logging

_logger = logging.getLogger(__name__)

class ExportarProductosWizard(models.TransientModel):
    _name = 'exportar.productos.wizard'
    _description = 'Wizard para confirmar exportación de productos a WooCommerce'

    message = fields.Text(
        string='Mensaje',
        default='¿Estás seguro de que deseas exportar los productos a WooCommerce?',
        readonly=True
    )

    def confirmarExportacion(self):
        """Ejecuta la exportación de productos al confirmar."""
        _logger.info("confirmarExportacion llamado")
        conector = self.env['woocommerce.lego'].browse(self._context.get('active_id'))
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
            result = conector.exportarProductosAWoocommerce()
            _logger.info(f"Exportación completada para {conector.name}")
            return result
        except Exception as e:
            _logger.error(f"Error al exportar productos: {str(e)}")
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error en Exportación',
                    'message': f'Error al exportar productos: {str(e)}',
                    'type': 'danger',
                    'sticky': True,
                }
            }