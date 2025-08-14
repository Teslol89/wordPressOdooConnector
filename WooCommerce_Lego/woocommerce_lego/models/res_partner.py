from odoo import fields, models # pyright: ignore[reportMissingImports]

class ResPartner(models.Model):
    _inherit = 'res.partner'

    # El campo property_product_pricelist ya existe en res.partner, no es necesario redefinirlo.
    # Si necesitas personalizar su comportamiento o añadir lógica adicional, puedes hacerlo aquí.
    # Por ejemplo, podrías añadir un método o constraint si es necesario.

    def _get_default_pricelist(self):
        """Método para definir una tarifa predeterminada si es necesario."""
        return self.env['product.pricelist'].search([], limit=1).id or False