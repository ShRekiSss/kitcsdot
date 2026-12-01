@echo off
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "kitcsdot" ^
  --icon "assets\cat_icon.ico" ^
  --add-data "assets;assets" ^
  main.py
echo.
echo Готово: dist\kitcsdot.exe
pause
