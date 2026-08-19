@echo off
setlocal enabledelayedexpansion

echo ========================================
echo 🐾 SUPERZOO SCRAPER - INSTALADOR
echo ========================================
echo.

:: Verificar Python
echo [1/4] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no encontrado
    echo.
    echo 📥 Descargar Python desde: https://python.org/
    echo 📋 Asegurate de marcar "Add Python to PATH"
    echo.
    pause
    exit /b 1
)
for /f "delims=" %%i in ('python --version 2^>^&1') do echo    ✅ %%i

:: Verificar pip
echo.
echo [2/4] Verificando pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip no encontrado
    echo.
    echo 📋 Ejecuta: python -m ensurepip --upgrade
    pause
    exit /b 1
)
echo    ✅ pip disponible

:: Instalar dependencias
echo.
echo [3/4] Instalando dependencias...
echo    Esto puede tomar unos minutos...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Error instalando dependencias
    echo.
    echo 📋 Intentando instalacion individual...
    pip install requests beautifulsoup4 lxml gspread oauth2client selenium webdriver-manager schedule
    if errorlevel 1 (
        echo ❌ Error instalando dependencias manualmente
        echo 📋 Revisa tu conexion a internet
        pause
        exit /b 1
    )
)
echo    ✅ Dependencias instaladas

:: Verificar archivos
echo.
echo [4/4] Verificando archivos...
if not exist "config\service_account.json" (
    echo ⚠️ Archivo service_account.json no encontrado
    echo.
    echo 📋 PASOS PARA CONFIGURAR GOOGLE SHEETS:
    echo 1. Ve a https://console.cloud.google.com/
    echo 2. Crea una Service Account
    echo 3. Descarga el JSON y renombralo a service_account.json
    echo 4. Colocalo en la carpeta config/
    echo.
    echo 📋 O puedes usar el archivo example_config.json como guia
) else (
    echo    ✅ service_account.json encontrado
)

if not exist "config\config_superzoo.json" (
    echo ⚠️ Archivo config_superzoo.json no encontrado
    echo.
    echo 📋 Creando configuracion desde example_config.json...
    if exist "config\example_config.json" (
        copy "config\example_config.json" "config\config_superzoo.json"
        echo    ✅ Configuracion creada
        echo 📋 Edita config/config_superzoo.json con tu spreadsheet_id
    ) else (
        echo ⚠️ No se encontro example_config.json
        echo 📋 Crea config/config_superzoo.json manualmente
    )
) else (
    echo    ✅ config_superzoo.json encontrado
)

:: Crear directorio de logs
if not exist "logs" (
    mkdir logs
    echo    ✅ Carpeta logs creada
)

echo.
echo ========================================
echo ✅ INSTALACION COMPLETADA
echo ========================================
echo.
echo 📋 SIGUIENTES PASOS:
echo 1. Configura config/config_superzoo.json con tu spreadsheet_id
echo 2. Comparte tu hoja de Google con la service account
echo 3. Ejecuta: scripts/run_scraper.bat
echo.
echo 📋 Para verificar la configuracion:
echo    Ejecuta: scripts/test_scraper.bat
echo.
pause