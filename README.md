# Reconnaissance faciale

Projet de Machine Learning (ECES 2025-2026) : identification de visages en temps réel avec OpenCV et face_recognition, avec annonce vocale et alertes.

## Prérequis
Windows, Python 3.12 et une webcam.

## Installation
```
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
pip install --no-deps face_recognition
```

## Utilisation
1. Ajoutez des photos dans `known_faces/`.
2. Copiez `profiles.example.json` en `profiles.json` et complétez-le.
3. Lancez `python main.py` (touche `q` ou Échap pour quitter).

## Auteurs
- Viston Prinsley NDOUKOULOU ([viston-data](https://github.com/viston-data))
- Nom du premier ami: ONKOUO Emmanuel Fils ([the-legend6](https://github.com/the-legend6))
