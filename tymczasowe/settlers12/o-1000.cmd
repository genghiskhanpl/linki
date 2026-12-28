@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d G:\claude\retronics\04-posty-grafiki\2026-12-29_settlers-1-kontra-2
"C:\Users\lukas\AppData\Local\Programs\Python\Python311\python.exe" G:\claude\narzedzia\meta\karuzela.py --profil retronics ig --files settlers12-1.jpg settlers12-2.jpg settlers12-3.jpg settlers12-4.jpg --caption-file ig.txt --zapisz stan.json --real >> log-1000.txt 2>&1
