@echo off
echo ========================================
echo 🧪 TEST SCRAPER SUPERZOO
echo ========================================
echo.
echo Verificando configuracion del scraper...
echo.

:: Test 1: Python
echo [Test 1/6] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no encontrado
    echo 📋 Descargar de: https://python.org/
    set /a errores+=1
) else (
    for /f "delims=" %%i in ('python --version 2^>^&1') do echo    ✅ %%i
)

:: Test 2: Dependencias
echo.
echo [Test 2/6] Verificando dependencias...
python -c "import requests, bs4, lxml, gspread, oauth2client, selenium, schedule" >nul 2>&1
if errorlevel 1 (
    echo ❌ Faltan dependencias
    echo 📋 Ejecuta: scripts/install.bat
    set /a errores+=1
) else (
    echo    ✅ Dependencias OK
)

:: Test 3: Archivo de configuracion
echo.
echo [Test 3/6] Verificando configuracion...
if not exist "config\config_superzoo.json" (
    echo ❌ config_superzoo.json no encontrado
    echo 📋 Copia config/example_config.json a config/config_superzoo.json
    set /a errores+=1
) else (
    echo    ✅ config_superzoo.json encontrado
    echo    📋 Contenido:
    findstr "spreadsheet_id" config\config_superzoo.json
)

:: Test 4: Credenciales de Google
echo.
echo [Test 4/6] Verificando credenciales...
if not exist "config\service_account.json" (
    echo ⚠️ service_account.json no encontrado
    echo 📋 Coloca el archivo JSON de Google en config/service_account.json
) else (
    echo    ✅ service_account.json encontrado
    echo    📋 Email de service account:
    findstr "client_email" config\service_account.json
)

:: Test 5: Conexion a Google Sheets
echo.
echo [Test 5/6] Probando conexion a Google Sheets...
python -c "import gspread; from oauth2client.service_account import ServiceAccountCredentials; import json; creds = ServiceAccountCredentials.from_json_keyfile_name('config/service_account.json', ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']); client = gspread.authorize(creds); print('    ✅ Conexion exitosa')" >nul 2>&1
if errorlevel 1 (
    echo ❌ Error conectando a Google Sheets
    echo 📋 Verifica:
    echo    1. service_account.json es valido
    echo    2. La hoja esta compartida con la service account
    echo    3. APIs de Sheets y Drive habilitadas
    set /a errores+=1
) else (
    echo    ✅ Conexion a Google Sheets OK
)

:: Test 6: Estructura de carpetas
echo.
echo [Test 6/6] Verificando estructura...
if exist "src\scraper_superzoo.py" (
    echo    ✅ src/scraper_superzoo.py encontrado
) else (
    echo ❌ src/scraper_superzoo.py no encontrado
    set /a errores+=1
)

if exist "scripts" (
    echo    ✅ scripts/ encontrado
) else (
    echo ❌ scripts/ no encontrado
    set /a errores+=1
)

if exist "logs" (
    echo    ✅ logs/ encontrado
) else (
    echo    ⚠️ logs/ no encontrado (se creara automaticamente)
)

echo.
echo ========================================

:: Resumen de errores
if defined errores (
    if %errores%==0 (
        echo ✅ TODOS LOS TESTS PASARON
        echo.
        echo 📋 El scraper esta listo para ejecutarse
        echo 📋 Ejecuta: scripts/run_scraper.bat
    ) else (
        echo ❌ SE ENCONTRO %errores% ERROR(ES)
        echo.
        echo 📋 Revisa los errores marcados arriba
        echo 📋 Para ayuda: revisa el README.md
    )
) else (
    echo ✅ TODOS LOS TESTS PASARON
    echo.
    echo 📋 El scraper esta listo para ejecutarse
    echo 📋 Ejecuta: scripts/run_scraper.bat
)

echo.
echo ========================================
pause