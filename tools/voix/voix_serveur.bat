@echo off
rem Installe (1er lancement) puis demarre le programme de voix. Python 3.10 a 3.13 requis (python.org, cocher "Add to PATH").
cd /d "%~dp0"
if "%VOIX_MODELES%"=="" set "VOIX_MODELES=%~dp0modeles"
if exist env\.pret goto lancer
where python >nul 2>nul || (echo Installez d'abord Python 3.12 : https://www.python.org/downloads/ & pause & exit /b 1)
python -m venv env || goto erreur
env\Scripts\python -m pip install --upgrade pip
env\Scripts\python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu || goto erreur
env\Scripts\python -m pip install qwen-tts faster-whisper soundfile huggingface_hub imageio-ffmpeg || goto erreur
echo ok> env\.pret
:lancer
env\Scripts\python serveur.py %*
pause
exit /b
:erreur
echo L'installation a echoue, voir le message ci-dessus.
pause
