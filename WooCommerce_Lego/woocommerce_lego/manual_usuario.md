# WooCommerce Lego - Manual de Usuario

**Versión del módulo:** 1.06082025  
**Autores:** David Carreres y Juan Marcos Verdeguer  
**Licencia:** LGPL-3  
**Compatibilidad:** Odoo 16 Community

## 1. Introducción

WooCommerce Lego es un conector que permite integrar tu tienda WooCommerce (WordPress) con Odoo 16 Community, automatizando la sincronización de productos, pedidos, clientes y stock entre ambas plataformas.

### 1.1 ¿Qué hace este módulo?

- **Sincroniza productos** entre WooCommerce y Odoo (con imágenes y características)
- **Importa pedidos** de WooCommerce automáticamente a Odoo
- **Actualiza el stock** en WooCommerce basado en el inventario de Odoo
- **Crea clientes** automáticamente cuando llegan pedidos
- **Genera órdenes de entrega** para facilitar el procesamiento de pedidos

### 1.2 Beneficios

- Evita la duplicación manual de datos
- Mantiene el stock actualizado en tiempo real
- Centraliza la gestión de pedidos en Odoo
- Reduce errores humanos
- Ahorra tiempo en tareas administrativas

## 2. Requisitos Previos

### 2.1 En WooCommerce

1. **Tienda WooCommerce activa** en WordPress
2. **Plugin WooCommerce instalado** y configurado
3. **API REST activada** en WooCommerce
4. **Claves API generadas** con permisos de lectura/escritura

### 2.2 En Odoo

1. **Odoo 16 Community** instalado
2. **Módulos base activados:** Ventas, Inventario, Contabilidad
3. **Almacén configurado** con ubicaciones de stock
4. **Productos creados** con códigos SKU únicos

## 3. Instalación del Módulo

### 3.1 Pasos de Instalación

1. **Descargar el módulo** WooCommerce Lego
2. **Copiar la carpeta** `woocommerce_lego` en `/addons/` de Odoo
3. **Actualizar la lista de aplicaciones** en Odoo
4. **Buscar "WooCommerce LEGO"** en Apps
5. **Hacer clic en "Instalar"**

### 3.2 Verificación de Instalación

Después de instalar, verifica que aparezca:
- **Nuevo menú "WooCommerce"** en la barra principal
- **Submenos:** Dashboard, Instancias, Pedidos, Entregas

## 4. Configuración Inicial

### 4.1 Obtener Claves API de WooCommerce

1. **Ir a WordPress Admin** → WooCommerce → Settings
2. **Hacer clic en "Advanced"** → REST API
3. **Crear nueva clave API:**
   - Descripción: "Odoo Integration"
   - Usuario: Tu usuario administrador
   - Permisos: **Read/Write**
4. **Guardar y copiar:**
   - Consumer Key
   - Consumer Secret

### 4.2 Crear Instancia del Conector

