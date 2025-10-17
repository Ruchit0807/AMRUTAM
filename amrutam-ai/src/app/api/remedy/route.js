export const runtime = "nodejs";

function localRemedy(symptoms) {
  const q = (symptoms || "").trim().toLowerCase();
  if (!q) return { structured: null, text: "" };
  const rules = [
    [
      ["itch", "red", "rash", "eczema", "dry"],
      {
        disease: "Eczema / Atopic Dermatitis",
        understanding: "Skin barrier dysfunction with inflammation and dryness.",
        herbs: [
          "Neem (Azadirachta indica): Anti-inflammatory and antimicrobial",
          "Manjistha (Rubia cordifolia): Blood purifier supportive",
          "Turmeric (Curcuma longa): Curcumin supports inflammation balance",
        ],
        home_remedies: [
          "Aloe vera gel thin layer 2x daily",
          "Virgin coconut oil as emollient",
          "Colloidal oatmeal bath for itching relief",
        ],
        lifestyle: [
          "Use mild, fragrance-free cleansers",
          "Short lukewarm showers; moisturize within 3 minutes",
          "Identify and avoid triggers (detergents, wool, stress)",
        ],
      },
    ],
    [
      ["acne", "pimple", "oily", "blackhead"],
      {
        disease: "Acne Vulgaris",
        understanding: "Pore blockage with excess sebum and bacterial overgrowth.",
        herbs: [
          "Neem (Azadirachta indica): Supports skin clarity",
          "Tulsi (Ocimum sanctum): Antimicrobial support",
          "Turmeric (Curcuma longa): Inflammation balance",
        ],
        home_remedies: [
          "Honey spot application (15–20 min, then rinse)",
          "Aloe vera gel thin layer at night",
          "Non-comedogenic moisturizer daily",
        ],
        lifestyle: [
          "Avoid picking; gentle cleansing twice a day",
          "Prefer low-glycemic diet; adequate sleep",
          "Manage stress (breathwork, walks)",
        ],
      },
    ],
    [
      ["fungal", "ringworm", "tinea", "itchy patches"],
      {
        disease: "Tinea (Dermatophyte infection)",
        understanding: "Superficial fungal infection in keratinized tissues.",
        herbs: [
          "Triphala: Traditional cleansing support",
          "Tea tree (Melaleuca): Topical antimicrobial",
          "Turmeric paste: Local application support",
        ],
        home_remedies: [
          "Keep area dry; change damp clothing promptly",
          "Diluted apple cider vinegar dab (if not irritating)",
          "Laundry hot wash for towels and clothes",
        ],
        lifestyle: [
          "Avoid shared personal items",
          "Wear breathable fabrics",
        ],
      },
    ],
  ];
  for (const [keys, rec] of rules) {
    if (keys.some((k) => new RegExp(`\\b${k.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\$&")}\\b`).test(q))) {
      return { structured: rec, text: "" };
    }
  }
  return {
    structured: {
      disease: "General Skin Concern",
      understanding: "Support skin barrier and reduce inflammation while assessing triggers.",
      herbs: [
        "Aloe vera: Soothing and hydrating",
        "Turmeric: Inflammation balance",
        "Triphala: Traditional support",
      ],
      home_remedies: [
        "Gentle cleanser; avoid harsh scrubs",
        "Moisturize after bathing",
        "Sun protection daily",
      ],
      lifestyle: [
        "Balanced diet; adequate hydration",
        "Regular sleep and stress management",
      ],
    },
    text: "",
  };
}

export async function POST(request) {
  try {
    const { symptoms } = await request.json();
    const textInput = (symptoms || "").toString();
    if (!textInput.trim()) throw new Error("No symptoms provided");

    const backendUrl = process.env.NEXT_PUBLIC_API_URL || process.env.API_URL;

    // Fallback to local mapping if no backend configured
    if (!backendUrl) {
      return Response.json(localRemedy(textInput));
    }

    try {
      const response = await fetch(`${backendUrl}/api/remedy`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ symptoms: textInput }),
      });

      if (response.ok) {
        const data = await response.json();
        return Response.json(data);
      }
      // If backend returns error, fall back
    } catch {}

    // Last resort fallback
    return Response.json(localRemedy(textInput));
  } catch (e) {
    return new Response(JSON.stringify({ error: e.message || "Invalid request" }), { status: 400 });
  }
}
