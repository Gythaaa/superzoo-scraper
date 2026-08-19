# 🐾 SuperZoo Scraper

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Selenium](https://img.shields.io/badge/Selenium-4.8+-green.svg)
![Google Sheets](https://img.shields.io/badge/Google%20Sheets-API-brightgreen.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Windows](https://img.shields.io/badge/Windows-10%2B-blue.svg)

**Scraper automático para extraer productos y precios de SuperZoo.cl y guardarlos en Google Sheets**

[Instalación](#-instalación) • [Configuración](#-configuración) • [Uso](#-uso) • [Solución de problemas](#-solución-de-problemas)

</div>

---

## 📋 Descripción

Este script extrae automáticamente **todos los productos y precios** de [SuperZoo.cl](https://www.superzoo.cl), la tienda de mascotas más grande de Chile, y los guarda en una hoja de Google Sheets para su análisis y seguimiento.

### Características Principales

- ✅ **Extracción completa** - Obtiene todos los productos con sus precios
- ✅ **Paginación automática** - Maneja la carga infinita y paginación del sitio
- ✅ **Google Sheets** - Guarda los datos directamente en la nube
- ✅ **Programación diaria** - Se ejecuta automáticamente a la hora configurada
- ✅ **Deduplicación** - Evita productos duplicados
- ✅ **Resumen por categoría** - Estadísticas automáticas
- ✅ **Logs detallados** - Registro de todas las ejecuciones

### Categorías Extraídas

| Perro | Gato | Promociones | Especiales |
|-------|------|-------------|------------|
| Alimentos | Alimentos | Liquidación | Super Solidarios |
| Accesorios | Arena y Accesorios | Super Ofertas | Peluquería |
| Juguetes | Accesorios | Más x Menos | Temporada Invierno |
| Farmacia | Farmacia | Precios Bomba | |

---

## 📊 Estructura de Datos en Google Sheets

### Hoja Principal: `Productos_Superzoo`

| Columna | Tipo | Descripción | Ejemplo |
|---------|------|-------------|---------|
| Fecha | Date | Fecha de extracción | 2024-08-19 |
| Hora | Time | Hora de extracción | 10:30:15 |
| Categoría | String | Categoría del producto | Perro - Alimentos |
| Producto | String | Nombre del producto | Royal Canin Adulto 15kg |
| Precio Original | String | Precio mostrado en web | $39.990 |
| Precio Numérico | Number | Precio para cálculos | 39990 |
| URL | String | Enlace al producto | https://superzoo.cl/producto/... |

### Hoja de Resumen: `Resumen_Categorias`

| Categoría | Cantidad |
|-----------|----------|
| Perro - Alimentos | 601 |
| Gato - Alimentos | 498 |
| ... | ... |

---

## 🚀 Instalación

### Requisitos Previos

- **Windows 10/11** (o Linux con adaptaciones)
- **Python 3.8 o superior**
- **Google Account** (para Google Sheets)
- **Chrome Browser** (para Selenium)

### Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/superzoo-scraper.git
cd superzoo-scraper
