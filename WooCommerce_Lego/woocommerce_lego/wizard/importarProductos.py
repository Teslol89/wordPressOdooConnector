from odoo import models, fields # type: ignore
import logging

_logger = logging.getLogger(__name__)

class ImportarProductosWizard(models.TransientModel):
    _name = 'importar.productos.wizard'
    _description = 'Wizard para confirmar importación de productos desde WooCommerce'

    woocommerce_lego_id = fields.Many2one(
        'woocommerce.lego',
        string='Conector WooCommerce',
        required=True,
        default=lambda self: self.env.context.get('active_id')
    )
    message = fields.Text(
        string='Mensaje',
        default='¿Estás seguro de que deseas importar los productos desde WooCommerce?',
        readonly=True
    )

    def action_confirm(self):
        """Ejecuta la importación de productos al confirmar."""
        self.ensure_one()
        _logger.info("action_confirm llamado para importar productos")
        if not self.woocommerce_lego_id:
            _logger.error("No se encontró el registro woocommerce.lego")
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
            result = self.woocommerce_lego_id.importarProductosDesdeWoocommerce()
            _logger.info(f"Importación completada para {self.woocommerce_lego_id.name}")
            return result
        except Exception as e:
            _logger.error(f"Error al importar productos: {str(e)}")
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error en Importación',
                    'message': f'Error al importar productos: {str(e)}',
                    'type': 'danger',
                    'sticky': True,
                }
            }