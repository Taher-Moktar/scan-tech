# scan-tech

Appli web qui reconnaît des composants électroniques avec la webcam et affiche une petite fiche pour chacun (description et caractéristiques).

Fait à deux avec Adem Hadidene pendant notre stage d'été chez Devwise en 2025. Le but : aider quelqu'un qui débute en électronique à savoir quel composant il a devant lui.

Le modèle reconnaît 7 classes : condensateur, LED bleue, LED rouge, LED verte, et des résistances de 2,2 kΩ, 20 kΩ et 220 kΩ.

## Fonctionnement

La page prend une photo avec la webcam et l'envoie à Flask. YOLO détecte les composants, et le serveur renvoie l'image avec les boîtes et les fiches qui viennent de `data/caracteristiques.json`.

## Modèle

YOLO11s fine-tuné sur nos propres photos, 200 epochs en 640x640 sur Google Colab. En fin d'entraînement : précision 0,86, rappel 0,85, mAP50 0,86.

| Entraînement | Matrice de confusion |
|---|---|
| ![Résultats](docs/training/results.png) | ![Confusion](docs/training/confusion_matrix_normalized.png) |

Les paramètres sont dans [docs/training/args.yaml](docs/training/args.yaml).

Le dataset est petit : la loss de validation remonte vers l'epoch 70, on aurait pu arrêter plus tôt. Les résistances se reconnaissent par leurs couleurs, donc la lumière joue beaucoup.

## Lancer

Les poids `my_model.pt` sont dans les [Releases](https://github.com/Taher-Moktar/scan-tech/releases), à mettre dans `models/`.

Avec Docker :

```bash
docker compose up --build
```

Sans Docker :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

L'appli est sur http://localhost:5000.

Pour tester juste le modèle sur une image, une vidéo ou la webcam :

```bash
python scripts/yolo_detect.py --model models/my_model.pt --source usb0
```

Technos : Python, YOLO11 (Ultralytics), OpenCV, Flask, JavaScript.
