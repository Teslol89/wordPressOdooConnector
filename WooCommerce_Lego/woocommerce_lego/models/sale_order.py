from odoo import models, fields, api
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = "sale.order"

    woo_order_id = fields.Char(
        string="Número de Pedido", help="ID del pedido en WooCommerce"
    )
    woo_status = fields.Selection(
        [
            ("on-hold", "On Hold"),
            ("pending", "Pending Payment"),
            ("processing", "Processing"),
            ("completed", "Completed"),
            ("cancelled", "Cancelled"),
            ("refunded", "Refunded"),
        ],
        string="Estado en WooCommerce",
        help="Estado del pedido en WooCommerce",
    )
    location_dest_id = fields.Many2one(
        "stock.location", string="Ubicación de Destino", required=True
    )

    @api.model
    def create(self, vals):
        # Verificar que location_dest_id esté presente
        if not vals.get("location_dest_id"):
            # Usar la ubicación de stock del almacén como respaldo
            warehouse = self.env["stock.warehouse"].search(
                [("company_id", "=", self.env.company.id)], limit=1
            )
            if not warehouse or not warehouse.lot_stock_id:
                _logger.error("No se encontró un almacén o ubicación de stock válida.")
                raise UserError(
                    "No se encontró un almacén o ubicación de stock válida. Configura un almacén con una ubicación de stock en Inventario."
                )
            vals["location_dest_id"] = warehouse.lot_stock_id.id

        # Crear el pedido de venta
        _logger.info(f"Creando sale.order con valores: {vals}")
        order = super(SaleOrder, self).create(vals)

        # Verificar si el pedido tiene woo_order_id
        if order.woo_order_id:
            # Obtener la ubicación de origen predeterminada
            stock_location = self.env["stock.location"].search(
                [("usage", "=", "internal"), ("company_id", "=", order.company_id.id)],
                limit=1,
            )
            if not stock_location:
                _logger.error("No se encontró una ubicación de origen interna.")
                raise UserError(
                    "No se encontró una ubicación de origen interna. Configure una ubicación en el módulo de Inventario."
                )

            # Obtener el tipo de operación de salida
            picking_type = self.env["stock.picking.type"].search(
                [
                    ("code", "=", "outgoing"),
                    ("warehouse_id.company_id", "=", order.company_id.id),
                ],
                limit=1,
            )
            if not picking_type:
                _logger.error("No se encontró un tipo de operación de salida.")
                raise UserError(
                    "No se encontró un tipo de operación de salida. Configure un almacén con operaciones de salida."
                )

            # Crear líneas de movimiento basadas en las líneas del pedido
            move_vals = []
            for line in order.order_line:
                if line.product_id.type in ("product", "consu"):
                    move_vals.append(
                        {
                            "name": line.name,
                            "product_id": line.product_id.id,
                            "product_uom_qty": line.product_uom_qty,
                            "product_uom": line.product_uom.id,
                            "location_id": stock_location.id,
                            "location_dest_id": order.location_dest_id.id,
                            "sale_line_id": line.id,
                            "state": "draft",
                        }
                    )

            if not move_vals:
                _logger.warning(
                    f"No se encontraron líneas de producto válidas para el pedido {order.name}."
                )
                return order

            # Crear el stock.picking
            picking_vals = {
                "partner_id": order.partner_id.id,
                "origin": order.name,
                "woo_order_id": order.woo_order_id,
                "location_id": stock_location.id,
                "location_dest_id": order.location_dest_id.id,
                "picking_type_id": picking_type.id,
                "move_ids_without_package": [
                    (0, 0, move_val) for move_val in move_vals
                ],
                "state": "draft",
            }

            _logger.info(f"Creando stock.picking con valores: {picking_vals}")
            picking = self.env["stock.picking"].create(picking_vals)
            _logger.info(
                f"stock.picking creado: {picking.name} con woo_order_id: {picking.woo_order_id}, location_dest_id: {picking.location_dest_id.name}"
            )

            # Vincular el picking al pedido
            order.write({"picking_ids": [(4, picking.id)]})

        else:
            _logger.info(
                f"Pedido {order.name} no tiene woo_order_id, no se crea stock.picking."
            )

        return order

    def action_cancel(self):
        """Sobrescribir la acción de cancelación para actualizar woo_status a 'cancelled'."""
        res = super(SaleOrder, self).action_cancel()
        for order in self:
            if order.woo_order_id:
                _logger.info(
                    f"Actualizando woo_status a 'cancelled' para el pedido {order.name} (ID: {order.id}, woo_order_id: {order.woo_order_id})"
                )
                order.write({"woo_status": "cancelled"})
        return res

    def action_confirm(self):
        # Evitar la creación de órdenes de entrega adicionales
        if self.env.context.get("disable_extra_picking"):
            existing_pickings = self.picking_ids.filtered(lambda p: p.state != "cancel")
            if existing_pickings:
                _logger.info(
                    f"Órdenes de entrega ya existen para {self.name}, omitiendo creación adicional."
                )
                return True
        return super(
            SaleOrder, self.with_context(disable_extra_picking=True)
        ).action_confirm()
