from flask import Flask, render_template, request, jsonify
from ultralytics import YOLO
import os
import base64
import io
import cv2
import numpy as np
from PIL import Image
import json
from html import escape
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR / "models" / "my_model.pt"))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 Mo max par image

# modèle YOLO entraîné pendant le stage
model = YOLO(str(MODEL_PATH))

# fiches des composants
with open(BASE_DIR / "data" / "caracteristiques.json", "r", encoding="utf-8") as f:
    caracteristiques = json.load(f)


def format_fiche(label: str) -> str:
    """Fiche HTML d'un composant (texte échappé)."""
    fiche = caracteristiques.get(label)
    if not fiche:
        return f"<strong>{escape(label)}</strong> : aucune documentation trouvée."
    items = "".join(f"<li>{escape(c)}</li>" for c in fiche.get("caracteristiques", []))
    return f"<strong>{escape(label)}</strong> : {escape(fiche.get('description', ''))}<ul>{items}</ul>"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/', methods=['POST'])
def predict():
    try:
        image_data = request.form['image']
        image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # PIL donne du RGB alors que YOLO attend du BGR
        image_np = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # Appliquer le modèle YOLO
        results = model(image_np)
        result = results[0]

        annotated_frame = result.plot()

        # on renvoie l'image en base64 au lieu de l'enregistrer
        ok, buffer = cv2.imencode(".jpg", annotated_frame)
        if not ok:
            raise ValueError("Encodage de l'image impossible")
        image_b64 = base64.b64encode(buffer).decode("ascii")

        # une fiche par composant détecté
        labels = sorted({model.names[int(cls)] for cls in result.boxes.cls})
        documentation = [format_fiche(label) for label in labels] or ["Aucun composant détecté."]

        return jsonify({
            "image_path": f"data:image/jpeg;base64,{image_b64}",
            "documentation": "<br>".join(documentation)
        })

    except Exception:
        app.logger.exception("Erreur pendant la détection")
        return jsonify({"error": "Image invalide ou erreur de détection"}), 400


if __name__ == '__main__':
    app.run(
        debug=os.getenv("FLASK_DEBUG") == "1",
        host=os.getenv("HOST", "127.0.0.1"),  # 0.0.0.0 dans Docker
        port=int(os.getenv("PORT", "5000")),
    )
