@echo off
REM Auteur : Chamss
REM Lanceur Windows : double-clic.
REM La premiere fois, il cree l environnement .venv et installe le jeu, puis il lance Blackout.

cd /d "%~dp0"

.venv\Scripts\python -c "import blackout, pygame" 2>nul
if errorlevel 1 (
    echo Premiere fois : installation du jeu, environ une minute...
    py -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 (
        echo Il faut Python 3.10 ou plus.
        pause
        exit /b 1
    )
    .venv\Scripts\python -m pip install --quiet -e .
    if errorlevel 1 (
        echo L installation a echoue.
        pause
        exit /b 1
    )
)

.venv\Scripts\python -m blackout
if errorlevel 1 pause
