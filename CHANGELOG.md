# Changelog

Todas las versiones notables de este proyecto serán documentadas en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

## [1.0.0] - 2024-08-19

### 🚀 Características Principales

#### Extracción de Productos
- Extracción completa de productos de SuperZoo.cl
- **16 categorías** configuradas:
  - Perro: Alimentos, Accesorios, Juguetes, Farmacia
  - Gato: Alimentos, Arena, Accesorios, Farmacia
  - Promociones: Liquidación, Super Ofertas, Más x Menos, Precios Bomba
  - Especiales: Super Solidarios, Peluquería, Temporada Invierno
- **Paginación automática** con detección de fin de categoría
- Manejo de carga dinámica con **scroll infinito**
- Soporte para URLs con y sin parámetros de paginación

#### Google Sheets Integration
- Conexión automática vía **Service Account**
- Guardado en **Google Sheets** con estructura optimizada
- Hoja de **resumen por categoría** automática
- **Deduplicación** de productos para evitar duplicados
- **Batch processing** (50 productos por lote)

#### Automatización
- **Programación diaria** configurable
- **Logs detallados** en carpeta logs/
- Sistema de **logging con rotación** diaria
- **Scripts batch** para Windows (install, run, test)

#### Tecnologías Utilizadas
- **Python 3.8+**
- **Selenium** + ChromeDriver para extracción
- **Google Sheets API** para almacenamiento
- **webdriver-manager** para gestión de drivers
- **schedule** para programación de tareas

### 📊 Datos Técnicos

- **Total productos esperados**: ~2,800+
- **Productos por página**: 12
- **Máximo páginas por categoría**: 50
- **Formato de datos**:
  - Fecha y hora de extracción
  - Categoría del producto
  - Nombre del producto
  - Precio original
  - Precio numérico (para cálculos)
  - URL del producto

### 🐛 Correcciones

- Corrección de extracción de precios con formato chileno (puntos como separadores de miles)
- Manejo de múltiples precios por producto (oferta/normal)
- Detección automática de fin de paginación
- Mejora en la extracción de nombres de productos
- Limpieza de caracteres especiales en nombres

### 📦 Dependencias

```txt
requests>=2.28.0
beautifulsoup4>=4.11.0
gspread>=5.5.0
oauth2client>=4.1.3
selenium>=4.8.0
webdriver-manager>=3.8.0
schedule>=1.1.0
lxml>=4.9.0