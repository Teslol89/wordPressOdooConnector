from odoo import api, fields, models # pyright: ignore[reportMissingImports]
import logging

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = "sale.order"

    woo_order_id = fields.Char(
        string="Número de Pedido", help="ID del pedido en WooCommerce"
    )

    partner_shipping_id = fields.Many2one(
        comodel_name="res.partner",
        string="Dirección de Envío",
        required=True,
        readonly=False,
        states={"sale": [("readonly", True)], "done": [("readonly", True)]},
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
        help="Dirección de envío para el pedido de venta.",
    )

    original_name = fields.Char(
        string="Nombre Original",
        help="Almacena el nombre original del pedido (secuencia de Odoo)",
        copy=False,
        store=True,
    )

    name = fields.Char(
        string="Order Reference",
        compute="_compute_name",
        store=False,  # Campo calculado no almacenado
        readonly=True,
        help="Referencia del pedido, muestra woo_order_id si está disponible",
        default=False,  # Evitar que Odoo asigne una secuencia automáticamente
    )

    @api.model_create_multi
    def create(self, vals_list):
        # Almacenar el valor original de 'name' en 'original_name'
        for vals in vals_list:
            if "name" in vals and vals["name"] and "original_name" not in vals:
                vals["original_name"] = vals["name"]
            # Evitar que Odoo asigne una secuencia automática a 'name'
            if "name" in vals:
                vals.pop("name")
            _logger.info(f"Creando pedido con valores: {vals}")
        records = super(SaleOrder, self).create(vals_list)
        for record in records:
            _logger.info(
                f"Pedido creado {record.id}: name={record.name}, woo_order_id={record.woo_order_id}, original_name={record.original_name}"
            )
        return records

    def write(self, vals):
        # Almacenar el valor original de 'name' si no existe y woo_order_id cambia
        for order in self:
            if "woo_order_id" in vals and not order.original_name:
                _logger.info(
                    f"Actualizando pedido {order.id}: old_name={order.name}, new_woo_order_id={vals.get('woo_order_id')}, original_name={order.original_name}"
                )
                vals["original_name"] = order.name
        result = super(SaleOrder, self).write(vals)
        _logger.info(
            f"Pedidos actualizados {self.ids}: names={[order.name for order in self]}, woo_order_ids={[order.woo_order_id for order in self]}, original_names={[order.original_name for order in self]}"
        )
        return result

    @api.depends("woo_order_id", "original_name")
    def _compute_name(self):
        for order in self:
            old_name = order.name
            # Priorizar woo_order_id, luego original_name, o una cadena vacía si no hay valores
            new_name = order.woo_order_id or order.original_name or ""
            _logger.info(
                f"Calculando nombre para pedido {order.id}: woo_order_id={order.woo_order_id}, old_name={old_name}, new_name={new_name}, original_name={order.original_name}"
            )
            order.name = new_name
