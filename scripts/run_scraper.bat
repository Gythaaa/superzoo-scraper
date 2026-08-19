@echo off
setlocal

echo ========================================
echo 🐾 SUPERZOO SCRAPER
echo ========================================
echo.
echo 📅 Fecha: %date%
echo ⏰ Hora: %time%
echo 📂 Directorio: %cd%
echo.
echo ========================================
echo.

:: Verificar que estamos en la raiz del proyecto
if not exist "src\scraper_superzoo.py" (
    echo ❌ No se encuentra src\scraper_superzoo.py
    echo.
    echo 📋 Asegurate de estar en la carpeta raiz del proyecto
    echo 📋 Estructura esperada:
    echo    📁 proyecto/
    echo    ├── 📁 src/
    echo    │   └── scraper_superzoo.py
    echo    ├── 📁 config/
    echo    │   ├── config_superzoo.json
    echo    │   └── service_account.json
    echo    └── 📁 scripts/
    echo        └── run_scraper.bat
    echo.
    pause
    exit /b 1
)

:: Verificar archivo de configuracion
if not exist "config\config_superzoo.json" (
    echo ❌ Archivo config/config_superzoo.json no encontrado
    echo.
    echo 📋 Ejecuta scripts/install.bat para configurar
    echo 📋 O copia config/example_config.json a config/config_superzoo.json
    pause
    exit /b 1
)

:: Verificar archivo de credenciales
if not exist "config\service_account.json" (
    echo ⚠️ Archivo config/service_account.json no encontrado
    echo.
    echo 📋 El scraper intentara usar credenciales por defecto
    echo 📋 Para configurar correctamente:
    echo    1. Ve a https://console.cloud.google.com/
    echo    2. Crea una Service Account
    echo    3. Descarga el JSON a config/service_account.json
    echo.
)

:: Ejecutar el scraper
echo 🚀 Iniciando scraper...
echo.
echo ========================================
echo.

python src/scraper_superzoo.py

:: Verificar resultado
if errorlevel 1 (
    echo.
    echo ========================================
    echo ❌ ERROR en la ejecucion
    echo ========================================
    echo.
    echo 📋 Revisa los logs en la carpeta logs/
    echo 📋 Problemas comunes:
    echo    1. Configurar config/service_account.json
    echo    2. Verificar config/config_superzoo.json
    echo    3. Asegurar conexion a internet
    echo    4. Chrome instalado
    echo.
    echo 📋 Para diagnosticar: scripts/test_scraper.bat
    pause
    exit /b 1
) else (
    echo.
    echo ========================================
    echo ✅ PROCESO COMPLETADO EXITOSAMENTE
    echo ========================================
    echo.
    echo 📊 Resultados guardados en Google Sheets
    echo 📋 Revisa los logs en logs/ para detalles
    echo.
    pause
)