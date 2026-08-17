@echo off
setlocal
cd /d "%~dp0"

python -m pip install -r requirements-build.txt
if errorlevel 1 exit /b 1

python -m PyInstaller --noconfirm --clean ProjetoComputacaoGrafica.spec
if errorlevel 1 exit /b 1

echo.
echo Executavel gerado em dist\ProjetoComputacaoGrafica.exe
endlocal

