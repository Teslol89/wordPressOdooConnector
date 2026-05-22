from odoo import models, fields, api  # type: ignore
from odoo.exceptions import ValidationError  # type: ignore

class ProductCategory(models.Model):
    _inherit = 'product.category'

    woocommerce_id = fields.Integer(
        string="ID WooCommerce",
        help="ID de la categoría en WooCommerce",
        default=False,
    )

    @api.constrains('woocommerce_id')
    def _check_woocommerce_id(self):
        for record in self:
            if record.woocommerce_id and record.woocommerce_id < 0:
                raise ValidationError("El ID de WooCommerce debe ser un número positivo.")
            # No lanzar error si woocommerce_id es False o un número positivo