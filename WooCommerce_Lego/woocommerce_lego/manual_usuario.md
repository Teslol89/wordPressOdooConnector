# 🙌 WooCommerce Lego — Manual de Usuario

<div align="center">

[![Odoo](https://img.shields.io/badge/Odoo-16.0-714B67?style=for-the-badge&logo=odoo&logoColor=white)](https://www.odoo.com/)
[![WooCommerce](https://img.shields.io/badge/WooCommerce-REST_API-96588A?style=for-the-badge&logo=woocommerce&logoColor=white)](https://woocommerce.github.io/woocommerce-rest-api-docs/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge&logo=copyright&logoColor=white)](#-copyright-y-licencia)
[![Version](https://img.shields.io/badge/Version-1.06082025-blue?style=for-the-badge&logo=semver&logoColor=white)](#-información-del-módulo)

</div>

---

## 📋 Información del módulo

- Versión del módulo: 1.06082025  
- Autores: David Carreres Gómez y Juan Marcos Cobas Verdeguer  
- Licencia: Propietaria — Todos los derechos reservados  
- Compatibilidad: Odoo 16 Community

---

## 📚 Índice (clickeable)

- [🚀 1. Introducción](#-1-introducción)  
  - [✨ 1.1 ¿Qué hace este módulo?](#-11-qué-hace-este-módulo)  
  - [🏆 1.2 Beneficios](#-12-beneficios)
- [🧩 2. Requisitos Previos](#-2-requisitos-previos)  
  - [🛍️ 2.1 En WooCommerce](#-21-en-woocommerce)  
  - [🟣 2.2 En Odoo](#-22-en-odoo)
- [🛠️ 3. Instalación del Módulo](#️-3-instalación-del-módulo)  
  - [📥 3.1 Pasos de instalación](#-31-pasos-de-instalación)  
  - [✅ 3.2 Verificación de instalación](#-32-verificación-de-instalación)
- [⚙️ 4. Configuración Inicial](#️-4-configuración-inicial)  
  - [🔑 4.1 Obtener claves API de WooCommerce](#-41-obtener-claves-api-de-woocommerce)  
  - [🏗️ 4.2 Crear instancia del conector](#️-42-crear-instancia-del-conector)  
  - [🔁 4.3 Verificar conexión](#-43-verificar-conexión)
- [📦 5. Gestión de Productos](#-5-gestión-de-productos)  
  - [🧱 5.1 Preparación en Odoo](#-51-preparación-de-productos-en-odoo)  
  - [📤 5.2 Exportar productos a WooCommerce](#-52-exportar-productos-a-woocommerce)  
  - [📥 5.3 Importar productos desde WooCommerce](#-53-importar-productos-desde-woocommerce)  
  - [🧾 5.4 Metadatos especiales soportados](#-54-metadatos-especiales-soportados)
- [🧾 6. Gestión de Pedidos](#-6-gestión-de-pedidos)  
  - [🔄 6.1 Sincronización de pedidos](#-61-sincronización-de-pedidos)  
  - [📊 6.2 ¿Qué sincroniza?](#-62-qué-hace-la-sincronización-de-pedidos)  
  - [🗂️ 6.3 Estados soportados](#-63-estados-de-pedidos-soportados)  
  - [🔎 6.4 Ver pedidos sincronizados](#-64-ver-pedidos-sincronizados)
- [📦 7. Gestión de Stock](#-7-gestión-de-stock)  
  - [🔁 7.1 Dirección de sincronización](#-71-sincronización-de-stock)  
  - [⚙️ 7.2 Cómo funciona](#-72-cómo-funciona)  
  - [⚠️ 7.3 Discrepancias de stock](#-73-discrepancias-de-stock)
- [🎥 8. Gestión de Videos](#-8-gestión-de-videos)  
  - [ℹ️ 8.1 ¿Qué hace?](#-81-qué-hace-el-módulo-con-videos)  
  - [🔄 8.2 Sincronización automática](#-82-sincronización-automática-de-videos)  
  - [🗝️ 8.3 Metadatos soportados](#-83-metadatos-de-video-soportados)  
  - [🧭 8.4 Verificación y logs](#-84-logs-de-video)
- [🚚 9. Gestión de Entregas](#-9-gestión-de-entregas)  
  - [⚡ 9.1 Creación automática](#-91-órdenes-de-entrega-automáticas)  
  - [👀 9.2 Dónde verlas](#-92-ver-órdenes-de-entrega)  
  - [✅ 9.3 Procesamiento](#-93-procesamiento-de-entregas)
- [📊 10. Dashboard y Monitoreo](#-10-dashboard-y-monitoreo)
- [🧭 11. Tareas Administrativas](#-11-tareas-administrativas)  
  - [🧰 11.2 Solución de problemas comunes](#-112-solución-de-problemas-comunes)
- [🧠 12. Configuraciones Avanzadas](#-12-configuraciones-avanzadas)
- [🌟 13. Mejores Prácticas](#-13-mejores-prácticas)
- [🆘 14. Soporte y Recursos](#-14-soporte-y-resolución-de-problemas)
- [📄 Copyright y Licencia](#-copyright-y-licencia)

---

## 🚀 1. Introducción
WooCommerce Lego integra tu tienda **WooCommerce (WordPress)** con **Odoo 16 Community**, automatizando la sincronización de productos, pedidos, clientes y stock.

### ✨ 1.1 ¿Qué hace este módulo?
- Sincroniza productos con imágenes, metadatos y videos.  
- Importa pedidos automáticamente a Odoo.  
- Actualiza stock en WooCommerce desde Odoo.  
- Crea clientes y direcciones de entrega.  
- Genera órdenes de entrega.

### 🏆 1.2 Beneficios
- Evita duplicación manual y errores humanos.  
- Mantiene el stock en tiempo real.  
- Centraliza la gestión en Odoo.  
- Ahorra tiempo administrativo.

---

## 🧩 2. Requisitos Previos
### 🛍️ 2.1 En WooCommerce
- Tienda activa y plugin WooCommerce instalado.  
- REST API habilitada.  
- Claves API con permisos Read/Write.

### 🟣 2.2 En Odoo
- Odoo 16 Community instalado.  
- Módulos: Ventas, Inventario, Contabilidad.  
- Almacén con ubicaciones configuradas.  
- Productos con SKU único.

---

## 🛠️ 3. Instalación del Módulo
### 📥 3.1 Pasos de instalación
1) Descargar el módulo.  
2) Copiar carpeta `woocommerce_lego` a `/addons/`.  
3) Actualizar Apps en Odoo.  
4) Buscar “WooCommerce LEGO” y pulsar Instalar.

### ✅ 3.2 Verificación de instalación
- Nuevo menú “WooCommerce”.  
- Submenús: Dashboard, Instancias, Pedidos, Entregas.

---

## ⚙️ 4. Configuración Inicial
### 🔑 4.1 Obtener claves API de WooCommerce
WooCommerce → Settings → Advanced → REST API → Add key  
- Descripción: “Odoo Integration”  
- Usuario: admin  
- Permisos: Read/Write  
- Guardar y copiar Consumer Key y Consumer Secret.

### 🏗️ 4.2 Crear instancia del conector
WooCommerce → Instancias → Crear:
- Nombre, Descripción, Fecha  
- URL Tienda: `https://mitienda.com`  
- Clave API / Secret API  
- Opcionales: Almacén por defecto, Dirección de entrega por defecto  
- Guardar.

### 🔁 4.3 Verificar conexión
- Campo “Active” marcado.  
- Sin errores de conexión.  
- Estadísticas visibles en Dashboard.

---

## 📦 5. Gestión de Productos
### 🧱 5.1 Preparación de productos en Odoo
Obligatorios: Nombre, SKU único, Precio, Tipo (almacenable/consumible).  
Recomendados: Descripción, Descripción de venta, Imagen, Peso, Categoría.

### 📤 5.2 Exportar productos a WooCommerce
Instancias → Menú de la instancia → “Exportar Productos” → Confirmar.  
Acciones: crea/actualiza productos, imágenes, precios, descripciones y stock inicial.

### 📥 5.3 Importar productos desde WooCommerce
Instancias → “Importar Productos” → Confirmar.  
Acciones: crea/actualiza en Odoo, descarga imágenes, importa metadatos (edad, piezas, fabricante, dimensiones), crea categoría “Catálogo Completo” si no existe.

### 🧾 5.4 Metadatos especiales soportados
| Metadato WooCommerce | Campo Odoo | Descripción |
|---|---|---|
| `edad` | Edad | Edad recomendada |
| `piezas` | Piezas | Número de piezas |
| `fabricante` | Fabricante | Marca |
| `dimensiones` | Dimensiones | Largo x Ancho x Alto |
| `advertencia_de_seguridad` | Responsabilidad | Avisos |

---

## 🧾 6. Gestión de Pedidos
### 🔄 6.1 Sincronización de pedidos
Instancias → “Sincronizar Productos y Pedidos” → Confirmar.

### 📊 6.2 ¿Qué hace la sincronización de pedidos?
Desde WooCommerce a Odoo:  
1) Importa pedidos nuevos. 2) Crea clientes y direcciones. 3) Crea pedido de venta. 4) Genera orden de entrega.  
Desde Odoo a WooCommerce:  
1) Envía cancelaciones. 2) Actualiza estado.

### 🗂️ 6.3 Estados de pedidos soportados
| Estado WooCommerce | Estado Odoo | Acción |
|---|---|---|
| `pending` | Cotización | Borrador |
| `processing` | Confirmado | Confirma |
| `on-hold` | En espera | Borrador sin confirmar |
| `completed` | Hecho | Completado |
| `cancelled` | Cancelado | Se cancela |
| `refunded` | Cancelado | Se cancela y marca reembolso |

### 🔎 6.4 Ver pedidos sincronizados
WooCommerce → Pedidos de Venta → Filtro “Pedidos WooCommerce”.  
Campos: Nº WooCommerce, Estado Woo, Ubicación de destino.

---

## 📦 7. Gestión de Stock
### 🔁 7.1 Sincronización de stock
- Dirección: Odoo ➜ WooCommerce.  
- Fuente de verdad: Odoo (stock pronosticado).  
- Marca productos como “En stock” o “Sin stock”.

### ⚙️ 7.2 Cómo funciona
- Obtiene todos los productos Woo.  
- Compara con Odoo.  
- Actualiza solo si hay diferencias.  
- Elimina en Woo los que no existen en Odoo (según reglas).

### ⚠️ 7.3 Discrepancias de stock
- Woo < Odoo: posible pedido reciente no sincronizado.  
- Woo > Odoo: posible cancelación no sincronizada.  
- Se registran avisos y se pospone actualización hasta resolver.

---

## 🎥 8. Gestión de Videos
### ℹ️ 8.1 ¿Qué hace el módulo con videos?
- Sincroniza videos de productos vía metadatos personalizados.  
- Compatible con claves tipo `video_*` y `_video_*` usadas por plugins de Woo.

### 🔄 8.2 Sincronización automática de videos
Durante exportación de productos:
- Detecta si el producto implementa métodos de video.  
- Actualiza desde base de datos y sincroniza a Woo por metadatos.  
- Verifica y registra claves aplicadas.

### 🗝️ 8.3 Metadatos de video soportados
- `video_*`: campos principales.  
- `_video_*`: campos privados o del plugin.

### 🧭 8.4 Logs de video
- Buscar en logs: “Sincronizando videos para [SKU]”.  
- Ver claves reportadas tras exportación.

---

## 🚚 9. Gestión de Entregas
### ⚡ 9.1 Órdenes de entrega automáticas
- Se crean al importar pedidos desde Woo.  
- Movimientos de stock configurados.  
- Vinculadas al pedido de venta.  
- Usa el almacén por defecto.

### 👀 9.2 Ver órdenes de entrega
WooCommerce → Órdenes de Entrega.  
Campos: Nº de pedido Woo, “Actualizar en WooCommerce”.

### ✅ 9.3 Procesamiento de entregas
- Abrir la orden → Verificar líneas → “Validar”.  
- Stock actualizado en Odoo.  
- Opcional: marcar “Actualizar en WooCommerce”.

---

## 📊 10. Dashboard y Monitoreo
- Total de productos con SKU, sincronizados y fallidos.  
- Estado de instancias y barras de progreso.  
- Ideal para control diario.

---

## 🧭 11. Tareas Administrativas
- Sincronización diaria (mañanas).  
- Revisión semanal de fallidos y logs.  
- Mantenimiento mensual: limpieza, almacenes, credenciales.

### 🧰 11.2 Solución de problemas comunes
- Conexión: revisar URL, claves, plugin Woo activo.  
- Productos no sincronizan: SKU único, activos, revisar logs.  
- Pedidos no aparecen: productos existan en Odoo, almacén correcto, estados.  
- Stock no se actualiza: stock pronosticado, entregas pendientes, ubicaciones.

---

## 🧠 12. Configuraciones Avanzadas
- WordPress: usuario y Application Password (opcional).  
- Almacenes: ubicar reglas y destino por instancia.  
- Cron jobs: recálculo, exportación y sincronización programada.

---

## 🌟 13. Mejores Prácticas
- SKUs únicos, imágenes <1MB, descripciones completas, categorías claras.  
- Gestionar pedidos desde Odoo; cancelar desde Odoo.  
- Ajustes de inventario solo en Odoo; sincronizar con regularidad.

---

## 🆘 14. Soporte y Resolución de Problemas
- Settings → Technical → Logging → filtrar “woocommerce_lego” y nivel Error.  
- Contacto:  
  - David Carreres Gómez “Byborax”  
  - Juan Marcos Verdeguer “Teslol”  
- Versión: 1.06082025 — Licencia: Propietaria.

---

## 📄 Copyright y Licencia

<div align="center">

### 🔒 Software Propietario

© 2025 David Carreres Gómez y Juan Marcos Cobas Verdeguer.  
Todos los derechos reservados.

Este manual y el módulo **WooCommerce Lego** son propiedad exclusiva de sus autores.  
Se prohíbe cualquier uso, copia, distribución o modificación no autorizada.  
Uso restringido a entidades con autorización expresa y por escrito.

</div>
