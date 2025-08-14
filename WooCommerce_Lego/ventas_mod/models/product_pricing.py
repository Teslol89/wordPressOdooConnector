from odoo import models, fields, api, _  # Type: ignore
from odoo.exceptions import ValidationError  # Type: ignore
import logging
from odoo.tools.misc import formatLang

_logger = logging.getLogger(__name__)

class ProductPricingRule(models.Model):
    _name = 'product.pricing.rule'
    _description = 'Reglas de Precios de Productos'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id'

    name = fields.Char(string='Nombre de la Regla', tracking=True)

    # --- CÁLCULO DEL PRECIO (Price Calculation) ---
    calculation_type = fields.Selection([
        ('fixed', 'Precio fijo'),
        ('discount', 'Descuento'),
        ('formula', 'Fórmula'),
    ], string='Cálculo', default='fixed', required=True, tracking=True)
    
    formula_calc = fields.Char(
        string='Ejemplo',
        compute='_compute_formula',
        readonly=True,
    )
    
    otratarifa = fields.Many2one('product.pricelist', string='Otra Tarifa')
    
    moneda = fields.Many2one('res.currency', string='Moneda', store=True, tracking=True)

    fixed_price = fields.Float(string='Precio fijo', digits='Product Price', default=0.0, tracking=True)
    discount_percentage = fields.Float(
        string='Porcentaje de Descuento (%)',
        digits='Product Price',
        help="Enter a percentage value (e.g., 10 for 10%)", tracking=True
    )
    ftarifaextra = fields.Float(string='Tarifa Extra', default=0.0, tracking=True)
    
    formulabasado = fields.Selection([
        ('price', 'Precio Venta'),
        ('costo', 'Coste'),
        ('tarifa', 'Otra tarifa'),
        ('reference', 'Precio Referencia'),
    ], string='Basado en', default='price', tracking=True)
    fdescuento = fields.Float(string='Descuento', default=0.0, tracking=True)
    ftarifaextra = fields.Float(string='Tarifa Extra', default=0.0, tracking=True)
    fmetodoredondeo = fields.Float(string='Metodo de Redondeo', default=0.0, tracking=True)
    fmargenesuperior = fields.Float(string='Margen Superior', default=0.0, tracking=True)
    fmargenesinferior = fields.Float(string='Margen Inferior', default=0.0, tracking=True)

    # --- CONDICIONES (Conditions) ---
    apply_on = fields.Selection([
        ('all', 'Todos los productos'),
        ('category', 'Categoría de producto'),
        ('product', 'Producto'),
        ('on_variant', 'Variante de producto'),
    ], string='Aplicar Sobre', default='all', required=True, tracking=True)
    
    # --- CONDICIONES (FORMULA) ---
    formula_expression = fields.Char(string='Expresión de Fórmula', tracking=True)

    sobre = fields.Selection([
        ('productos', 'Todos los Productos'),
        ('categorias', 'Categoría de Producto'),
        ('producto', 'Producto'),
        ('variante', 'Variante de Producto'),
    ], string='Aplicar Sobre', default='productos', required=True, tracking=True)
    
    cantidadmin = fields.Float(string='Cantidad Mínima', default=0.0, tracking=True)
    validez = fields.Datetime(string='Validez', tracking=True)
    
    categoria = fields.Many2one('product.category', string='Categoría de Producto', tracking=True)
    producto = fields.Many2one('product.template', string='Producto', tracking=True)
    variante_producto = fields.Many2one('product.template', string='Variante de Producto', tracking=True)

    product_category_id = fields.Many2one('product.category', string='Categoría de Producto', tracking=True)
    product_tmpl_id = fields.Many2one('product.template', string='Producto', tracking=True)
    product_id = fields.Many2one(
        'product.product',
        string='Variante de Producto',
        domain="[('product_tmpl_id', '=', product_tmpl_id)]", tracking=True
    )

    min_quantity = fields.Float(string='Cantidad mín.', default=0.0, tracking=True)
    valid_from = fields.Date(string='Válido Desde', tracking=True)
    valid_to = fields.Date(string='Válido Hasta', tracking=True)

    @api.constrains('valid_from', 'valid_to')
    def _check_validity_dates(self):
        for rule in self:
            if rule.valid_from and rule.valid_to and rule.valid_from > rule.valid_to:
                raise ValidationError(_("The 'Valid From' date cannot be after the 'Valid To' date."))

    @api.onchange('apply_on')
    def _onchange_apply_on(self):
        if self.apply_on != 'category':
            self.product_category_id = False
        if self.apply_on not in ['product', 'on_variant']:
            self.product_tmpl_id = False
        if self.apply_on != 'on_variant':
            self.product_id = False

    @api.onchange('product_tmpl_id')
    def _onchange_product_tmpl_id(self):
        if self.product_tmpl_id and self.apply_on == 'on_variant':
            self.product_id = False
        elif not self.product_tmpl_id:
            self.product_id = False

    @api.constrains('calculation_type', 'fixed_price', 'discount_percentage')
    def _check_calculation_fields(self):
        for rule in self:
            if rule.calculation_type == 'fixed' and rule.fixed_price < 0:
                raise ValidationError(_("Fixed Price cannot be negative."))
            if rule.calculation_type == 'discount' and not (0 <= rule.discount_percentage <= 100):
                raise ValidationError(_("Discount Percentage must be between 0 and 100."))

    @api.constrains('apply_on', 'product_category_id', 'product_tmpl_id', 'product_id')
    def _check_conditions_fields(self):
        for rule in self:
            if rule.apply_on == 'category' and not rule.product_category_id:
                raise ValidationError(_("Product Category is required when applying on a category."))
            if rule.apply_on == 'product' and not rule.product_tmpl_id:
                raise ValidationError(_("Product is required when applying on a specific product."))
            if rule.apply_on == 'on_variant' and not rule.product_id:
                raise ValidationError(_("Product Variant is required when applying on a specific variant."))
            if rule.apply_on == 'on_variant' and rule.product_id and rule.product_tmpl_id and rule.product_id.product_tmpl_id != rule.product_tmpl_id:
                raise ValidationError(_("Selected Product Variant does not belong to the selected Product."))

    def _evaluate_price(self, product, quantity, original_price):
        self.ensure_one()
        calculated_price = original_price

        if self.calculation_type == 'fixed':
            calculated_price = self.fixed_price
        elif self.calculation_type == 'discount':
            calculated_price = original_price * (1 - self.discount_percentage / 100.0)
        elif self.calculation_type == 'formula':
            try:
                local_vars = {'price': original_price, 'quantity': quantity, 'product': product}
                calculated_price = eval(self.formula_expression, {}, local_vars)
            except Exception as e:
                _logger.error(f"Error evaluating formula for rule {self.name}: {e}")
                calculated_price = original_price
        return calculated_price
    
    @api.depends('otratarifa', 'fdescuento', 'ftarifaextra')
    def _compute_formula(self):
        for rec in self:
            if not rec.otratarifa:
                rec.formula_calc = ''
                continue
            base = rec.otratarifa.get('fixed_price', 0.0)
            # multiplica por 1 + descuento%
            mult = 1.0 + rec.fdescuento / 100.0
            total = base * mult + rec.ftarifaextra
            # formatea cada parte según la moneda
            b = formatLang(rec.env, base, currency_obj=rec.otratarifa.currency_id)
            fx = formatLang(rec.env, rec.ftarifaextra, currency_obj=rec.otratarifa.currency_id)
            t = formatLang(rec.env, total, currency_obj=rec.otratarifa.currency_id)
            rec.formula_calc = f"{b} * {mult:.2f} + {fx} → {t}"