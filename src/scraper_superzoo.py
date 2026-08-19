# scraper_superzoo.py
import requests
from bs4 import BeautifulSoup
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json
import time
import logging
from datetime import datetime
import re
import traceback
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

class SuperzooScraper:
    def __init__(self, config_file='config/config_superzoo.json'):
        """Inicializa el scraper con paginación automática"""
        self.config_file = config_file
        self.config = None
        self.logger = None
        self.client = None
        self.sheet = None
        self.worksheet = None
        
        # URLs base (sin paginación)
        self.urls_base = [
            "https://www.superzoo.cl/",
            "https://www.superzoo.cl/perro/alimentos",
            "https://www.superzoo.cl/perro/accesorios",
            "https://www.superzoo.cl/perro/juguetes",
            "https://www.superzoo.cl/perro/farmacia-e-higiene",
            "https://www.superzoo.cl/gato/alimentos",
            "https://www.superzoo.cl/gato/arena-y-accesorios",
            "https://www.superzoo.cl/gato/accesorios",
            "https://www.superzoo.cl/gato/farmacia-e-higiene",
            "https://www.superzoo.cl/super-solidarios.html",
            "https://www.superzoo.cl/peluqueria.html",
            "https://www.superzoo.cl/temporada-invierno",
            "https://www.superzoo.cl/promociones/liquidacion",
            "https://www.superzoo.cl/promociones/super-ofertas",
            "https://www.superzoo.cl/promociones/mas-x-menos",
            "https://www.superzoo.cl/promociones/precios-bomba"
        ]
        
        self.configurar_logger()
        self.config = self.cargar_configuracion()
        
    def configurar_logger(self):
        """Configura el sistema de logging"""
        os.makedirs('logs', exist_ok=True)
        self.logger = logging.getLogger('SuperzooScraper')
        self.logger.setLevel(logging.INFO)
        self.logger.handlers.clear()
        
        fh = logging.FileHandler(f'logs/superzoo_{datetime.now().strftime("%Y%m%d")}.log', encoding='utf-8')
        fh.setLevel(logging.INFO)
        
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        self.logger.addHandler(fh)
        self.logger.addHandler(ch)
        
    def cargar_configuracion(self):
        """Carga la configuración desde archivo JSON"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.logger.info("✅ Configuración cargada exitosamente")
                return config
        except FileNotFoundError:
            self.logger.warning(f"⚠️ Archivo {self.config_file} no encontrado, usando configuración por defecto")
            return self.crear_configuracion_defecto()
        except json.JSONDecodeError:
            self.logger.error("❌ Error en el formato del JSON")
            return self.crear_configuracion_defecto()
    
    def crear_configuracion_defecto(self):
        """Crea configuración por defecto"""
        config = {
            "google_sheets": {
                "service_account_file": "config/service_account.json",
                "spreadsheet_id": "1b4VB72CLcpubcmRApj0MOZNzLjqXW5Bj5y-rMShUp2U",
                "sheet_name": "Productos_Superzoo"
            },
            "schedule": {
                "time": "09:00",
                "run_now": True
            },
            "paginacion": {
                "productos_por_pagina": 12,
                "max_paginas": 50,
                "parametro_start": "start",
                "parametro_size": "sz"
            }
        }
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.logger.info(f"✅ Configuración guardada en {self.config_file}")
        except Exception as e:
            self.logger.warning(f"⚠️ No se pudo guardar la configuración: {e}")
        
        return config

    def verificar_credenciales(self):
        """Verifica que el archivo de credenciales existe"""
        cred_file = self.config['google_sheets']['service_account_file']
        
        if not os.path.exists(cred_file):
            self.logger.error(f"❌ Archivo de credenciales no encontrado: {cred_file}")
            return False
        
        try:
            with open(cred_file, 'r') as f:
                cred_data = json.load(f)
                if 'client_email' in cred_data:
                    self.logger.info(f"✅ Credenciales encontradas: {cred_data['client_email']}")
                    return True
        except Exception as e:
            self.logger.error(f"❌ Error leyendo credenciales: {e}")
        
        return False

    def conectar_google_sheets(self):
        """Conecta con Google Sheets"""
        try:
            self.logger.info("🔄 Conectando con Google Sheets...")
            
            if not self.verificar_credenciales():
                return False
            
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            cred_file = self.config['google_sheets']['service_account_file']
            creds = ServiceAccountCredentials.from_json_keyfile_name(cred_file, scope)
            self.client = gspread.authorize(creds)
            
            spreadsheet_id = self.config['google_sheets']['spreadsheet_id']
            self.sheet = self.client.open_by_key(spreadsheet_id)
            self.logger.info(f"✅ Conectado a la hoja: {self.sheet.title}")
            
            sheet_name = self.config['google_sheets']['sheet_name']
            try:
                self.worksheet = self.sheet.worksheet(sheet_name)
                self.logger.info(f"✅ Usando hoja existente: {sheet_name}")
            except gspread.exceptions.WorksheetNotFound:
                self.worksheet = self.sheet.add_worksheet(title=sheet_name, rows=1000, cols=20)
                headers = ['Fecha', 'Hora', 'Categoría', 'Producto', 'Precio Original', 'Precio Numérico', 'URL']
                self.worksheet.append_row(headers)
                self.logger.info(f"📝 Hoja '{sheet_name}' creada")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error conectando a Google Sheets: {e}")
            self.logger.error(traceback.format_exc())
            return False

    def generar_urls_paginadas(self, url_base):
        """
        Genera todas las URLs paginadas para una URL base
        Detecta automáticamente el parámetro de categoría
        """
        urls_paginadas = []
        
        parsed = urlparse(url_base)
        base_path = parsed.path
        
        # Extraer parámetros existentes
        params = {}
        if parsed.query:
            params = parse_qs(parsed.query)
            params = {k: v[0] if isinstance(v, list) and len(v) == 1 else v for k, v in params.items()}
        
        # Determinar el parámetro de categoría (cgid)
        cgid = None
        if 'cgid' in params:
            cgid = params['cgid']
        else:
            path_parts = base_path.split('/')
            if len(path_parts) >= 3:
                # Ej: /gato/alimentos -> gato-alimentos
                category = '-'.join(path_parts[-2:])
                cgid = category
        
        if not cgid:
            return [url_base]
        
        # Configuración de paginación
        productos_por_pagina = self.config.get('paginacion', {}).get('productos_por_pagina', 12)
        max_paginas = self.config.get('paginacion', {}).get('max_paginas', 50)
        
        # Generar URLs paginadas
        for pagina in range(max_paginas):
            start = pagina * productos_por_pagina
            
            params_paginacion = {
                'cgid': cgid,
                'start': start,
                'sz': productos_por_pagina
            }
            
            for key, value in params.items():
                if key not in ['cgid', 'start', 'sz']:
                    params_paginacion[key] = value
            
            query_string = urlencode(params_paginacion, doseq=True)
            url_paginada = urlunparse((
                parsed.scheme,
                parsed.netloc,
                base_path,
                parsed.params,
                query_string,
                parsed.fragment
            ))
            
            urls_paginadas.append(url_paginada)
        
        return urls_paginadas

    def extraer_precio_corregido(self, texto):
        """Extrae el precio correctamente"""
        try:
            precios = re.findall(r'\$[\s]*[\d.,]+', texto)
            
            if not precios:
                precios = re.findall(r'[\d.,]+\s*CLP', texto)
                if precios:
                    precios = [p.replace('CLP', '').strip() for p in precios]
                    precios = [f"${p}" for p in precios]
            
            if not precios:
                return None, 0
            
            precios_limpios = []
            for p in precios:
                p_limpio = re.sub(r'[^\d.,]', '', p)
                if p_limpio:
                    if '.' in p_limpio and ',' not in p_limpio:
                        p_limpio = p_limpio.replace('.', '')
                        try:
                            precios_limpios.append(float(p_limpio))
                        except:
                            pass
                    else:
                        p_limpio = p_limpio.replace(',', '.')
                        try:
                            precios_limpios.append(float(p_limpio))
                        except:
                            pass
            
            if not precios_limpios:
                return None, 0
            
            precio_min = min(precios_limpios)
            
            precio_original = None
            for p in precios:
                p_limpio = re.sub(r'[^\d.,]', '', p)
                if p_limpio:
                    if '.' in p_limpio and ',' not in p_limpio:
                        p_limpio = p_limpio.replace('.', '')
                        try:
                            if float(p_limpio) == precio_min:
                                precio_original = p
                                break
                        except:
                            pass
                    else:
                        p_limpio = p_limpio.replace(',', '.')
                        try:
                            if float(p_limpio) == precio_min:
                                precio_original = p
                                break
                        except:
                            pass
            
            if not precio_original:
                precio_original = f"${precio_min:,.0f}".replace(',', '.')
            
            return precio_original, precio_min
            
        except Exception as e:
            return None, 0

    def obtener_categoria(self, url):
        """Determina la categoría según la URL"""
        url_lower = url.lower()
        
        if 'perro' in url_lower:
            if 'alimentos' in url_lower:
                return 'Perro - Alimentos'
            elif 'accesorios' in url_lower:
                return 'Perro - Accesorios'
            elif 'juguetes' in url_lower:
                return 'Perro - Juguetes'
            elif 'farmacia' in url_lower:
                return 'Perro - Farmacia'
            else:
                return 'Perro - General'
        elif 'gato' in url_lower:
            if 'alimentos' in url_lower:
                return 'Gato - Alimentos'
            elif 'arena' in url_lower:
                return 'Gato - Arena y Accesorios'
            elif 'accesorios' in url_lower:
                return 'Gato - Accesorios'
            elif 'farmacia' in url_lower:
                return 'Gato - Farmacia'
            else:
                return 'Gato - General'
        elif 'promociones' in url_lower:
            if 'liquidacion' in url_lower:
                return 'Promociones - Liquidación'
            elif 'super-ofertas' in url_lower:
                return 'Promociones - Super Ofertas'
            elif 'mas-x-menos' in url_lower:
                return 'Promociones - Más x Menos'
            elif 'precios-bomba' in url_lower:
                return 'Promociones - Precios Bomba'
            else:
                return 'Promociones - General'
        elif 'solidarios' in url_lower:
            return 'Super Solidarios'
        elif 'peluqueria' in url_lower:
            return 'Peluquería'
        elif 'temporada-invierno' in url_lower:
            return 'Temporada Invierno'
        else:
            return 'General'

    def extraer_productos_de_url(self, driver, url, categoria):
        """Extrae productos de una URL específica"""
        productos = []
        
        try:
            self.logger.info(f"      🌐 Extrayendo: {url}")
            driver.get(url)
            time.sleep(3)
            
            html = driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            
            productos_encontrados = []
            selectores = [
                'div.product-tile',
                'div.product',
                'div.er-item',
                'div[class*="product"]',
                'div[class*="item"]',
                'div.product-card',
                'div.product-item'
            ]
            
            for selector in selectores:
                encontrados = soup.select(selector)
                if encontrados and len(encontrados) > 0:
                    productos_encontrados = encontrados
                    break
            
            if not productos_encontrados:
                return productos
            
            for item in productos_encontrados:
                try:
                    texto_completo = item.text.strip()
                    
                    nombre = None
                    nombre_elem = item.find(['h2', 'h3', 'h4', 'span', 'div'], 
                                           class_=lambda x: x and ('name' in x.lower() or 'title' in x.lower()) if x else False)
                    if nombre_elem:
                        nombre = nombre_elem.text.strip()
                    
                    if not nombre:
                        lineas = [l.strip() for l in texto_completo.split('\n') if l.strip()]
                        for linea in lineas:
                            if len(linea) > 5 and not re.match(r'^[\$CLP\d.,\s-]+$', linea):
                                nombre = linea
                                break
                    
                    if not nombre or len(nombre) < 3:
                        continue
                    
                    precio_original, precio_numerico = self.extraer_precio_corregido(texto_completo)
                    if not precio_original or precio_numerico == 0:
                        continue
                    
                    url_producto = ''
                    url_elem = item.find('a', href=True)
                    if url_elem:
                        url_producto = url_elem.get('href')
                        if url_producto and not url_producto.startswith('http'):
                            if url_producto.startswith('/'):
                                url_producto = f"https://www.superzoo.cl{url_producto}"
                            else:
                                url_producto = f"https://www.superzoo.cl/{url_producto}"
                    
                    nombre_limpio = ' '.join(nombre.split())
                    if len(nombre_limpio) > 150:
                        nombre_limpio = nombre_limpio[:147] + '...'
                    
                    productos.append({
                        'nombre': nombre_limpio,
                        'categoria': categoria,
                        'precio_original': precio_original,
                        'precio_numerico': precio_numerico,
                        'url': url_producto,
                        'fecha': datetime.now().strftime('%Y-%m-%d'),
                        'hora': datetime.now().strftime('%H:%M:%S')
                    })
                    
                except Exception as e:
                    continue
            
            return productos
            
        except Exception as e:
            self.logger.warning(f"      ⚠️ Error en URL: {e}")
            return productos

    def extraer_todos_los_productos(self):
        """Extrae productos de todas las URLs con paginación"""
        todos_los_productos = []
        productos_vistos = set()
        
        driver = None
        
        try:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            
            self.logger.info("=" * 60)
            self.logger.info(f"📋 Procesando {len(self.urls_base)} URLs con paginación...")
            self.logger.info("=" * 60)
            
            for i, url_base in enumerate(self.urls_base, 1):
                categoria = self.obtener_categoria(url_base)
                self.logger.info(f"📍 [{i}/{len(self.urls_base)}] {categoria}")
                
                urls_paginadas = self.generar_urls_paginadas(url_base)
                self.logger.info(f"   📄 Generadas {len(urls_paginadas)} páginas")
                
                productos_categoria = 0
                
                for j, url_pagina in enumerate(urls_paginadas):
                    productos_pagina = self.extraer_productos_de_url(driver, url_pagina, categoria)
                    
                    if productos_pagina:
                        productos_categoria += len(productos_pagina)
                        
                        productos_nuevos = 0
                        for p in productos_pagina:
                            clave = f"{p['nombre']}_{p['precio_numerico']}"
                            if clave not in productos_vistos:
                                productos_vistos.add(clave)
                                todos_los_productos.append(p)
                                productos_nuevos += 1
                        
                        if productos_nuevos > 0:
                            self.logger.info(f"      📄 Página {j+1}: {productos_nuevos} nuevos productos")
                    else:
                        if j > 0:
                            self.logger.info(f"      📄 Página {j+1}: sin productos - fin de categoría")
                            break
                    
                    time.sleep(1)
                
                self.logger.info(f"   ✅ {categoria}: {productos_categoria} productos")
                time.sleep(2)
            
            self.logger.info("=" * 60)
            self.logger.info(f"✅ EXTRACCIÓN COMPLETADA:")
            self.logger.info(f"   - Categorías procesadas: {len(self.urls_base)}")
            self.logger.info(f"   - Productos únicos: {len(todos_los_productos)}")
            self.logger.info("=" * 60)
            
            return todos_los_productos
            
        except Exception as e:
            self.logger.error(f"❌ Error en extracción: {e}")
            self.logger.error(traceback.format_exc())
            return todos_los_productos
        finally:
            if driver:
                driver.quit()

    def actualizar_google_sheets(self, productos):
        """Actualiza los datos en Google Sheets"""
        try:
            if not productos:
                self.logger.warning("⚠️ No hay productos para actualizar")
                return False
            
            self.logger.info(f"📤 Actualizando Google Sheets con {len(productos)} productos...")
            
            fecha_actual = datetime.now().strftime('%Y-%m-%d')
            hora_actual = datetime.now().strftime('%H:%M:%S')
            
            datos_a_agregar = []
            for p in productos:
                row = [
                    p.get('fecha', fecha_actual),
                    p.get('hora', hora_actual),
                    p.get('categoria', 'General'),
                    p['nombre'],
                    p['precio_original'],
                    p['precio_numerico'],
                    p.get('url', '')
                ]
                datos_a_agregar.append(row)
            
            batch_size = 50
            for i in range(0, len(datos_a_agregar), batch_size):
                batch = datos_a_agregar[i:i+batch_size]
                self.worksheet.append_rows(batch)
                progreso = min(i+batch_size, len(datos_a_agregar))
                self.logger.info(f"   ✅ Progreso: {progreso}/{len(datos_a_agregar)} productos")
            
            self.logger.info(f"✅ {len(productos)} productos guardados en Google Sheets")
            
            self.crear_resumen_categorias(productos)
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error actualizando: {e}")
            self.logger.error(traceback.format_exc())
            return False

    def crear_resumen_categorias(self, productos):
        """Crea un resumen por categoría"""
        try:
            from collections import Counter
            
            categorias = Counter([p.get('categoria', 'General') for p in productos])
            
            try:
                resumen_sheet = self.sheet.worksheet('Resumen_Categorias')
            except gspread.exceptions.WorksheetNotFound:
                resumen_sheet = self.sheet.add_worksheet(title='Resumen_Categorias', rows=100, cols=10)
            
            resumen = [
                ['📊 RESUMEN POR CATEGORÍA', ''],
                ['Fecha', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                ['Total Productos', len(productos)],
                ['Categorías', len(categorias)],
                ['', ''],
                ['Categoría', 'Cantidad']
            ]
            
            for categoria, count in categorias.most_common():
                resumen.append([categoria, count])
            
            resumen_sheet.clear()
            for row in resumen:
                resumen_sheet.append_row(row)
            
            self.logger.info("📊 Resumen por categoría actualizado")
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error creando resumen: {e}")

    def ejecutar_scrapeo(self):
        """Ejecuta el proceso completo"""
        self.logger.info("=" * 60)
        self.logger.info("🐾 SCRAPER SUPERZOO - PAGINACIÓN AUTOMÁTICA")
        self.logger.info(f"📋 {len(self.urls_base)} categorías configuradas")
        self.logger.info("📄 Modo: Paginación automática (12 productos/página)")
        self.logger.info("=" * 60)
        
        try:
            if not self.conectar_google_sheets():
                self.logger.error("❌ No se pudo conectar a Google Sheets")
                return
            
            productos = self.extraer_todos_los_productos()
            
            if not productos:
                self.logger.warning("⚠️ No se extrajeron productos")
                return
            
            self.logger.info("=" * 60)
            self.logger.info("📊 RESUMEN FINAL")
            self.logger.info("=" * 60)
            self.logger.info(f"✅ Total productos extraídos: {len(productos)}")
            
            self.logger.info("📊 Primeros 10 productos:")
            for i, p in enumerate(productos[:10], 1):
                self.logger.info(f"   {i}. [{p.get('categoria', 'General')}] {p['nombre'][:40]} - {p['precio_original']}")
            
            precios = [p['precio_numerico'] for p in productos if p['precio_numerico'] > 0]
            if precios:
                self.logger.info(f"📊 Estadísticas de precios:")
                self.logger.info(f"   Precio promedio: ${sum(precios)/len(precios):.0f}")
                self.logger.info(f"   Precio mínimo: ${min(precios)}")
                self.logger.info(f"   Precio máximo: ${max(precios)}")
            
            self.actualizar_google_sheets(productos)
            
            self.logger.info("=" * 60)
            self.logger.info("✅ PROCESO COMPLETADO EXITOSAMENTE")
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"❌ Error: {e}")
            self.logger.error(traceback.format_exc())
    
    def programar_ejecucion(self):
        """Programa la ejecución automática"""
        try:
            horario = self.config['schedule'].get('time', '09:00')
            self.logger.info(f"⏰ Programando ejecución diaria a las {horario}")
            
            import schedule
            schedule.every().day.at(horario).do(self.ejecutar_scrapeo)
            
            if self.config['schedule'].get('run_now', True):
                self.logger.info("🔄 Ejecutando primera corrida ahora...")
                self.ejecutar_scrapeo()
            
            self.logger.info("🔄 Esperando siguiente ejecución programada...")
            self.logger.info("Presiona Ctrl+C para detener")
            
            while True:
                schedule.run_pending()
                time.sleep(60)
                
        except KeyboardInterrupt:
            self.logger.info("👋 Scraper detenido")
        except Exception as e:
            self.logger.error(f"❌ Error: {e}")
            self.logger.error(traceback.format_exc())

if __name__ == "__main__":
    print("🐾 Scraper Superzoo v10.0 - Paginación Automática")
    print("=" * 40)
    print("📄 Modo: Paginación automática")
    print("📋 Categorías configuradas:")
    print("   - Perro: Alimentos, Accesorios, Juguetes, Farmacia")
    print("   - Gato: Alimentos, Arena, Accesorios, Farmacia")
    print("   - Promociones: Liquidación, Super Ofertas, Más x Menos, Precios Bomba")
    print("   - Especiales: Super Solidarios, Peluquería, Temporada Invierno")
    print("=" * 40)
    
    scraper = SuperzooScraper('config/config_superzoo.json')
    scraper.programar_ejecucion()