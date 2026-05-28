@echo off
chcp 65001 >nul
echo ========================================
echo   金铲铲助手 - EXE 打包
echo ========================================

pip install -r requirements.txt

pyinstaller ^
    --onefile ^
    --windowed ^
    --name "tft-helper" ^
    --add-data "config.py;." ^
    --add-data "models;models" ^
    --hidden-import=cv2 ^
    --hidden-import=customtkinter ^
    --hidden-import=ultralytics ^
    --hidden-import=PIL ^
    --hidden-import=numpy ^
    main.py

echo.
echo 打包完成! EXE 在 dist\tft-helper.exe
pause
