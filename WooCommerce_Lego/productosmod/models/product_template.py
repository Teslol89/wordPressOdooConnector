from odoo import models, fields, api # type: ignore
import pymysql # type: ignore
from odoo.exceptions import UserError, ValidationError # type: ignore
import logging
import requests # type: ignore

_logger = logging.getLogger(__name__)

# Configuración centralizada de la base de datos
DB_CONFIG = {
    'user': 'root',
    'password': '1234',
    'host': '127.0.0.1',
    'database': 'oxidoverde',
}

class ProductTemplate(models.Model):
    _inherit = 'product.template'
    
    inversion = fields.Boolean(string='Producto con Inversión:')
    plataforma = fields.Selection([
        ('amazon', 'Amazon'),
        ('ebay', 'Ebay'),
        ('miravia', 'Miravia'),
        ('nx3', 'NX3'),
        ('legoria', 'Legoria'),
        ('carrefour', 'Carrefour')],
        string='Plataforma de Venta',
        default='nx3')
    
    # Campos de la pestaña "General" (Atributos LEGO)
    re_factura = fields.Selection([
        ('no', 'No'),
        ('cost', 'A Costo'),
        ('sale', 'Precio de Venta')],
        string='Gastos de Re-Factura',
        default='no',
        help="Los gastos y las facturas del proveedor se pueden volver a facturar a un cliente.")
    
    product_id_type = fields.Selection([
        ('upc_code', 'UPC'),
        ('ean_code', 'EAN'),
        ('isbn_code', 'ISBN')],
        string='Código de Producto',
        default='ean_code',
        help="Tipo de código de referencia del producto.")

    origin_code = fields.Char(string='Código de país de origen', help="Código de origen del producto.")
    temporada = fields.Char(string='Temporada', help="Temporada del producto.")
    length = fields.Float(string='Longitud', help="Longitud del producto.")
    width = fields.Float(string='Ancho', help="Ancho del producto.")
    height = fields.Float(string='Altura', help="Altura del producto.")
    edad = fields.Selection([
        ('duplo', '1-5 años'),
        ('junior', '4-7 años'),
        ('infantiles', '6-12 años'),
        ('jovenes', '10-16 años'),
        ('adultos', '16+ años')], string='Edad', help="Edad recomendada del producto.")
    
    piezas = fields.Integer(string='Número de Piezas', help="Número de piezas del producto.")
    unidad = fields.Selection([
        ('cm', 'CM'),
        ('mm', 'MM'),
        ('g', 'G'),
        ('in', 'IN'),
        ('oz', 'OZ'),
        ('ft', 'FT OZ (EEUU)')],
        string='Unidades de medida',
        help="Unidades de medida de los juguetes.")    
    descripcion = fields.Text(string='Descripción', help="Descripción corta del producto.")
    
    # Campo para los enlaces de video.
    video_ids = fields.One2many(
        'product.video.line',
        'product_template_id',
        string="Vídeos",
        help="Enlaces a vídeos del producto (oEmbed)"
    )
    
    # Campos para la pestaña "Contabilidad (Experimental)"
    por_cobrar = fields.Char(
        string='Por Cobrar',
        help="Código o descripción para ingresos pendientes por cobrar.")
    por_pagar = fields.Char(
        string='Por Pagar',
        help="Código o descripción para gastos pendientes por pagar.")
    cuenta_diferencia_precio = fields.Char(
        string='Cantidad Diferencia de Precio',
        help="Código o descripción utilizada para depósitos de diferencias en el precio de venta y costo.")
    etiquetas_cuenta = fields.Char(
        string='Nombre de las Cuentas',
        help="Nombre para reportes contables y análisis.")
    is_experimental_accounting = fields.Boolean(
        string='Contabilidad Experimental',
        help="Indica si la contabilidad experimental está habilitada.")
    
    advertencia = fields.Char(string="Responsable producto UE:")
    fabricante = fields.Char(string="Fabricante:", default="LEGO")
    responsabilidad = fields.Char(string="Advertencia de seguridad:")
    
    # Campo para imágenes adicionales (pestaña Imágenes)
    image_ids = fields.Many2many(
        'ir.attachment',
        string="Imágenes Extras",
        help="Imágenes adicionales asociadas al producto.")
    
    attribute_variant_ids = fields.One2many(
        'product.attribute.variant.line',
        'product_template_id',
        string="Atributos y Variantes"
    )
    
    # Nuevo campo para la lista de precios personalizada
    custom_price_line_ids = fields.One2many(
        'product.custom.price.line',
        'product_template_id',
        string="Lista de Precios"
    )
    
    # Campo para el descuento
    descuento = fields.Float(string="Descuento: ", compute="_compute_descuento", store=True)
    descuentoCalc = fields.Float(string="Descuento Calculado: ", compute="_compute_descuentoC", store=True)
    
    @api.model
    def create(self, vals):
        _logger.info(f"Creando producto con vals: {vals.get('name', 'Sin nombre')}, video_ids: {vals.get('video_ids', [])}")
        if vals.get('inversion', False):
            precio = vals.get('list_price', 0.0)
            self.exportaraMySQL(
                vals.get('name', 'Producto sin nombre'), 
                vals.get('plataforma', 'nx3'), 
                precio
            )
        record = super(ProductTemplate, self).create(vals)
        _logger.info(f"Producto creado: id={record.id}, video_ids: {[(v.id, v.order_index, v.video_url) for v in record.video_ids]}")
        record.env.cr.commit()
        record.actualizarVideosSQL()
        record.update_woocommerce_videos()
        return record
    
    def write(self, vals):
        _logger.info(f"Actualizando productos con vals: {vals}")
        res = super(ProductTemplate, self).write(vals)
        for record in self:
            nombreproducto = vals.get('name', record.name)
            _logger.info(f"Producto actualizado: {nombreproducto}, id: {record.id}, video_ids: {[(v.id, v.order_index, v.video_url) for v in record.video_ids]}")
            record.env.cr.commit()  # Forzar commit
            record.actualizarVideosSQL()
            record.update_woocommerce_videos()
            
            if 'inversion' in vals:
                estado = 1 if vals['inversion'] else 0
                _logger.info(f"Actualizando estado en MySQL - Producto: {nombreproducto}, Estado: {estado}")
                record.actualizarEstadoSQL(nombreproducto, estado)
            
            if 'standard_price' in vals or 'descuento' in vals:
                precio_calculado = (record.standard_price * record.descuento) / 100.0
                _logger.info(f"Actualizando precio en MySQL - Producto: {nombreproducto}, Precio: {precio_calculado}")
                record.actualizarPrecioSQL(nombreproducto, precio_calculado)
            
            if 'plataforma' in vals:
                nuevo_valor_plataforma = vals.get('plataforma')
                _logger.info(f"Actualizando 'vendidoen' en MySQL - Producto: {nombreproducto}, Plataforma: {nuevo_valor_plataforma}")
                record.actualizarVendidoenSQL(nombreproducto, nuevo_valor_plataforma)
        
        return res
    
    def action_sincronizar_videos_mysql(self):
        _logger.info(f"Ejecutando sincronización manual para producto: {self.name}")
        self.actualizarVideosSQL()
        self.update_woocommerce_videos()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Sincronización Completada',
                'message': 'Los videos han sido sincronizados con MySQL y WooCommerce.',
                'type': 'success',
                'sticky': False,
            }
        }
    
    def conexionSQL(self):
        try:
            conexion = pymysql.connect(
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                host=DB_CONFIG['host'],
                database=DB_CONFIG['database'],
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            _logger.debug(f"Conexión MySQL establecida: {DB_CONFIG['host']}/{DB_CONFIG['database']}")
            return conexion
        except pymysql.Error as err:
            _logger.error(f"Error al conectar a MySQL: {err}")
            return None
    
    def exportaraMySQL(self, nombreproducto, plataforma, precio):
        _logger.info(f"Llamo a exportaraMySQL para {nombreproducto} con Plataforma: {plataforma}")
        
        plataformas_mapping = {
            'amazon': 1,
            'nx3': 2,
            'legoria': 3,
            'carrefour': 4,
            'ebay': 5,
            'miravia': 6,
        }
        plataforma_pos = plataformas_mapping.get(plataforma.lower(), 7)  # 7 para 'Desconocida'
        
        cx = self.conexionSQL()
        if not cx:
            _logger.error("No se pudo conectar con la base de datos.")
            raise UserError("Error de conexión con la base de datos.")

        try:
            with cx.cursor() as cursor:
                query = '''
                    INSERT INTO tbl_registroinversion 
                    (nombreProducto, fecha, vendidoen, estado, precio) 
                    VALUES (%s, NOW(), %s, %s, %s)
                '''
                cursor.execute(query, (nombreproducto, plataforma_pos, 1, precio))
            cx.commit()
            _logger.info(f"Registro insertado correctamente en tbl_registroinversion: {nombreproducto}")
        except pymysql.Error as err:
            _logger.error(f"Error al insertar en MySQL: {err}")
            raise UserError(f"Error al insertar en la base de datos: {err}")
        finally:
            cx.close()
            _logger.debug("Conexión MySQL cerrada.")

    def actualizarEstadoSQL(self, nombreproducto, estado):
        cx = self.conexionSQL()
        if cx:
            try:
                with cx.cursor() as cursor:
                    nombre = nombreproducto.lower()
                    if estado < 0 or estado > 2:
                        raise UserError(f"El estado {estado} es incorrecto")
                    query = 'UPDATE tbl_registroinversion SET estado = %s WHERE LOWER(nombreProducto) = %s'
                    cursor.execute(query, (estado, nombre))
                cx.commit()
                _logger.info(f"Estado actualizado en tbl_registroinversion: {nombreproducto}, estado: {estado}")
            except pymysql.Error as error:
                _logger.error(f"Error al actualizar estado en MySQL: {error}")
                raise UserError(f"Error al actualizar en la base de datos: {error}")
            finally:
                cx.close()
                _logger.debug("Conexión MySQL cerrada.")
        else:
            raise UserError("Error de conexión con la base de datos.")

    def actualizarVideosSQL(self):
        """Actualiza videos desde base de datos SQL personalizada"""
        _logger.info(f"Iniciando actualizarVideosSQL para producto: {self.name}, id: {self.id}")
        if not self.name:
            _logger.error("El nombre del producto está vacío.")
            raise UserError("El nombre del producto no puede estar vacío.")
        
        # Forzar commit y recarga
        self.env.cr.commit()
        self.env['product.video.line'].invalidate_cache()
        self.refresh()
        video_ids = self.video_ids
        _logger.info(f"video_ids recargados: {[(v.id, v.order_index, v.video_url) for v in video_ids]}")
        
        cx = self.conexionSQL()
        if not cx:
            _logger.error("No se pudo conectar a la base de datos MySQL.")
            raise UserError("Error de conexión con la base de datos MySQL.")
        
        try:
            with cx.cursor() as cursor:
                query_select = 'SELECT producto_id FROM tbl_productos WHERE LOWER(nombreProducto) = LOWER(%s)'
                cursor.execute(query_select, (self.name,))
                result = cursor.fetchone()
                
                if result:
                    producto_id = result['producto_id']
                    _logger.debug(f"Producto encontrado: producto_id={producto_id}")
                else:
                    _logger.info(f"Producto no encontrado, insertando: {self.name}")
                    query_insert = 'INSERT INTO tbl_productos (nombreProducto) VALUES (%s)'
                    cursor.execute(query_insert, (self.name,))
                    producto_id = cursor.lastrowid
                    _logger.info(f"Producto insertado en tbl_productos: producto_id={producto_id}")
                
                query_delete = 'DELETE FROM tbl_videos_productos WHERE producto_id = %s'
                cursor.execute(query_delete, (producto_id,))
                
                for video in video_ids:
                    _logger.debug(f"Video encontrado: id={video.id}, order_index={video.order_index}, url={video.video_url}")
                    if video.video_url:
                        query_insert = '''
                            INSERT INTO tbl_videos_productos 
                            (producto_id, video_index, video_url) 
                            VALUES (%s, %s, %s)
                        '''
                        cursor.execute(query_insert, (producto_id, video.order_index, video.video_url))
                        _logger.debug(f"Video insertado: producto_id={producto_id}, video_index={video.order_index}, url={video.video_url}")
                    else:
                        _logger.warning(f"URL de video vacía para order_index={video.order_index}, omitiendo.")
                
                _logger.info(f"Videos actualizados en tbl_videos_productos para {self.name}")
            cx.commit()
        except pymysql.Error as error:
            _logger.error(f"Error al actualizar/insertar videos en tbl_videos_productos: {error}")
            raise UserError(f"Error al actualizar videos en la base de datos: {error}")
        except Exception as e:
            _logger.error(f"Error inesperado en actualizarVideosSQL: {e}")
            raise UserError(f"Error inesperado al actualizar videos: {e}")
        finally:
            cx.close()
            _logger.debug("Conexión MySQL cerrada.")            

    def update_woocommerce_videos(self):
        """Sincroniza videos con WooCommerce mediante metadatos"""
        _logger.info(f"Actualizando videos en WooCommerce para producto: {self.name}, id: {self.id}, SKU: {self.default_code}")

        # Obtener configuración de WooCommerce
        woo_config = self.env['woocommerce.lego'].search([('active', '=', True)], limit=1)
        if not woo_config:
            _logger.warning("No se encontró configuración activa de WooCommerce. Omitiendo actualización.")
            return

        if not all([woo_config.woo_url, woo_config.woo_key, woo_config.woo_secret]):
            _logger.error("Configuración de WooCommerce incompleta (URL, key o secret).")
            return

        wc_url = f"{woo_config.woo_url}/wp-json/wc/v3/products"
        wc_auth = (woo_config.woo_key, woo_config.woo_secret)
        headers_json = {'Content-Type': 'application/json'}

        # Buscar el producto en WooCommerce por SKU
        if not self.default_code:
            _logger.warning(f"Producto {self.name} sin SKU. No se puede actualizar en WooCommerce.")
            return

        check_url = f"{wc_url}?sku={self.default_code}"
        try:
            _logger.debug(f"Consultando WooCommerce: {check_url}")
            check_response = requests.get(check_url, auth=wc_auth, timeout=10)
            check_response.raise_for_status()
            woo_products = check_response.json()
            if not woo_products:
                _logger.info(f"Producto con SKU {self.default_code} no existe en WooCommerce. No se actualizan videos.")
                return
            woo_product = woo_products[0]
            woo_product_id = woo_product['id']
            _logger.info(f"Producto encontrado en WooCommerce: ID {woo_product_id}, SKU: {self.default_code}")

            # Obtener meta_data existente
            current_meta_data = woo_product.get('meta_data', [])
            _logger.debug(f"meta_data actual en WooCommerce: {current_meta_data}")

            # Filtrar meta_data para mantener solo las claves no relacionadas con videos
            new_meta_data = [meta for meta in current_meta_data if not (meta['key'].startswith('video_') or meta['key'].startswith('_video_'))]

            # Añadir los videos actuales
            for video in self.video_ids:
                if video.video_url:
                    new_meta_data.append({
                        'key': f'video_{video.order_index}',
                        'value': video.video_url
                    })
                    new_meta_data.append({
                        'key': f'_video_{video.order_index}',
                        'value': f'field_68381a55779b6'  # Valor de campo personalizado para compatibilidad con ACF
                    })
                    _logger.debug(f"Añadiendo video a meta_data: key=video_{video.order_index}, url={video.video_url}")

            # Añadir claves video_* y _video_* obsoletas con valor vacío
            current_video_keys = {meta['key'] for meta in current_meta_data if meta['key'].startswith('video_') or meta['key'].startswith('_video_')}
            new_video_keys = {f'video_{video.order_index}' for video in self.video_ids if video.video_url}
            new_video_keys.update({f'_video_{video.order_index}' for video in self.video_ids if video.video_url})
            obsolete_video_keys = current_video_keys - new_video_keys
            for key in obsolete_video_keys:
                new_meta_data.append({
                    'key': key,
                    'value': ''
                })
                _logger.debug(f"Eliminando clave obsoleta: {key} con valor vacío")

            # Log de los videos que se enviarán
            video_keys = [meta['key'] for meta in new_meta_data if meta['key'].startswith('video_') and meta['value']]
            _logger.info(f"Claves de video enviadas a WooCommerce: {video_keys}")
            # Log de actualización del producto
            _logger.debug(f"meta_data enviado a WooCommerce: {new_meta_data}")

            # Actualizar el producto con el nuevo meta_data
            update_data = {
                'meta_data': new_meta_data
            }
            update_url = f"{wc_url}/{woo_product_id}"
            _logger.debug(f"Actualizando producto en WooCommerce: {update_url}, datos={update_data}")
            response = requests.put(update_url, auth=wc_auth, headers=headers_json, json=update_data, timeout=20)
            response.raise_for_status()
            _logger.info(f"Solicitud de actualización enviada para producto {self.default_code} (ID {woo_product_id})")

            # Verificar que el meta_data se actualizó correctamente
            verify_response = requests.get(f"{wc_url}/{woo_product_id}", auth=wc_auth, timeout=10)
            verify_response.raise_for_status()
            updated_product = verify_response.json()
            updated_meta_data = updated_product.get('meta_data', [])
            updated_video_keys = [meta['key'] for meta in updated_meta_data if (meta['key'].startswith('video_') or meta['key'].startswith('_video_')) and meta['value']]
            _logger.info(f"Claves de video y _video_ en WooCommerce después de la actualización: {updated_video_keys}")
            if updated_video_keys:
                _logger.warning(f"Se encontraron claves de video inesperadas en WooCommerce: {updated_video_keys}")
            else:
                _logger.info(f"Confirmado: todas las claves de video eliminadas o actualizadas correctamente para {self.default_code}")

        except requests.exceptions.RequestException as e:
            _logger.error(f"Error al actualizar videos en WooCommerce para {self.default_code}: {e}")
            if hasattr(e, 'response') and e.response:
                _logger.error(f"Error de WooCommerce: {e.response.text}")
            return
        
    @api.depends('plataforma')
    def _compute_descuento(self):
        for record in self:
            if record.inversion:
                record.descuento = record.valordescuento()
            else:
                record.descuento = 0.0

    def valordescuento(self):
        self.ensure_one()
        descuentos = {
            'amazon': 5,
            'ebay': 7,
            'miravia': 10,
            'nx3': 0.0,
            'legoria': 15,
            'carrefour': 20,
        }
        plataforma_val = self.plataforma or 'nx3'
        return descuentos.get(plataforma_val, 0.0)

    @api.depends('standard_price', 'descuento', 'plataforma', 'inversion')
    def _compute_descuentoC(self):
        for record in self:
            if record.inversion:
                record.descuentoCalc = record.calculodesc()
            else:
                record.descuentoCalc = 0.0

    def calculodesc(self):
        self.ensure_one()
        descuentos = float(self.descuento)
        precio = self.standard_price
        return (precio * descuentos) / 100.0
    
    def actualizarPrecioSQL(self, nombreproducto, precio):
        cx = self.conexionSQL()
        if cx:
            try:
                with cx.cursor() as cursor:
                    query = "UPDATE tbl_registroinversion SET precio = %s WHERE LOWER(nombreProducto) = %s"
                    cursor.execute(query, (precio, nombreproducto.lower()))
                cx.commit()
                _logger.info(f"Actualizado precio en MySQL para {nombreproducto}: {precio}")
            except pymysql.Error as error:
                _logger.error(f"Error al actualizar precio en MySQL: {error}")
                raise UserError(f"Error al actualizar precio: {error}")
            finally:
                cx.close()
                _logger.debug("Conexión MySQL cerrada.")
        else:
            raise UserError("Error de conexión con la base de datos.")

    def actualizarVendidoenSQL(self, nombreproducto, plataforma):
        plataformas_mapping = {
            'amazon': 1,
            'nx3': 2,
            'legoria': 3,
            'carrefour': 4,
            'ebay': 5,
            'miravia': 6,
        }
        plataforma_lower = plataforma.lower() if plataforma else 'nx3'
        valor_vendidoen = plataformas_mapping.get(plataforma_lower, 7)

        cx = self.conexionSQL()
        if cx:
            try:
                with cx.cursor() as cursor:
                    query = "UPDATE tbl_registroinversion SET vendidoen = %s WHERE LOWER(nombreProducto) = %s"
                    cursor.execute(query, (valor_vendidoen, nombreproducto.lower()))
                cx.commit()
                _logger.info(f"Actualizado vendidoen en MySQL para {nombreproducto}: {valor_vendidoen}")
            except pymysql.Error as error:
                _logger.error(f"Error al actualizar vendidoen en MySQL: {error}")
                raise UserError(f"Error al actualizar vendidoen: {error}")
            finally:
                cx.close()
                _logger.debug("Conexión MySQL cerrada.")
        else:
            raise UserError("Error de conexión con la base de datos.")

class ProductVideoLine(models.Model):
    _name = 'product.video.line'
    _description = 'Línea de Videos del Producto'

    product_template_id = fields.Many2one(
        'product.template',
        string='Producto',
        required=True,
        ondelete='cascade'
    )
    video_url = fields.Char(string='URL del Video', required=True)
    order_index = fields.Integer(string='Orden', required=True)

    @api.constrains('order_index')
    def _check_order_index(self):
        for record in self:
            if record.order_index < 1:
                raise ValidationError("El índice de orden debe ser mayor que 0.")

    _sql_constraints = [
        ('unique_order_index', 'UNIQUE(product_template_id, order_index)', 'El índice de orden debe ser único por producto.')
    ]

    @api.model
    def create(self, vals):
        _logger.info(f"Creando product.video.line con vals: {vals}")
        res = super(ProductVideoLine, self).create(vals)
        _logger.info(f"product.video.line creado: id={res.id}, order_index={res.order_index}, video_url={res.video_url}")
        res.product_template_id.env.cr.commit()
        res.product_template_id.actualizarVideosSQL()
        res.product_template_id.update_woocommerce_videos()
        return res

    def write(self, vals):
        _logger.info(f"Actualizando product.video.line id={self.id}, vals={vals}")
        res = super(ProductVideoLine, self).write(vals)
        _logger.info(f"product.video.line actualizado: id={self.id}, order_index={self.order_index}, video_url={self.video_url}")
        self.product_template_id.env.cr.commit()
        self.product_template_id.actualizarVideosSQL()
        self.product_template_id.update_woocommerce_videos()
        return res

    def unlink(self):
        """Elimina videos y sincroniza con MySQL y WooCommerce."""
        for video in self:
            _logger.info(f"Eliminando product.video.line id={video.id}, order_index={video.order_index}, video_url={video.video_url}")
        product_templates = self.mapped('product_template_id')
        res = super(ProductVideoLine, self).unlink()
        for product in product_templates:
            try:
                product.env.cr.commit()
                product.actualizarVideosSQL()
                product.update_woocommerce_videos()
                _logger.info(f"Sincronización completada para producto {product.name} tras eliminar video(s).")
            except Exception as e:
                _logger.error(f"Error al sincronizar producto {product.name} tras eliminar videos: {e}")
                raise UserError(f"Error al sincronizar producto {product.name}: {e}")
        return res

class ProductAttributeVariantLine(models.Model):
    _name = 'product.attribute.variant.line'
    _description = 'Línea de Atributos y Variaciones'

    name = fields.Char(string="Atributo", required=True)
    value = fields.Char(string="Valor")
    product_template_id = fields.Many2one(
        'product.template',
        string="Producto",
        required=True
    )

class ProductCustomPriceLine(models.Model):
    _name = 'product.custom.price.line'
    _description = 'Línea de Lista de Precios Personalizada'

    product_template_id = fields.Many2one(
        'product.template',
        string='Producto',
        required=True,
        ondelete='cascade'
    )
    tarifa = fields.Char(string="Tarifa")
    precio = fields.Float(
        string="Precio",
        compute="_compute_precio",
        store=True,
        help="Precio calculado basado en la regla de la tarifa."
    )
    regla = fields.Char(string="Regla")
    calculo = fields.Selection([
        ('fixed', 'Precio Fijo'),
        ('discount', 'Descuento'),
        ('formula', 'Fórmula'),
    ], string="Cálculo", required=True)
    basado_en = fields.Selection([
        ('cost', 'Coste'),
        ('sale', 'Precio de Venta'),
        ('other', 'Otra Tarifa'),
        ('reference', 'Precio de Referencia'),
    ], string="Basado en")
    applied_product_id = fields.Many2one(
        'product.product',
        string="Producto Aplicado",
        help="Producto sobre el que se aplica la regla"
    )
    descuento = fields.Float(string="Descuento (%)")

    @api.depends('product_template_id.standard_price', 'calculo', 'descuento', 'basado_en', 'tarifa')
    def _compute_precio(self):
        for record in self:
            pricelist_item = self.env['product.pricelist.item'].search([
                ('pricelist_id.name', '=', record.tarifa),
                ('display_price', '=', record.regla)
            ], limit=1)
            if pricelist_item and record.product_template_id:
                record.precio = pricelist_item._calculate_price_for_product(record.product_template_id)
            else:
                record.precio = 0.0