from odoo import models, fields, api # pyright: ignore[reportMissingImports]
import requests
import logging
import base64
import imghdr # pyright: ignore[reportMissingImports]
from odoo.exceptions import ValidationError # pyright: ignore[reportMissingImports]
from datetime import datetime

_logger = logging.getLogger(__name__)


# En settings de Odoo, establecer log level en DEBUG
# Revisar logs en /var/log/odoo/odoo.log

class WooCommerceLego(models.Model):
    _name = 'woocommerce.lego'
    _description = 'Conector WooCommerce para enlazar WordPress con Odoo'
    
    # Configuración básica
    name = fields.Char(string='Nombre', required=True)
    description = fields.Text(string='Descripción', required=True)
    active = fields.Boolean(string='Active', default=True, readonly=True)
    date = fields.Date(string='Fecha', required=True)
    
    # Configuración de API WooCommerce
    woo_url = fields.Char(string='URL Tienda', required=True)
    woo_key = fields.Char(string='Clave API', required=True)
    woo_secret = fields.Char(string='Secret API', required=True)
    
    # Configuración WordPress (Funcionalidad única)
    wp_username = fields.Char(string='Usuario WordPress')
    wp_app_password = fields.Char(string='Contraseña de Aplicación')
    
    # Estadísticas de sincronización (Funcionalidad única)
    total_products = fields.Integer(string="Total de Productos", compute="_compute_product_counts", store=True)
    synced_products = fields.Integer(string="Productos Sincronizados", compute="_compute_product_counts", store=True)
    failed_products = fields.Integer(string="Productos Fallidos", compute="_compute_product_counts", store=True)
    
    # Configuración de operaciones
    extra_info = fields.Char(string="Información Extra")
    partner_shipping_id = fields.Many2one('res.partner', string="Dirección de Entrega por Defecto")
    warehouse_id = fields.Many2one('stock.warehouse', string="Almacén por Defecto")


    @api.constrains('active')
    def _check_active(self):
        for record in self:
            if not record.active:
                raise ValidationError("The 'Active' field cannot be unchecked.")
    
    def _compute_product_counts(self):
        for record in self:
            # Total de productos activos con SKU
            total_count = self.env['product.template'].search_count([
                ('default_code', '!=', False),
                ('default_code', '!=', ''),
                ('active', '=', True)
            ])
            # Productos sincronizados y fallidos (inicialmente 0, se actualizan en sincronizarProductos)
            synced_count = record.synced_products or 0
            failed_count = record.failed_products or 0
            _logger.info(f"Conteo para {record.name} (ID: {record.id}): Total={total_count}, Sincronizados={synced_count}, Fallidos={failed_count}")
            record.total_products = total_count
            record.synced_products = synced_count
            record.failed_products = failed_count

    def cron_recompute_product_count(self):
        records = self.search([])
        _logger.info(f"Registros encontrados en woocommerce.lego: {len(records)} registros - {records.mapped('name')} (IDs: {records.mapped('id')})")
        records._compute_product_counts()
        _logger.info("Conteo de productos actualizado por cron.")

    def actionSincronizarProductos(self):
        """Abrir un wizard para confirmar la sincronización de productos y pedidos."""
        _logger.info("actionSincronizarProductos llamado")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Confirmar Sincronización de Productos y Pedidos',
            'res_model': 'sincronizar.productos.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_woocommerce_lego_id': self.id},
        }

    def sincronizarProductos(self):
        """Sincronizar el stock pronosticado de Odoo a WooCommerce."""
        self.ensure_one()
        _logger.info("sincronizarProductos iniciado")
        if not all([self.woo_url, self.woo_key, self.woo_secret]):
            _logger.error("Error: Configura correctamente las claves de WooCommerce.")
            raise ValidationError("Configura correctamente las claves de WooCommerce.")

        url = f"{self.woo_url.rstrip('/')}/wp-json/wc/v3/products"
        auth = (self.woo_key, self.woo_secret)
        page = 1
        productos_total = []
        synced_count = 0
        failed_count = 0

        while True:
            params = {'per_page': 100, 'page': page}
            try:
                _logger.info(f"Intentando obtener página {page} desde: {url}")
                respuesta = requests.get(url, auth=auth, params=params, timeout=10)
                respuesta.raise_for_status()
                productos = respuesta.json()
                if not productos:
                    _logger.info(f"No se encontraron productos en la página {page}. Terminando recolección.")
                    break
                productos_total.extend(productos)
                page += 1
            except requests.exceptions.RequestException as e:
                _logger.error(f"Error al conectar/obtener datos de WooCommerce: {str(e)}")
                raise ValidationError(f"Error al conectar con WooCommerce: {str(e)}")

        _logger.info(f"Total de productos obtenidos de WooCommerce: {len(productos_total)}.")

        productos_odoo = self.env['product.template'].search([
            ('default_code', '!=', False),
            ('active', '=', True)
        ])
        skus_odoo = {producto.default_code: producto for producto in productos_odoo}
        _logger.info(f"Productos activos en Odoo: {len(skus_odoo)}")

        for producto in productos_total:
            try:
                sku = producto.get('sku')
                product_id = producto.get('id')
                if not product_id or product_id == 0:
                    _logger.warning(f"Producto con ID inválido: {producto.get('name', 'Desconocido')}. Saltando.")
                    failed_count += 1
                    continue
                if not sku:
                    _logger.warning(f"Producto sin SKU en WooCommerce: {producto.get('name', 'Desconocido')}. Saltando.")
                    failed_count += 1
                    continue

                woo_stock = producto.get('stock_quantity', 0)
                if sku in skus_odoo:
                    producto_odoo = skus_odoo[sku]
                    product_variant = self.env['product.product'].search([('product_tmpl_id', '=', producto_odoo.id)], limit=1)
                    if not product_variant:
                        _logger.warning(f"No se encontró variante para el producto con SKU {sku}. Saltando actualización de stock.")
                        failed_count += 1
                        continue
                    odoo_stock = max(0, int(product_variant.qty_available))
                    _logger.info(f"Comparando stock para SKU {sku}: Odoo Pronosticado={odoo_stock}, WooCommerce={woo_stock}")

                    if odoo_stock != woo_stock:
                        if woo_stock < odoo_stock:
                            _logger.warning(f"Discrepancia: El stock en WooCommerce ({woo_stock}) es menor que en Odoo ({odoo_stock}) para SKU {sku}. "
                                           "Posible pedido reciente no sincronizado. No se actualiza el stock hasta que los pedidos estén sincronizados.")
                            failed_count += 1
                            continue
                        elif woo_stock > odoo_stock:
                            _logger.warning(f"Discrepancia: El stock en WooCommerce ({woo_stock}) es mayor que en Odoo ({odoo_stock}) para SKU {sku}. "
                                           "Posible cancelación o ajuste manual no sincronizado.")

                        new_stock_status = 'instock' if odoo_stock > 0 else 'outofstock'
                        update_url = f"{url}/{product_id}"
                        update_data = {
                            'stock_quantity': odoo_stock,
                            'stock_status': new_stock_status,
                            'manage_stock': True
                        }
                        try:
                            response = requests.put(update_url, auth=auth, json=update_data, timeout=10)
                            response.raise_for_status()
                            _logger.info(f"Producto con SKU {sku} (ID {product_id}) actualizado en WooCommerce. Respuesta: {response.status_code}")
                            synced_count += 1
                        except requests.exceptions.RequestException as e:
                            _logger.error(f"Error al actualizar producto: {str(e)}")
                            failed_count += 1
                            continue
                    else:
                        _logger.info(f"Stock pronosticado igual en Odoo y WooCommerce para SKU {sku} ({odoo_stock}). Sin cambios necesarios.")
                        synced_count += 1
                        continue
                else:
                    _logger.info(f"Producto con SKU {sku} no existe en Odoo. Eliminando de WooCommerce.")
                    delete_url = f"{url}/{product_id}"
                    try:
                        response = requests.delete(delete_url, auth=auth, params={'force': True}, timeout=10)
                        response.raise_for_status()
                        _logger.info(f"Producto con SKU {sku} (ID {product_id}) eliminado de WooCommerce. Respuesta: {response.status_code}")
                        synced_count += 1
                    except requests.exceptions.RequestException as e:
                        _logger.error(f"Error al eliminar producto: {str(e)}")
                        failed_count += 1
                        continue
            except Exception as e:
                _logger.error(f"Error al procesar producto con SKU {sku}: {str(e)}")
                failed_count += 1
                continue

        # Actualizar los contadores después de la sincronización
        self.write({
            'synced_products': synced_count,
            'failed_products': failed_count
        })
        self._compute_product_counts()
        _logger.info(f"sincronizarProductos finalizado. Sincronizados: {synced_count}, Fallidos: {failed_count}")
        return True

    def sincronizarPedidos(self):
        """Sincronización bidireccional completa de pedidos."""
        self.ensure_one()
        _logger.info(f"¡Método sincronizarPedidos iniciado para {self.name} (ID: {self.id})!")

        if not all([self.woo_url, self.woo_key, self.woo_secret]):
            _logger.error("Error: Configura correctamente las claves de WooCommerce.")
            raise ValidationError("Configura correctamente las claves de WooCommerce.")

        wc_url = f"{self.woo_url.rstrip('/')}/wp-json/wc/v3/orders"
        wc_auth = (self.woo_key, self.woo_secret)
        page = 1
        pedidos_total = []

        # Obtener todos los pedidos de WooCommerce
        while True:
            params = {'per_page': 100, 'page': page}
            try:
                _logger.info(f"Obteniendo página {page} de pedidos desde: {wc_url}")
                response = requests.get(wc_url, auth=wc_auth, params=params, timeout=10)
                response.raise_for_status()
                pedidos = response.json()
                if not pedidos:
                    _logger.info(f"No se encontraron pedidos en la página {page}. Terminando recolección.")
                    break
                pedidos_total.extend(pedidos)
                page += 1
            except requests.exceptions.RequestException as e:
                _logger.error(f"Error al obtener pedidos de WooCommerce: {str(e)}")
                raise ValidationError(f"Error al conectar con WooCommerce: {str(e)}")

        _logger.info(f"Total de pedidos obtenidos de WooCommerce: {len(pedidos_total)}")

        # Sincronizar cancelaciones de Odoo a WooCommerce
        cancelled_orders = self.env['sale.order'].search([
            ('state', '=', 'cancel'),
            ('woo_order_id', '!=', False),
            ('client_order_ref', '!=', False),
            ('client_order_ref', '!=', '')
        ])
        for order in cancelled_orders:
            try:
                order_number = str(order.client_order_ref).strip('#').strip()
                woo_order_id = order.woo_order_id
                _logger.info(f"Procesando cancelación de pedido Odoo #{order_number}...")
                if woo_order_id:
                    check_url = f"{wc_url}/{woo_order_id}"
                    response = requests.get(check_url, auth=wc_auth, timeout=10)
                    response.raise_for_status()
                    wc_order = response.json()
                else:
                    check_url = f"{wc_url}?search={order_number}"
                    response = requests.get(check_url, auth=wc_auth, timeout=10)
                    response.raise_for_status()
                    wc_orders = response.json()
                    wc_order = next((o for o in wc_orders if str(o.get('number')).strip('#').strip() == order_number), None)

                if not wc_order:
                    _logger.warning(f"Pedido #{order_number} no encontrado en WooCommerce.")
                    continue

                woo_order_id = wc_order.get('id')
                woo_status = wc_order.get('status')
                if woo_status != 'cancelled':
                    update_url = f"{wc_url}/{woo_order_id}"
                    update_data = {'status': 'cancelled'}
                    response = requests.put(update_url, auth=wc_auth, json=update_data, timeout=10)
                    response.raise_for_status()
                    _logger.info(f"Pedido #{order_number} actualizado a 'cancelled' en WooCommerce.")
                else:
                    _logger.info(f"Pedido #{order_number} ya está cancelado en WooCommerce.")
            except Exception as e:
                _logger.error(f"Error al procesar cancelación de pedido Odoo #{order_number}: {str(e)}")
                continue

        # Sincronizar pedidos de WooCommerce a Odoo
        for pedido in pedidos_total:
            try:
                order_id = pedido.get('id')
                order_number = str(pedido.get('number')).strip('#').strip()
                woo_status = pedido.get('status')
                _logger.info(f"Procesando pedido WooCommerce #{order_number} (ID: {order_id}, Estado: {woo_status})")

                # Verificar si el pedido ya existe
                existing_order = self.env['sale.order'].search([
                    '|',
                    ('client_order_ref', '=', order_number),
                    ('woo_order_id', '=', str(order_id))
                ], limit=1)
                if existing_order:
                    _logger.info(f"Pedido {order_number} ya existe en Odoo con ID {existing_order.id}.")
                    # Cancelar órdenes de entrega duplicadas
                    pickings = existing_order.picking_ids.filtered(lambda p: p.state != 'cancel')
                    if len(pickings) > 1:
                        _logger.warning(f"Se encontraron {len(pickings)} órdenes de entrega activas para {order_number}.")
                        for picking in pickings.sorted(key=lambda p: p.id)[1:]:
                            picking.action_cancel()
                            _logger.info(f"Orden de entrega {picking.name} cancelada.")
                    # Actualizar estado si es necesario
                    if existing_order.state != 'cancel' and existing_order.woo_status != woo_status:
                        existing_order.write({'woo_status': woo_status})
                        _logger.info(f"woo_status actualizado a '{woo_status}' en pedido Odoo #{order_number}")
                    if woo_status in ['cancelled', 'refunded'] and existing_order.state not in ['cancel', 'done']:
                        existing_order.with_context(preserve_woo_status=True).action_cancel()
                        if woo_status == 'refunded':
                            existing_order.write({'woo_status': 'refunded'})
                        _logger.info(f"Pedido {order_number} cancelado en Odoo.")
                    continue

                if woo_status not in ['pending', 'processing', 'on-hold', 'completed', 'failed', 'refunded']:
                    _logger.warning(f"Estado de pedido {order_number} ({woo_status}) no manejado.")
                    continue

                # Obtener datos del cliente
                customer_data = pedido.get('billing', {})
                customer_email = customer_data.get('email', '')
                customer_name = f"{customer_data.get('first_name', '')} {customer_data.get('last_name', '')}".strip() or 'Cliente WooCommerce'

                partner = self.env['res.partner'].search([('email', '=', customer_email)], limit=1)
                if not partner:
                    partner_data = {
                        'name': customer_name,
                        'email': customer_email,
                        'phone': customer_data.get('phone', ''),
                        'street': customer_data.get('address_1', ''),
                        'street2': customer_data.get('address_2', ''),
                        'city': customer_data.get('city', ''),
                        'zip': customer_data.get('postcode', ''),
                        'country_id': self.env['res.country'].search([('code', '=', customer_data.get('country', ''))], limit=1).id or False,
                        'type': 'contact',
                    }
                    partner = self.env['res.partner'].create(partner_data)
                    _logger.info(f"Cliente creado: {customer_name} (ID: {partner.id})")

                # Crear partner_shipping_id
                shipping_data = pedido.get('shipping', {})
                shipping_name = f"{shipping_data.get('first_name', '')} {shipping_data.get('last_name', '')}".strip() or customer_name
                shipping_partner = partner
                if shipping_data.get('address_1') or shipping_data.get('city'):
                    shipping_partner = self.env['res.partner'].search([
                        ('parent_id', '=', partner.id),
                        ('type', '=', 'delivery'),
                        ('street', '=', shipping_data.get('address_1', '')),
                        ('city', '=', shipping_data.get('city', '')),
                    ], limit=1)
                    if not shipping_partner:
                        shipping_partner_data = {
                            'name': shipping_name or f"{customer_name} - Dirección de Entrega",
                            'parent_id': partner.id,
                            'type': 'delivery',
                            'email': customer_email,
                            'phone': shipping_data.get('phone', '') or partner.phone or '',
                            'street': shipping_data.get('address_1', ''),
                            'street2': shipping_data.get('address_2', ''),
                            'city': shipping_data.get('city', ''),
                            'zip': shipping_data.get('postcode', ''),
                            'country_id': self.env['res.country'].search([('code', '=', shipping_data.get('country', ''))], limit=1).id or partner.country_id.id or False,
                        }
                        shipping_partner = self.env['res.partner'].create(shipping_partner_data)
                        _logger.info(f"Dirección de entrega creada: {shipping_partner.name} (ID: {shipping_partner.id})")

                final_shipping_partner = self.partner_shipping_id if self.partner_shipping_id else shipping_partner

                # Preparar las líneas del pedido
                order_lines = []
                for item in pedido.get('line_items', []):
                    sku = item.get('sku')
                    quantity = item.get('quantity', 1)
                    product = self.env['product.product'].search([('default_code', '=', sku)], limit=1)
                    if not product:
                        _logger.warning(f"Producto con SKU {sku} no encontrado en Odoo.")
                        continue
                    price_unit = float(item.get('price', 0.0) or item.get('subtotal', 0.0)) / quantity if quantity else 1
                    order_lines.append((0, 0, {
                        'product_id': product.id,
                        'product_uom_qty': quantity,
                        'price_unit': price_unit,
                        'name': item.get('name', '') or 'Producto sin SKU',
                        'warehouse_id': self.warehouse_id.id if self.warehouse_id else False,
                    }))

                if not order_lines:
                    _logger.warning(f"No se encontraron líneas válidas para el pedido {order_number}.")
                    continue

                # Convertir la fecha
                date_created = pedido.get('date_created')
                if date_created:
                    try:
                        date_created = datetime.strptime(date_created[:19], '%Y-%m-%dT%H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
                    except ValueError:
                        date_created = fields.Datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                else:
                    date_created = fields.Datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # Usar almacén por defecto
                default_warehouse = self.warehouse_id or self.env['stock.warehouse'].search([('company_id', '=', self.env.company.id)], limit=1)
                if not default_warehouse:
                    _logger.error(f"No se encontró un almacén por defecto para el pedido {order_number}.")
                    raise ValidationError("No se encontró un almacén por defecto.")
                default_location_dest = default_warehouse.lot_stock_id

                # Crear el pedido de venta
                order_data = {
                    'partner_id': partner.id,
                    'partner_shipping_id': final_shipping_partner.id,
                    'client_order_ref': order_number,
                    'woo_order_id': str(order_id),
                    'woo_status': woo_status,
                    'date_order': date_created,
                    'order_line': order_lines,
                    'state': 'draft',
                    'note': pedido.get('customer_note', ''),
                    'warehouse_id': default_warehouse.id,
                    'location_dest_id': default_location_dest.id,
                }
                # Crear con contexto para evitar órdenes de entrega adicionales
                with self.env.cr.savepoint():
                    sale_order = self.env['sale.order'].create(order_data)
                    _logger.info(f"Pedido {order_number} creado en Odoo con ID: {sale_order.id}")

                    # Confirmar el pedido con contexto para controlar entregas
                    if woo_status not in ['failed', 'refunded']:
                        try:
                            sale_order.with_context(disable_extra_picking=True).action_confirm()
                            _logger.info(f"Pedido {order_number} confirmado en Odoo.")
                            # Verificar y cancelar órdenes de entrega duplicadas
                            pickings = sale_order.picking_ids.filtered(lambda p: p.state != 'cancel')
                            if len(pickings) > 1:
                                _logger.warning(f"Se generaron {len(pickings)} órdenes de entrega activas para {order_number}.")
                                for picking in pickings.sorted(key=lambda p: p.id)[1:]:
                                    picking.action_cancel()
                                    _logger.info(f"Orden de entrega {picking.name} cancelada.")
                            # Validar la primera orden de entrega
                            if pickings:
                                picking = pickings[0]
                                picking.action_assign()
                                try:
                                    picking.button_validate()
                                    _logger.info(f"Orden de entrega {picking.name} validada, afectando al stock real.")
                                except Exception as e:
                                    _logger.error(f"Error al validar entrega {picking.name}: {str(e)}")
                        except Exception as e:
                            _logger.error(f"Error al confirmar o validar entrega para {order_number}: {str(e)}")
                            sale_order.unlink()
                            continue

            except Exception as e:
                _logger.error(f"Error general al procesar pedido {order_number}: {str(e)}")
                continue

        self.env.cr.commit()
        _logger.info("sincronizarPedidos finalizado")
        return True

    def sincronizarTodo(self):
        """Ejecutar sincronización completa: primero pedidos, luego productos."""
        self.ensure_one()
        _logger.info(f"sincronizarTodo iniciado para {self.name} (ID: {self.id})")

        try:
            _logger.info("Ejecutando sincronizarPedidos...")
            self.sincronizarPedidos()
            self.env['product.product'].search([])._compute_quantities()
            _logger.info("sincronizarPedidos completado con éxito")

            _logger.info("Ejecutando sincronizarProductos...")
            self.sincronizarProductos()
            _logger.info("sincronizarProductos completado con éxito")

            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Sincronización Completa',
                    'message': 'Pedidos y productos sincronizados exitosamente con WooCommerce.',
                    'type': 'success',
                    'sticky': False,
                }
            }
        except Exception as e:
            _logger.error(f"Error en sincronizarTodo: {str(e)}")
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

    def cron_sincronizar_todo(self):
        """Sincronización automática completa mediante cron."""
        _logger.info("cron_sincronizar_todo iniciado")
        registros = self.search([('active', '=', True)])
        _logger.info(f"Se encontraron {len(registros)} registros activos para sincronización completa")
        for registro in registros:
            try:
                _logger.info(f"Sincronización completa para: {registro.name}")
                registro.sincronizarTodo()
            except Exception as e:
                _logger.error(f"Error en sincronización automática para {registro.name}: {e}")
                continue
        _logger.info("cron_sincronizar_todo finalizado")

    def actionExportarProductos(self):
        """Abrir un wizard para confirmar la exportación de productos."""
        _logger.info("actionExportarProductos llamado")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Confirmar Exportación de Productos',
            'res_model': 'exportar.productos.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_woocommerce_lego_id': self.id},
        }

    def exportarProductosAWoocommerce(self):
        """Exportar productos de Odoo a WooCommerce."""
        self.ensure_one()
        _logger.info("exportarProductosAWoocommerce iniciado")

        if not all([self.woo_url, self.woo_key, self.woo_secret, self.wp_username, self.wp_app_password]):
            _logger.error("Error: Configura correctamente las claves de WooCommerce y WordPress.")
            raise ValidationError("Configura correctamente las claves de WooCommerce y WordPress.")

        wc_url = f"{self.woo_url.rstrip('/')}/wp-json/wc/v3/products"
        wc_auth = (self.woo_key, self.woo_secret)
        media_url = f"{self.woo_url.rstrip('/')}/wp-json/wp/v2/media"
        wp_auth = (self.wp_username, self.wp_app_password)
        headers_json = {'Content-Type': 'application/json'}

        productos_odoo = self.env['product.template'].search([
            ('default_code', '!=', False),
            ('active', '=', True)
        ])

        _logger.info(f"Se encontraron {len(productos_odoo)} productos para exportar: {[p.name for p in productos_odoo]}")

        if not productos_odoo:
            _logger.warning("No hay productos activos con SKU para exportar. Finalizando sin errores.")
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Sin Productos para Exportar',
                    'message': 'No se encontraron productos activos con SKU para exportar.',
                    'type': 'warning',
                    'sticky': False,
                }
            }

        for producto in productos_odoo:
            try:
                _logger.info(f"Exportando producto: {producto.default_code}: {producto.name}")

                categories = []
                CATALOGO_COMPLETO_ID = 229

                if producto.categ_id:
                    if producto.categ_id.name == "Catálogo Completo":
                        categories = [{'id': CATALOGO_COMPLETO_ID}]
                        _logger.info(f"Asignando categoría 'Catálogo Completo' (ID: {CATALOGO_COMPLETO_ID}) para producto {producto.default_code}")
                    elif hasattr(producto.categ_id, 'woocommerce_id') and producto.categ_id.woocommerce_id:
                        categories = [{'id': producto.categ_id.woocommerce_id}]
                        _logger.info(f"Asignando categoría con woocommerce_id {producto.categ_id.woocommerce_id} para producto {producto.default_code}")
                    else:
                        categories = [{'id': CATALOGO_COMPLETO_ID}]
                        _logger.info(f"No se encontró woocommerce_id válido, asignando 'Catálogo Completo' por defecto para producto {producto.default_code}")
                else:
                    categories = [{'id': CATALOGO_COMPLETO_ID}]
                    _logger.info(f"No se encontró categ_id, asignando 'Catálogo Completo' por defecto para producto {producto.default_code}")

                meta_data = [
                    {'key': 'articulo', 'value': producto.default_code or ''},
                    {'key': 'edad', 'value': str(producto.edad) if hasattr(producto, 'edad') and producto.edad else ''},
                    {
                        'key': 'dimensiones',
                        'value': f"{producto.length or 0} x {producto.width or 0} x {producto.height or 0} {producto.unidad or 'cm'}"
                    },
                    {'key': 'piezas', 'value': str(producto.piezas) if hasattr(producto, 'piezas') and producto.piezas else ''},
                    {'key': 'advertencia_de_seguridad', 'value': producto.responsabilidad or '' if hasattr(producto, 'responsabilidad') else ''},
                    {'key': 'fabricante', 'value': producto.fabricante or '' if hasattr(producto, 'fabricante') else ''},
                    {'key': 'responsable_de_productos_en_la_ue', 'value': producto.advertencia or '' if hasattr(producto, 'advertencia') else ''},
                ]

                producto_data = {
                    'name': producto.name,
                    'sku': producto.default_code,
                    'regular_price': str(producto.list_price),
                    'description': producto.description or '',
                    'short_description': producto.descripcion or '',
                    'status': 'publish',
                    'manage_stock': True,
                    'stock_quantity': int(producto.qty_available),
                    'images': [],
                    'weight': str(producto.weight or '0'),
                    'stock_status': 'instock' if producto.qty_available > 0 else 'outofstock',
                    'categories': categories,
                    'meta_data': meta_data
                }

                _logger.info(f"Datos del producto a exportar: {producto_data}")

                if producto.image_1920:
                    try:
                        _logger.info(f"Procesando imagen para {producto.default_code}. Longitud: {len(producto.image_1920)}")
                        image_bytes = base64.b64decode(producto.image_1920)
                        _logger.info(f"Imagen decodificada: {len(image_bytes)} bytes")

                        image_type = imghdr.what(None, h=image_bytes[:32])
                        if image_type == 'jpeg':
                            content_type = 'image/jpeg'
                            ext = 'jpg'
                        elif image_type == 'png':
                            content_type = 'image/png'
                            ext = 'png'
                        else:
                            _logger.warning(f"Tipo de imagen desconocido: {image_type}. Usando JPEG.")
                            content_type = 'image/jpeg'
                            ext = 'jpg'

                        files = {
                            'file': (f"{producto.default_code}.{ext}", image_bytes, content_type)
                        }
                        headers = {'Content-Disposition': f'attachment; filename="{producto.default_code}.{ext}"'}
                        _logger.info(f"Subiendo imagen a {media_url}")
                        media_response = requests.post(
                            media_url,
                            auth=wp_auth,
                            files=files,
                            headers=headers,
                            timeout=10
                        )
                        media_response.raise_for_status()
                        _logger.info(f"Respuesta de subida: {media_response.status_code}")
                        image_info = media_response.json()
                        image_id = image_info.get('id')
                        producto_data['images'].append({
                            'id': image_id,
                            'position': 0
                        })
                        _logger.info(f"Imagen subida con ID {image_id}")
                    except (requests.exceptions.RequestException, base64.binascii.Error, Exception) as e:
                        _logger.error(f"Error al procesar imagen: {e}")
                        continue

                try:
                    check_url = f"{wc_url}?sku={producto.default_code}"
                    _logger.info(f"Verificando existencia en WooCommerce: {check_url}")
                    check_response = requests.get(check_url, auth=wc_auth, timeout=10)
                    check_response.raise_for_status()

                    if check_response.status_code == 200 and check_response.json():
                        woo_product = check_response.json()[0]
                        _logger.info(f"Producto encontrado con ID {woo_product['id']}")
                        response = requests.put(
                            f"{wc_url}/{woo_product['id']}",
                            auth=wc_auth,
                            headers=headers_json,
                            json=producto_data,
                            timeout=10
                        )
                        response.raise_for_status()
                        _logger.info(f"Producto actualizado: {producto.default_code}")
                    else:
                        _logger.info(f"Creando nuevo producto: {producto.default_code}")
                        response = requests.post(
                            wc_url,
                            auth=wc_auth,
                            headers=headers_json,
                            json=producto_data,
                            timeout=10
                        )
                        response.raise_for_status()
                        _logger.info(f"Producto creado: {producto.default_code}")

                    if hasattr(producto, 'actualizarVideosSQL') and hasattr(producto, 'update_woocommerce_videos'):
                        _logger.info(f"Sincronizando videos para {producto.default_code}")
                        producto.actualizarVideosSQL()
                        producto.update_woocommerce_videos()

                        verify_response = requests.get(f"{wc_url}/{woo_product.get('id', '')}", auth=wc_auth, timeout=10)
                        verify_response.raise_for_status()
                        updated_product = verify_response.json()
                        updated_meta_data = updated_product.get('meta_data', [])
                        updated_description = updated_product.get('description', '')
                        updated_short_description = updated_product.get('short_description', '')
                        updated_video_keys = [meta['key'] for meta in updated_meta_data if (meta['key'].startswith('video_') or meta['key'].startswith('_video_')) and meta['value']]
                        _logger.info(f"Claves de video y _video_ en WooCommerce después de exportar: {updated_video_keys}")
                        _logger.info(f"Descripción en WooCommerce después de exportar: {updated_description}")
                        _logger.info(f"Descripción corta en WooCommerce después de exportar: {updated_short_description}")
                        if updated_description != (producto.description or ''):
                            _logger.warning(f"La descripción no se actualizó correctamente. Esperado: {producto.description}, Recibido: {updated_description}")
                        if updated_short_description != (producto.descripcion or ''):
                            _logger.warning(f"La descripción corta no se actualizó correctamente. Esperado: {producto.descripcion}, Recibido: {updated_short_description}")

                except (requests.exceptions.RequestException, ValueError) as e:
                    _logger.error(f"Error al exportar/actualizar {producto.default_code}: {e}")
                    if hasattr(e, 'response') and e.response:
                        _logger.error(f"Respuesta de WooCommerce: {e.response.text}")
                    continue

            except Exception as e:
                _logger.error(f"Error general al procesar producto: {e}")
                continue

        _logger.info(f"Exportación completada para {self.name}")
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Exportación Completada',
                'message': 'Los productos y sus videos han sido exportados y sincronizados con WooCommerce.',
                'type': 'success',
                'sticky': False,
            }
        }

    def exportarProductosCron(self):
        """Exportación automática de productos mediante cron."""
        _logger.info("exportarProductosCron iniciado")
        registros = self.search([('active', '=', True)])
        _logger.info(f"Se encontraron {len(registros)} registros activos")
        for registro in registros:
            try:
                _logger.info(f"Exportación automática para: {registro.name}")
                registro.exportarProductosAWoocommerce()
            except Exception as e:
                _logger.error(f"Error en exportación automática: {e}")
                continue
        _logger.info("exportarProductosCron finalizado")

    def actionImportarProductos(self):
        """Abrir un wizard para confirmar la importación de productos."""
        _logger.info("actionImportarProductos llamado")
        return {
            'type': 'ir.actions.act_window',
            'name': 'Confirmar Importación de Productos',
            'res_model': 'importar.productos.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_woocommerce_lego_id': self.id},
        }

    def importarProductosDesdeWoocommerce(self):
        """Importar productos con metadatos personalizados y descarga de imágenes."""
        # Procesamiento de metadatos únicos:
        # - edad, piezas, advertencia_de_seguridad
        # - fabricante, dimensiones, responsabilidad
        # - Descarga automática de imágenes
        self.ensure_one()
        _logger.info("importarProductosDesdeWoocommerce iniciado")

        if not all([self.woo_url, self.woo_key, self.woo_secret]):
            _logger.error("Error: Configura correctamente las claves de WooCommerce.")
            raise ValidationError("Configura correctamente las claves de WooCommerce.")

        wc_url = f"{self.woo_url.rstrip('/')}/wp-json/wc/v3/products"
        wc_auth = (self.woo_key, self.woo_secret)
        page = 1
        productos_total = []

        while True:
            params = {'per_page': 100, 'page': page}
            try:
                _logger.info(f"Obteniendo página {page} desde: {wc_url}")
                response = requests.get(wc_url, auth=wc_auth, params=params, timeout=10)
                response.raise_for_status()
                productos = response.json()
                if not productos:
                    _logger.info(f"No se encontraron productos en la página {page}. Terminando recolección.")
                    break
                productos_total.extend(productos)
                page += 1
            except requests.exceptions.RequestException as e:
                _logger.error(f"Error al obtener productos de WooCommerce: {str(e)}")
                raise ValidationError(f"Error al conectar con WooCommerce: {str(e)}")

        _logger.info(f"Total de productos obtenidos de WooCommerce: {len(productos_total)}")

        default_categ_id = self.env['product.category'].search([('name', '=', 'Catálogo Completo')], limit=1)
        if not default_categ_id:
            default_categ_id = self.env['product.category'].create({'name': 'Catálogo Completo'})
            _logger.info(f"Categoría 'Catálogo Completo' creada con ID {default_categ_id.id}")

        for producto in productos_total:
            try:
                product_id = producto.get('id')
                if not product_id or product_id == 0:
                    _logger.warning(f"Producto con ID inválido: {producto.get('name', 'Desconocido')}. Saltando.")
                    continue
                sku = producto.get('sku')
                if not sku:
                    _logger.warning(f"Producto sin SKU en WooCommerce: {producto.get('name', 'Desconocido')}. Saltando.")
                    continue

                product_data = {
                    'name': producto.get('name', 'Producto sin nombre'),
                    'default_code': sku,
                    'list_price': float(producto.get('regular_price', 0.0)),
                    'description': producto.get('description', ''),
                    'description_sale': producto.get('short_description', ''),
                    'weight': float(producto.get('weight', 0.0)),
                    'type': 'product',
                    'categ_id': default_categ_id.id,
                    'active': True,
                }

                meta_data = producto.get('meta_data', [])
                for meta in meta_data:
                    key = meta.get('key')
                    value = meta.get('value')
                    if key == 'edad' and value:
                        product_data['edad'] = value
                    elif key == 'piezas' and value:
                        product_data['piezas'] = value
                    elif key == 'advertencia_de_seguridad' and value:
                        product_data['responsabilidad'] = value
                    elif key == 'fabricante' and value:
                        product_data['fabricante'] = value
                    elif key == 'responsable_de_productos_en_la_ue' and value:
                        product_data['advertencia'] = value
                    elif key == 'dimensiones' and value:
                        try:
                            dims = value.split('x')
                            if len(dims) >= 3:
                                product_data['length'] = float(dims[0].strip())
                                product_data['width'] = float(dims[1].strip())
                                product_data['height'] = float(dims[2].strip().split()[0])
                                product_data['unidad'] = dims[2].strip().split()[1] if len(dims[2].strip().split()) > 1 else 'cm'
                        except (ValueError, IndexError):
                            _logger.warning(f"Dimensiones inválidas para SKU {sku}: {value}")

                images = producto.get('images', [])
                if images:
                    try:
                        main_image_url = images[0].get('src')
                        if main_image_url:
                            _logger.info(f"Descargando imagen para SKU {sku} desde: {main_image_url}")
                            image_response = requests.get(main_image_url, timeout=10)
                            image_response.raise_for_status()
                            image_bytes = image_response.content
                            image_type = imghdr.what(None, h=image_bytes[:32])
                            if image_type in ['jpeg', 'png']:
                                product_data['image_1920'] = base64.b64encode(image_bytes).decode('utf-8')
                                _logger.info(f"Imagen descargada y codificada para SKU {sku}")
                            else:
                                _logger.warning(f"Tipo de imagen no soportado para SKU {sku}: {image_type}")
                    except (requests.exceptions.RequestException, Exception) as e:
                        _logger.error(f"Error al descargar imagen para SKU {sku}: {str(e)}")

                producto_odoo = self.env['product.template'].search([('default_code', '=', sku)], limit=1)
                if producto_odoo:
                    _logger.info(f"Actualizando producto existente con SKU {sku}")
                    producto_odoo.write(product_data)
                else:
                    _logger.info(f"Creando nuevo producto con SKU {sku}")
                    self.env['product.template'].create(product_data)

            except Exception as e:
                _logger.error(f"Error al procesar producto con SKU {sku}: {str(e)}")
                continue

        _logger.info("importarProductosDesdeWoocommerce finalizado")
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Importación Completada',
                'message': 'Los productos han sido importados exitosamente desde WooCommerce.',
                'type': 'success',
                'sticky': False,
            }
        }