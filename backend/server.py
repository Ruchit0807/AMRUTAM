import os
import io
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image

# Remedy imports
import re


class RemedyRequest(BaseModel):
    symptoms: str


def load_model(model_path: str, num_classes: int):
    from efficientnet_pytorch import EfficientNet
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = EfficientNet.from_name('efficientnet-b0')
    model._fc = nn.Linear(model._fc.in_features, num_classes)
    state = torch.load(model_path, map_location=device)
    model.load_state_dict(state)
    model.eval().to(device)
    return model, device


# -------- Config --------
CLASS_NAMES = [
    'Acne', 'Actinic_Keratosis', 'Benign_tumors', 'Bullous', 'Candidiasis',
    'DrugEruption', 'Eczema', 'Infestations_Bites', 'Lichen', 'Lupus',
    'Moles', 'Psoriasis', 'Rosacea', 'Seborrh_Keratoses', 'SkinCancer',
    'Sun_Sunlight_Damage', 'Tinea', 'Unknown_Normal', 'Vascular_Tumors',
    'Vasculitis', 'Vitiligo', 'Warts'
]

TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

MODEL_PATH = os.getenv("MODEL_PATH", os.path.join(os.path.dirname(__file__), "..", "best_efficientnet.pth"))
MODEL_PATH = os.path.abspath(MODEL_PATH)



# Lazy globals (load on first use)
_model = None
_device = None


def get_model():
    global _model, _device
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise RuntimeError(f"Model file not found at {MODEL_PATH}")
        _model, _device = load_model(MODEL_PATH, len(CLASS_NAMES))
    return _model, _device


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/remedy")
def remedy(req: RemedyRequest):
    text = (req.symptoms or "").strip().lower()
    if not text:
        raise HTTPException(status_code=400, detail="symptoms required")

    # Simple rule-based mapping by keywords
    rules = [
        (
            ["itch", "red", "rash", "eczema", "dry"],
            {
                "disease": "Eczema / Atopic Dermatitis",
                "understanding": "Skin barrier dysfunction with inflammation and dryness.",
                "herbs": [
                    "Neem (Azadirachta indica): Anti-inflammatory and antimicrobial",
                    "Manjistha (Rubia cordifolia): Blood purifier supportive",
                    "Turmeric (Curcuma longa): Curcumin supports inflammation balance",
                ],
                "home_remedies": [
                    "Aloe vera gel thin layer 2x daily",
                    "Virgin coconut oil as emollient",
                    "Colloidal oatmeal bath for itching relief",
                ],
                "lifestyle": [
                    "Use mild, fragrance-free cleansers",
                    "Short lukewarm showers; moisturize within 3 minutes",
                    "Identify and avoid triggers (detergents, wool, stress)",
                ],
            },
        ),
        (
            ["acne", "pimple", "oily", "blackhead"],
            {
                "disease": "Acne Vulgaris",
                "understanding": "Pore blockage with excess sebum and bacterial overgrowth.",
                "herbs": [
                    "Neem (Azadirachta indica): Supports skin clarity",
                    "Tulsi (Ocimum sanctum): Antimicrobial support",
                    "Turmeric (Curcuma longa): Inflammation balance",
                ],
                "home_remedies": [
                    "Honey spot application (15–20 min, then rinse)",
                    "Aloe vera gel thin layer at night",
                    "Non-comedogenic moisturizer daily",
                ],
                "lifestyle": [
                    "Avoid picking; gentle cleansing twice a day",
                    "Prefer low-glycemic diet; adequate sleep",
                    "Manage stress (breathwork, walks)",
                ],
            },
        ),
        (
            ["fungal", "ringworm", "tinea", "itchy patches"],
            {
                "disease": "Tinea (Dermatophyte infection)",
                "understanding": "Superficial fungal infection in keratinized tissues.",
                "herbs": [
                    "Triphala: Traditional cleansing support",
                    "Tea tree (Melaleuca): Topical antimicrobial",
                    "Turmeric paste: Local application support",
                ],
                "home_remedies": [
                    "Keep area dry; change damp clothing promptly",
                    "Diluted apple cider vinegar dab (if not irritating)",
                    "Laundry hot wash for towels and clothes",
                ],
                "lifestyle": [
                    "Avoid shared personal items",
                    "Wear breathable fabrics",
                ],
            },
        ),
    ]

    selected = None
    for keys, rec in rules:
        if any(re.search(rf"\b{re.escape(k)}\b", text) for k in keys):
            selected = rec
            break

    if selected is None:
        selected = {
            "disease": "General Skin Concern",
            "understanding": "Support skin barrier and reduce inflammation while assessing triggers.",
            "herbs": [
                "Aloe vera: Soothing and hydrating",
                "Turmeric: Inflammation balance",
                "Triphala: Traditional support",
            ],
            "home_remedies": [
                "Gentle cleanser; avoid harsh scrubs",
                "Moisturize after bathing",
                "Sun protection daily",
            ],
            "lifestyle": [
                "Balanced diet; adequate hydration",
                "Regular sleep and stress management",
            ],
        }

    return {"structured": selected}


@app.post("/api/skin")
async def skin(image: UploadFile = File(...)):
    if not image:
        raise HTTPException(status_code=400, detail="image required")

    content = await image.read()
    try:
        pil = Image.open(io.BytesIO(content)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="invalid image")

    model, device = get_model()
    img_t = TRANSFORM(pil).unsqueeze(0).to(device)
    with torch.no_grad():
        logits = model(img_t)
        probs = torch.softmax(logits, dim=1)
        conf, pred = torch.max(probs, 1)
        predicted_class = CLASS_NAMES[pred.item()]
        confidence = float(conf.item())

    return {
        "disease": predicted_class,
        "confidence": confidence,
    }


# Run: uvicorn backend.server:app --host 0.0.0.0 --port 8000

