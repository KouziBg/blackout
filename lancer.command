#!/bin/bash
# Auteur : Chamss
# Lanceur Mac et Linux : « bash lancer.command » dans un terminal ouvert dans ce dossier.
# Sur Mac, un double-clic marche aussi une fois le fichier rendu exécutable (chmod +x lancer.command).
# La première fois, il crée l'environnement .venv et installe le jeu, puis il lance Blackout.

cd "$(dirname "$0")" || exit 1

if ! .venv/bin/python -c "import blackout, pygame" 2>/dev/null; then
    echo "Première fois : installation du jeu (environ une minute)..."
    python3 -m venv .venv || { echo "Il faut Python 3.10 ou plus."; read -r; exit 1; }
    .venv/bin/python -m pip install --quiet -e . || { echo "L'installation a échoué."; read -r; exit 1; }
fi

.venv/bin/python -m blackout
