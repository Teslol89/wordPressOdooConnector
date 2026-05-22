# 🧱 WooCommerce Lego ─ Documentación Técnica

<div align="center">

[![Odoo](https://img.shields.io/badge/Odoo-16.0-714B67?style=for-the-badge&logo=odoo&logoColor=white)](https://www.odoo.com/)
[![WooCommerce](https://img.shields.io/badge/WooCommerce-REST_API-96588A?style=for-the-badge&logo=woocommerce&logoColor=white)](https://woocommerce.github.io/woocommerce-rest-api-docs/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge&logo=copyright&logoColor=white)](#-copyright-y-licencia)
[![Version](https://img.shields.io/badge/Version-1.06082025-blue?style=for-the-badge&logo=semver&logoColor=white)](https://github.com/Teslol89/woocommerce-lego/releases)

</div>

---

## 📋 Información del módulo

| 🏷️ Campo | 📝 Valor |
|----------|----------|
| **📦 Nombre** | WooCommerce Lego |
| **🔢 Versión** | 1.06082025 |
| **👨‍💻 Autores** | David Carreres Gómez “Byborax” 🎯<br>Juan Marcos Cobas Verdeguer “Teslol” 🚀 |
| **⚖️ Licencia** | Propietaria – Todos los derechos reservados |
| **🔧 Compatibilidad** | Odoo 16 Community Edition |
| **🏪 Categoría** | eCommerce |
| **🌐 Plataformas** | WordPress + WooCommerce ↔️ Odoo 16 |

---

## 🚀 Descripción general

**WooCommerce Lego** es un módulo de integración bidireccional entre **WooCommerce (WordPress)** y **Odoo 16 Community** que permite:

- ✅ Sincronización de productos (metadatos, imágenes y 🎥 videos)  
- 📦 Sincronización de pedidos y órdenes de entrega  
- 👥 Sincronización de clientes y direcciones  
- 📊 Gestión de stock en tiempo real  
- 📈 Dashboard de estadísticas y monitorización  

---

## 📚 Tabla de contenidos
- [🏗️ Arquitectura del módulo](#-arquitectura-del-módulo)
  - [📁 Estructura de archivos](#-estructura-de-archivos)
  - [🔗 Dependencias](#-dependencias)
- [🗄️ Modelos de datos](#-modelos-de-datos)
  - [🧩 WooCommerceLego (woocommerce.lego)](#-woocommercelego-woocommercelego)
  - [🛒 SaleOrder (extensión)](#-saleorder-extensión)
  - [📦 OrdenesEntregas (extensión)](#-ordenesentregas-extensión)
  - [👤 ResPartner (extensión)](#-respartner-extensión)
- [🧙‍♂️ Wizards](#-wizards)
  - [📤 ExportarProductosWizard](#-exportarproductoswizard)
  - [📥 ImportarProductosWizard](#-importarproductoswizard)
  - [🔄 SincronizarProductosWizard](#-sincronizarproductoswizard)
- [🌐 API de WooCommerce](#-api-de-woocommerce)
  - [🎯 Endpoints utilizados](#-endpoints-utilizados)
  - [🔐 Autenticación](#-autenticación)
  - [📄 Paginación](#-paginación)
- [🗺️ Mapeo de metadatos](#-mapeo-de-metadatos)
  - [📊 Metadatos de WooCommerce → Odoo](#-metadatos-de-woocommerce--odoo)
  - [📏 Formato de dimensiones](#-formato-de-dimensiones)
- [🖼️ Gestión de imágenes](#-gestión-de-imágenes)
  - [📥 Importación](#-importación)
  - [✅ Validación](#-validación)
- [🎥 Gestión de videos](#-gestión-de-videos)
  - [🎬 Campos de video en productos](#-campos-de-video-en-productos)
  - [⚙️ Métodos de video](#-métodos-de-video)
  - [🔄 Sincronización de videos](#-sincronización-de-videos)
  - [✅ Verificación de videos en WooCommerce](#-verificación-de-videos-en-woocommerce)
- [📝 Logging y debugging](#-logging-y-debugging)
- [⚠️ Manejo de errores](#-manejo-de-errores)
- [🎨 Vistas y UI](#-vistas-y-ui)
- [🔒 Permisos y seguridad](#-permisos-y-seguridad)
- [⏰ Cron Jobs y automatización](#-cron-jobs-y-automatización)
- [👨‍💻 Configuración de desarrollo](#-configuración-de-desarrollo)
- [🧪 Testing y QA](#-testing-y-qa)
- [🔮 Mejoras futuras](#-mejoras-futuras)
- [📄 Copyright y licencia](#-copyright-y-licencia)

---

## 🏗️ Arquitectura del módulo
### 📁 Estructura de archivos

```
woocommerce_lego/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── woocommerce_lego.py      # Modelo principal
│   ├── sale_order.py            # Extensión de pedidos de venta
│   ├── ordenes_entregas.py      # Extensión de órdenes de entrega
│   └── res_partner.py           # Extensión de contactos
├── wizards/
│   ├── __init__.py
│   ├── exportarProductos.py
│   ├── importarProductos.py
│   └── sincronizarProductos.py
├── views/
│   ├── menu_views.xml
│   ├── dashboard_views.xml
│   ├── instancias_views.xml
│   ├── ventas_pedidos_views.xml
│   ├── ventas_entregas_views.xml
│   ├── ventasCompras_res_partner_views.xml
│   └── wizards_views.xml
├── security/
│   └── ir.model.access.csv
├── data/
│   └── data.xml
└── static/
    ├── src/css/kanban.css
    └── src/js/woocommerce_lego_kanban.js
```

### 🔗 Dependencias

**Módulos Odoo requeridos:**
- `base`
- `sale`
- `stock`
- `account`

**Librerías Python externas:**
- `requests` (para conectar con WooCommerce API)

## 🗄️ Modelos de datos
### 🧩 WooCommerceLego (woocommerce.lego)

**Modelo principal del conector**

#### Campos de Configuración Básica
```python
name = fields.Char(string='Nombre', required=True)
description = fields.Text(string='Descripción', required=True)
active = fields.Boolean(string='Active', default=True, readonly=True)
date = fields.Date(string='Fecha', required=True)
```

#### Configuración API WooCommerce
```python
woo_url = fields.Char(string='URL Tienda', required=True)
woo_key = fields.Char(string='Clave API', required=True)
woo_secret = fields.Char(string='Secret API', required=True)
```

#### Configuración WordPress
```python
wp_username = fields.Char(string='Usuario WordPress')
wp_app_password = fields.Char(string='Contraseña de Aplicación')
```

#### Estadísticas
```python
total_products = fields.Integer(string="Total de Productos", compute="_compute_product_counts", store=True)
synced_products = fields.Integer(string="Productos Sincronizados", compute="_compute_product_counts", store=True)
failed_products = fields.Integer(string="Productos Fallidos", compute="_compute_product_counts", store=True)
```

#### Configuración de Operaciones
```python
extra_info = fields.Char(string="Información Extra")
partner_shipping_id = fields.Many2one('res.partner', string="Dirección de Entrega por Defecto")
warehouse_id = fields.Many2one('stock.warehouse', string="Almacén por Defecto")
```

#### Métodos Principales

**`_compute_product_counts()`**
- Calcula estadísticas de productos activos con SKU
- Se ejecuta automáticamente y mediante cron jobs

**`sincronizarProductos()`**
- Sincroniza stock pronosticado de Odoo hacia WooCommerce
- Elimina productos de WooCommerce que no existen en Odoo
- Actualiza cantidades y estados de stock

**`sincronizarPedidos()`**
- Sincronización bidireccional de pedidos
- Importa pedidos de WooCommerce a Odoo
- Sincroniza cancelaciones de Odoo a WooCommerce
- Crea automáticamente órdenes de entrega

**`exportarProductosAWoocommerce()`**
- Exporta productos de Odoo a WooCommerce
- Incluye imágenes y metadatos personalizados
- Sincroniza videos si están configurados

**`importarProductosDesdeWoocommerce()`**
- Importa productos con metadatos desde WooCommerce
- Descarga automáticamente imágenes
- Mapea metadatos específicos (edad, piezas, dimensiones, etc.)

### 🛒 SaleOrder (extensión)

**Extiende el modelo `sale.order` de Odoo**

#### Campos Adicionales
```python
woo_order_id = fields.Char(string="Número de Pedido", help="ID del pedido en WooCommerce")
woo_status = fields.Selection([...], string="Estado en WooCommerce")
location_dest_id = fields.Many2one("stock.location", string="Ubicación de Destino", required=True)
```

#### Estados WooCommerce Soportados
- `on-hold`: En Espera
- `pending`: Pago Pendiente
- `processing`: Procesando
- `completed`: Completado
- `cancelled`: Cancelado
- `refunded`: Reembolsado

#### Métodos Sobrescritos

**`create()`**
- Valida ubicaciones de destino
- Crea automáticamente órdenes de entrega para pedidos con `woo_order_id`
- Configura movimientos de stock

**`action_cancel()`**
- Actualiza `woo_status` a 'cancelled' automáticamente

**`action_confirm()`**
- Previene creación de órdenes de entrega duplicadas

### 📦 OrdenesEntregas (extensión)

**Extiende el modelo `stock.picking` de Odoo**

#### Campos Adicionales
```python
woo_order_id = fields.Char(string='Número de Pedido', help="ID del pedido en WooCommerce")
update_in_woo = fields.Boolean(string='Actualizar en WooCommerce', help="Indica si la orden de entrega debe actualizarse en WooCommerce")
```

### 👤 ResPartner (extensión)

**Extiende el modelo `res.partner` de Odoo**

#### Métodos Adicionales
```python
def _get_default_pricelist(self):
    """Método para definir una tarifa predeterminada si es necesario."""
    return self.env['product.pricelist'].search([], limit=1).id or False
```

## 🧙‍♂️ Wizards
### 📤 ExportarProductosWizard

**Modelo:** `exportar.productos.wizard`

- Confirma exportación de productos a WooCommerce
- Ejecuta `exportarProductosAWoocommerce()` del conector

### 📥 ImportarProductosWizard

**Modelo:** `importar.productos.wizard`

- Confirma importación de productos desde WooCommerce
- Ejecuta `importarProductosDesdeWoocommerce()` del conector

### 🔄 SincronizarProductosWizard

**Modelo:** `sincronizar.productos.wizard`

- Confirma sincronización bidireccional completa
- Ejecuta sincronización de pedidos y productos secuencialmente

## 🌐 API de WooCommerce
### 🎯 Endpoints utilizados

**Productos:**
- `GET /wp-json/wc/v3/products` - Obtener productos
- `PUT /wp-json/wc/v3/products/{id}` - Actualizar producto
- `DELETE /wp-json/wc/v3/products/{id}` - Eliminar producto
- `POST /wp-json/wc/v3/products` - Crear producto

**Pedidos:**
- `GET /wp-json/wc/v3/orders` - Obtener pedidos
- `PUT /wp-json/wc/v3/orders/{id}` - Actualizar pedido

### 🔐 Autenticación

Utiliza autenticación HTTP básica con:
- Consumer Key (`woo_key`)
- Consumer Secret (`woo_secret`)

### 📄 Paginación

Implementa paginación automática con:
- `per_page`: 100 elementos por página
- `page`: Número de página incremental

## 🗺️ Mapeo de metadatos
### 📊 Metadatos de WooCommerce → Odoo

| Metadato WooCommerce | Campo Odoo | Tipo |
|---------------------|------------|------|
| `edad` | `edad` | Char |
| `piezas` | `piezas` | Char |
| `advertencia_de_seguridad` | `responsabilidad` | Text |
| `fabricante` | `fabricante` | Char |
| `responsable_de_productos_en_la_ue` | `advertencia` | Text |
| `dimensiones` | `length`, `width`, `height`, `unidad` | Float/Char |

### 📏 Formato de dimensiones

Formato esperado: `"L x W x H cm"`
- Ejemplo: `"32 x 16 x 24 cm"`
- Se parsea automáticamente a campos individuales

## 🖼️ Gestión de imágenes
### 📥 Importación

- Descarga automática desde URLs de WooCommerce
- Validación de formatos (JPEG, PNG)
- Codificación base64 para almacenamiento en Odoo
- Campo de destino: `image_1920`

### ✅ Validación

```python
image_type = imghdr.what(None, h=image_bytes[:32])
if image_type in ['jpeg', 'png']:
    product_data['image_1920'] = base64.b64encode(image_bytes).decode('utf-8')
```

## 🎥 Gestión de videos
### 🎬 Campos de video en productos

El módulo incluye soporte para videos mediante:

```python
# En product.template - campos implícitos según el código
# Se sincronizan videos mediante metadatos personalizados
```

### ⚙️ Métodos de video

```python
def actualizarVideosSQL(self):
    """Actualiza videos desde base de datos SQL personalizada"""

def update_woocommerce_videos(self):
    """Sincroniza videos con WooCommerce mediante metadatos"""
```

### 🔄 Sincronización de videos

En el método exportarProductosAWoocommerce():

```python
if hasattr(producto, 'actualizarVideosSQL') and hasattr(producto, 'update_woocommerce_videos'):
    _logger.info(f"Sincronizando videos para {producto.default_code}")
    producto.actualizarVideosSQL()
    producto.update_woocommerce_videos()
```


### ✅ Verificación de videos en WooCommerce

```python
# Verificación post-exportación
updated_video_keys = [meta['key'] for meta in updated_meta_data 
                     if (meta['key'].startswith('video_') or meta['key'].startswith('_video_')) 
                     and meta['value']]
_logger.info(f"Claves de video y _video_ en WooCommerce después de exportar: {updated_video_keys}")
```

## 📝 Logging y debugging
### 📝 Configuración de Logs

```python
import logging
_logger = logging.getLogger(__name__)
```

### 📝 Niveles de Log Utilizados

- `_logger.info()`: Operaciones exitosas
- `_logger.warning()`: Situaciones no críticas
- `_logger.error()`: Errores que requieren atención

### 📝 Logging de Eventos Importantes

- Creación/actualización de pedidos
- Sincronización de productos
- Errores de conexión con WooCommerce
- Discrepancias de stock

## ⚠️ Manejo de errores
### ⚠️ Excepciones Personalizadas

```python
from odoo.exceptions import ValidationError, UserError

# Validación de configuración
if not all([self.woo_url, self.woo_key, self.woo_secret]):
    raise ValidationError("Configura correctamente las claves de WooCommerce.")

# Errores de usuario
if not warehouse or not warehouse.lot_stock_id:
    raise UserError("No se encontró un almacén o ubicación de stock válida.")
```

### ⚠️ Manejo de Errores HTTP

```python
try:
    response = requests.get(url, auth=auth, params=params, timeout=10)
    response.raise_for_status()
    productos = response.json()
except requests.exceptions.RequestException as e:
    _logger.error(f"Error al conectar/obtener datos de WooCommerce: {str(e)}")
    raise ValidationError(f"Error al conectar con WooCommerce: {str(e)}")
```

## 🎨 Vistas y UI
### 🎨 Vista Kanban Personalizada

**Archivo:** `woocommerce_lego_kanban.js`

- Controlador personalizado para acciones de dropdown
- Notificaciones de estado
- Integración con RPC calls

### 🎨 Estilos CSS

**Archivo:** `kanban.css`

- Estilos para botones dropdown
- Hover effects
- Barras de progreso
- Estados activo/inactivo

### 🎨 Vistas XML

- **Dashboard:** Vista principal con estadísticas
- **Instancias:** Gestión de conectores
- **Pedidos de Venta:** Vista extendida con campos WooCommerce
- **Órdenes de Entrega:** Vista extendida con identificadores WooCommerce
- **Wizards:** Formularios de confirmación

## 🔒 Permisos y seguridad
### 🔒 Archivo de Acceso

**Archivo:** `ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_woocommerce_lego,access_woocommerce_lego,model_woocommerce_lego,,1,1,1,1
access_sincronizar_productos_wizard,access_sincronizar_productos_wizard,model_sincronizar_productos_wizard,,1,1,1,1
access_importar_productos_wizard,access_importar_productos_wizard,model_importar_productos_wizard,,1,1,1,1
access_exportar_productos_wizard,access_exportar_productos_wizard,model_exportar_productos_wizard,,1,1,1,1
```

### 🔒 Restricciones

- Campo `active` es de solo lectura y no se puede desmarcar
- Validación mediante constraint `_check_active()`

## ⏰ Cron Jobs y automatización
### ⏰ Recálculo de Productos

```python
def cron_recompute_product_count(self):
    records = self.search([])
    records._compute_product_counts()
    _logger.info("Conteo de productos actualizado por cron.")
```

### ⏰ Exportación Automática

```python
def exportarProductosCron(self):
    """Exportación automática de productos mediante cron."""
    registros = self.search([('active', '=', True)])
    for registro in registros:
        registro.exportarProductosAWoocommerce()
```

## 👨‍💻 Configuración de desarrollo
### 👨‍💻 Instalación de Dependencias

```bash
pip install requests
```

### 👨‍💻 Configuración de WooCommerce

1. Instalar plugin WooCommerce en WordPress
2. Generar claves API en WooCommerce > Settings > Advanced > REST API
3. Configurar permisos: Read/Write
4. Obtener Consumer Key y Consumer Secret

### 👨‍💻 Variables de Entorno

Configurar en el conector de Odoo:
- URL de la tienda (incluir protocolo https://)
- Consumer Key
- Consumer Secret
- Almacén por defecto
- Dirección de entrega por defecto (opcional)

## 🧪 Testing y QA
### 🧪 Casos de Prueba Recomendados

1. **Conexión API:**
   - Validar credenciales correctas
   - Manejar credenciales incorrectas
   - Timeout de conexión

2. **Sincronización de Productos:**
   - Productos existentes en ambos sistemas
   - Productos solo en Odoo
   - Productos solo en WooCommerce
   - Productos sin SKU

3. **Sincronización de Pedidos:**
   - Pedidos nuevos de WooCommerce
   - Cancelaciones desde Odoo
   - Estados intermedios
   - Productos no existentes en líneas

4. **Manejo de Imágenes:**
   - URLs válidas de imágenes
   - URLs inválidas
   - Formatos no soportados

### 🧪 Logs de Debug

Activar logging en Odoo para ver información detallada:
```python
# En settings de Odoo, establecer log level en DEBUG
# Revisar logs en /var/log/odoo/odoo.log
```

## 🔮 Mejoras futuras
### 🔮 Funcionalidades Pendientes

- Sincronización de categorías de productos
- Manejo de variantes de productos
- Sincronización de cupones y descuentos
- Reportes avanzados de sincronización
- Webhooks para sincronización en tiempo real

### 🔮   Optimizaciones

- Cache de productos para evitar llamadas API repetitivas
- Sincronización incremental basada en fechas de modificación
- Paralelización de operaciones de exportación/importación
- Compresión de imágenes antes del envío

---

**Nota:** Esta documentación está basada en la versión 1.06082025 del módulo. Para versiones futuras, consultar el changelog y actualizaciones correspondientes.

## 📄 Copyright y licencia

<div align="center">

### 🔒 Software propietario

© 2025 David Carreres Gómez “Byborax” & Juan Marcos Cobas Verdeguer “Teslol”.  
**Todos los derechos reservados.**

🚫 Se prohíbe la copia, distribución, modificación, uso comercial o cualquier otro uso no autorizado de este documento y del módulo **WooCommerce Lego**, salvo autorización expresa y por escrito de los autores.

Uso restringido exclusivamente a la entidad licenciada.

---

🏗️ Construido con: Odoo 16 Community | WooCommerce REST API | Python 3.8+  
📅 Última actualización: agosto 2025

</div>
