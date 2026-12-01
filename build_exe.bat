@echo off
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "DotaCS_Launcher" ^
  --icon "assets\cat_icon.ico" ^
  --add-data "assets;assets" ^
  main.py
echo.
echo Готово: dist\DotaCS_Launcher.exe
pause