1. **Ir a WooCommerce** → Instancias
2. **Hacer clic en "Crear"**
3. **Llenar los campos obligatorios:**
   - **Nombre:** "Mi Tienda WooCommerce"
   - **Descripción:** "Conector principal para mi tienda"
   - **Fecha:** Fecha actual
   - **URL Tienda:** `https://mitienda.com` (URL completa con https://)
   - **Clave API:** Consumer Key de WooCommerce
   - **Secret API:** Consumer Secret de WooCommerce

4. **Campos opcionales:**
   - **Almacén por Defecto:** Seleccionar tu almacén principal
   - **Dirección de Entrega por Defecto:** (Si todas las entregas van al mismo lugar)

5. **Hacer clic en "Guardar"**

### 4.3 Verificar Conexión

Una vez guardada la instancia:
1. **El campo "Active"** debe estar marcado automáticamente
2. **Verificar que no hay errores** de conexión
3. **Comprobar estadísticas** de productos en el dashboard

## 5. Gestión de Productos

### 5.1 Preparación de Productos en Odoo

Antes de sincronizar, asegúrate de que tus productos tengan:

**Campos obligatorios:**
- **Nombre del producto**
- **Código de referencia (SKU)** único
- **Precio de venta**
- **Tipo de producto:** "Producto almacenable" o "Consumible"

**Campos recomendados:**
- **Descripción** (aparecerá en WooCommerce)
- **Descripción de venta** (descripción corta en WooCommerce)
- **Imagen principal**
- **Peso**
- **Categoría**

### 5.2 Exportar Productos a WooCommerce

1. **Ir a WooCommerce** → Instancias
2. **Abrir tu instancia configurada**
3. **Hacer clic en el menú desplegable** (tres puntos)
4. **Seleccionar "Exportar Productos"**
5. **Confirmar la exportación** en el wizard

**¿Qué hace esta acción?**
- Crea productos nuevos en WooCommerce
- Actualiza productos existentes
- Sube imágenes automáticamente
- Configura precios y descripciones
- Establece el stock inicial

### 5.3 Importar Productos desde WooCommerce

1. **Ir a WooCommerce** → Instancias
2. **Abrir tu instancia configurada**
3. **Hacer clic en el menú desplegable**
4. **Seleccionar "Importar Productos"**
5. **Confirmar la importación** en el wizard

**¿Qué hace esta acción?**
- Crea productos en Odoo desde WooCommerce
- Descarga imágenes automáticamente
- Importa metadatos específicos (edad, piezas, fabricante, etc.)
- Crea categoría "Catálogo Completo" si no existe

### 5.4 Metadatos Especiales Soportados

El módulo mapea automáticamente estos metadatos de WooCommerce:

| Metadato WooCommerce | Campo Odoo | Descripción |
|---------------------|------------|-------------|
| `edad` | Edad | Edad recomendada |
| `piezas` | Piezas | Número de piezas |
| `fabricante` | Fabricante | Marca del producto |
| `dimensiones` | Dimensiones | Largo x Ancho x Alto |
| `advertencia_de_seguridad` | Responsabilidad | Avisos de seguridad |

## 6. Gestión de Pedidos

### 6.1 Sincronización de Pedidos

1. **Ir a WooCommerce** → Instancias
2. **Abrir tu instancia configurada**
3. **Hacer clic en "Sincronizar Productos y Pedidos"**
4. **Confirmar la sincronización**

### 6.2 ¿Qué hace la sincronización de pedidos?

**Desde WooCommerce a Odoo:**
- Importa pedidos nuevos automáticamente
- Crea clientes si no existen
- Genera direcciones de entrega
- Crea pedidos de venta en Odoo
- Genera órdenes de entrega automáticamente

**Desde Odoo a WooCommerce:**
- Sincroniza cancelaciones de pedidos
- Actualiza estados si se cancelan en Odoo

### 6.3 Estados de Pedidos Soportados

| Estado WooCommerce | Estado Odoo | Acción |
|-------------------|-------------|--------|
| `pending` | Cotización | Se crea como borrador |
| `processing` | Confirmado | Se confirma automáticamente |
| `on-hold` | En espera | Se crea pero no se confirma |
| `completed` | Hecho | Pedido completado |
| `cancelled` | Cancelado | Se cancela en Odoo |
| `refunded` | Cancelado | Se cancela y marca reembolso |

### 6.4 Ver Pedidos Sincronizados

1. **Ir a WooCommerce** → Pedidos de Venta
2. **Filtrar por "Pedidos WooCommerce"**
3. **Ver campos adicionales:**
   - Número de Pedido WooCommerce
   - Estado en WooCommerce
   - Ubicación de Destino

## 7. Gestión de Stock

### 7.1 Sincronización de Stock

La sincronización de stock se hace **desde Odoo hacia WooCommerce**:

1. **El stock en Odoo es la fuente de verdad**
2. **Se sincroniza el "Stock Pronosticado" (cantidad disponible)**
3. **Los productos agotados se marcan como "Sin Stock" en WooCommerce**
4. **Los productos con stock se marcan como "En Stock"**

### 7.2 Cómo Funciona

Durante la sincronización:
- **Se obtienen todos los productos** de WooCommerce
- **Se compara el stock** con Odoo
- **Se actualiza solo si hay diferencias**
- **Se eliminan productos** que ya no existen en Odoo

### 7.3 Discrepancias de Stock

Si hay diferencias entre sistemas:
- **Stock WooCommerce < Odoo:** Posible pedido reciente no sincronizado
- **Stock WooCommerce > Odoo:** Posible cancelación no sincronizada
- **El módulo registra warnings** pero no actualiza hasta que se resuelva

### 8. Gestión de Videos
### 8.1 ¿Qué hace el módulo con videos?
El módulo sincroniza automáticamente videos de productos entre Odoo y WooCommerce mediante:

Campos personalizados de video en productos

Metadatos específicos en WooCommerce (video_, video)

Actualización automática durante exportaciones

### 8.2 Sincronización Automática de Videos
Durante la exportación de productos:

El sistema detecta si el producto tiene métodos de video

Ejecuta actualización de videos desde base de datos

Sincroniza con WooCommerce usando metadatos personali zados

Verifica la sincronización y registra las claves de video encontradas

### 8.3 Metadatos de Video Soportados
El módulo trabaja con metadatos que empiecen por:

video_* - Campos principales de video

_video_* - Campos privados de video

### 8.4 Logs de Video
Para verificar que los videos se sincronizaron correctamente:

Revisar logs durante la exportación

Buscar mensajes como "Sincronizando videos para [SKU]"

Verificar claves de video reportadas en los logs

## 8. Gestión de Entregas

### 8.1 Órdenes de Entrega Automáticas

Cuando llega un pedido de WooCommerce:
1. **Se crea automáticamente una orden de entrega**
2. **Se configuran los movimientos de stock**
3. **Se vincula al pedido de venta**
4. **Se asigna el almacén por defecto**

### 8.2 Ver Órdenes de Entrega

1. **Ir a WooCommerce** → Órdenes de Entrega
2. **Ver campos adicionales:**
   - Número de Pedido WooCommerce
   - Actualizar en WooCommerce (checkbox)

### 8.3 Procesamiento de Entregas

1. **Abrir la orden de entrega** desde la lista
2. **Verificar productos y cantidades**
3. **Hacer clic en "Validar"** cuando esté lista
4. **El stock se actualiza automáticamente** en Odoo
5. **Opcional:** Marcar "Actualizar en WooCommerce" para notificar

## 9. Dashboard y Monitoreo

### 9.1 Vista Dashboard

1. **Ir a WooCommerce** → Dashboard
2. **Ver estadísticas en tiempo real:**
   - Total de Productos con SKU
   - Productos Sincronizados
   - Productos Fallidos
   - Estado de las instancias

### 9.2 Interpretación de Estadísticas

**Total de Productos:**
- Productos activos en Odoo con código SKU

**Productos Sincronizados:**
- Productos actualizados correctamente en la última sincronización

**Productos Fallidos:**
- Productos que tuvieron errores durante la sincronización

### 9.3 Vista Kanban de Instancias

La vista principal muestra:
- **Tarjetas de cada instancia** configurada
- **Estado activo/inactivo**
- **Menú de acciones** por instancia
- **Estadísticas visuales** con barras de progreso

## 10. Tareas Administrativas

### 10.1 Mantenimiento Regular

**Tareas recomendadas:**

1. **Sincronización diaria:**
   - Ejecutar "Sincronizar Productos y Pedidos" una vez al día
   - Mejor momento: Primeras horas de la mañana

2. **Revisión semanal:**
   - Verificar productos fallidos en el dashboard
   - Comprobar que no hay pedidos perdidos
   - Revisar logs de errores

3. **Mantenimiento mensual:**
   - Limpiar productos obsoletos
   - Verificar configuración de almacenes
   - Actualizar claves API si expiran

### 10.2 Solución de Problemas Comunes

**Error de conexión:**
- Verificar URL de la tienda
- Comprobar claves API
- Verificar que WooCommerce está activo

**Productos no se sincronizan:**
- Verificar que tienen SKU único
- Comprobar que están activos en Odoo
- Revisar logs de errores

**Pedidos no aparecen:**
- Verificar que los productos existen en Odoo
- Comprobar configuración de almacén
- Revisar estados de pedidos en WooCommerce

**Stock no se actualiza:**
- Verificar stock pronosticado en Odoo
- Comprobar si hay órdenes de entrega pendientes
- Revisar configuración de ubicaciones

## 11. Configuraciones Avanzadas

### 11.1 Configuración de WordPress (Opcional)

Si necesitas funcionalidades adicionales de WordPress:
1. **Usuario WordPress:** Tu nombre de usuario de WordPress
2. **Contraseña de Aplicación:** Generar en WordPress → Users → Application Passwords

### 11.2 Configuración de Almacenes

Para mejores resultados:
1. **Configurar ubicaciones** específicas en Inventario
2. **Establecer reglas de stock** apropiadas
3. **Configurar ubicación de destino** en las instancias

### 11.3 Automatización con Cron Jobs

El módulo incluye trabajos automáticos (configurables):
- **Recálculo de estadísticas:** Cada hora
- **Exportación automática:** Configurable
- **Sincronización programada:** Configurable

## 12. Mejores Prácticas

### 12.1 Para Productos

- **Usar SKUs únicos** y descriptivos
- **Mantener imágenes optimizadas** (recomendado: menos de 1MB)
- **Completar descripciones** tanto en Odoo como WooCommerce
- **Revisar categorías** antes de exportar

### 12.2 Para Pedidos

- **No modificar manualmente** pedidos sincronizados en WooCommerce
- **Usar Odoo como sistema principal** para gestión de pedidos
- **Cancelar pedidos desde Odoo** para mantener sincronización
- **Procesar entregas rápidamente** para mantener stock actualizado

### 12.3 Para Stock

- **Hacer ajustes de inventario en Odoo** únicamente
- **Sincronizar regularmente** para evitar discrepancias
- **Monitorear alertas** de productos sin stock
- **Configurar reordenamiento automático** en Odoo si es necesario

## 13. Soporte y Resolución de Problemas

### 13.1 Logs del Sistema

Para revisar errores detallados:
1. **Ir a Settings** → Technical → Logging
2. **Buscar "woocommerce_lego"** en los logs
3. **Filtrar por nivel "Error"** para problemas críticos

### 13.2 Información de Contacto

**Desarrolladores:**
- David Carreres
- Juan Marcos Verdeguer

**Versión actual:** 1.06082025  
**Licencia:** LGPL-3

### 13.3 Recursos Adicionales

- **Documentación técnica:** Para desarrolladores y administradores avanzados
- **Logs de cambios:** Historial de versiones y mejoras
- **FAQ:** Preguntas frecuentes y soluciones rápidas

---

**¡Importante!** Este manual corresponde a la versión 1.06082025 del módulo. Para versiones más recientes, consulta la documentación actualizada.