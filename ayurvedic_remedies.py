import re

def local_ayurvedic_remedy(text: str) -> dict:
    q = (text or "").strip().lower()
    if not q:
        return {"structured": None, "text": ""}
    mapping = [
        (
            ["eczema", "itch", "red", "dry", "rash"],
            {
                "disease": "Eczema / Atopic Dermatitis",
                "understanding": "Skin barrier dysfunction with inflammation and dryness.",
                "herbs": [
                    "Neem (Azadirachta indica)",
                    "Manjistha (Rubia cordifolia)",
                    "Turmeric (Curcuma longa)",
                ],
                "home_remedies": [
                    "Aloe vera thin layer 2x daily",
                    "Virgin coconut oil as emollient",
                    "Colloidal oatmeal bath",
                ],
                "lifestyle": [
                    "Mild cleansers, moisturize post-bath",
                    "Avoid known triggers",
                ],
            },
        ),
        (
            ["acne", "pimple", "oily", "blackhead"],
            {
                "disease": "Acne Vulgaris",
                "understanding": "Pore blockage with excess sebum.",
                "herbs": ["Neem", "Tulsi", "Turmeric"],
                "home_remedies": [
                    "Honey spot (15–20 min)",
                    "Aloe at night",
                ],
                "lifestyle": [
                    "Low-glycemic diet",
                    "Gentle cleansing; avoid picking",
                ],
            },
        ),
    ]
    for keys, rec in mapping:
        if any(re.search(rf"\b{re.escape(k)}\b", q) for k in keys):
            return {"structured": rec, "text": ""}
    return {
        "structured": {
            "disease": "General Skin Concern",
            "understanding": "Support skin barrier and reduce inflammation while assessing triggers.",
            "herbs": ["Aloe vera", "Turmeric", "Triphala"],
            "home_remedies": ["Gentle cleanser", "Moisturize", "Sun protection"],
            "lifestyle": ["Balanced diet", "Regular sleep"],
        },
        "text": "",
    }

if __name__ == "__main__":
    # Simple manual test
    import sys
    print(local_ayurvedic_remedy("itchy red patches"))
