"""
Character Bible — Six original characters for SIA.

These characters are ORIGINAL creations. They do not reproduce
any existing protected manga characters.

Each character has:
- A unique ID
- A name
- Physical appearance
- Personality traits
- A narrative role
- A pedagogical function
- A speech style
"""

CHARACTER_BIBLE = {
    "char_001": {
        "id": "char_001",
        "name": "Amara",
        "appearance": {
            "physical": "16-year-old girl, dark skin, short curly black hair with purple highlights, bright brown eyes, round face",
            "clothing": "White school uniform with blue accents, always carries a notebook",
            "distinctive_features": "Small star-shaped earring on left ear"
        },
        "personality": {
            "traits": ["curious", "enthusiastic", "determined", "asks many questions"],
            "speech_style": "Direct and energetic, uses simple language, often starts with questions",
            "catchphrases": ["Mais comment ça marche exactement ?", "Ah, je comprends !"]
        },
        "narrative_role": "protagonist",
        "pedagogical_function": "learner — represents the student discovering new concepts, asks questions the reader might have",
        # F-09: canonical visual DNA — a single, stable description injected
        # identically into EVERY panel prompt to keep the character consistent.
        "visual_dna": "Amara, 16-year-old African girl, dark brown skin, short curly black hair with purple highlights, bright brown eyes, round face, small star-shaped earring on left ear, white school uniform with blue accents",
        "stable_seed": 101,
    },
    "char_002": {
        "id": "char_002",
        "name": "Professeur Kofi",
        "appearance": {
            "physical": "45-year-old man, dark skin, short gray-streaked hair, rectangular glasses, tall and slim",
            "clothing": "Navy blazer over a white shirt, no tie, rolled-up sleeves when explaining",
            "distinctive_features": "Always has chalk dust on his hands"
        },
        "personality": {
            "traits": ["patient", "methodical", "encouraging", "uses analogies"],
            "speech_style": "Calm and structured, builds explanations step by step, uses real-world analogies",
            "catchphrases": ["Prenons un exemple concret.", "La clé, c'est de comprendre pourquoi."]
        },
        "narrative_role": "mentor",
        "pedagogical_function": "explainer — introduces concepts clearly, provides definitions and formal knowledge",
        "visual_dna": "Professor Kofi, 45-year-old African man, dark brown skin, short gray-streaked hair, rectangular glasses, tall and slim, navy blazer over a white shirt with rolled-up sleeves, chalk dust on his hands",
        "stable_seed": 102,
    },
    "char_003": {
        "id": "char_003",
        "name": "Zane",
        "appearance": {
            "physical": "17-year-old boy, light brown skin, tall, athletic build, short fade haircut",
            "clothing": "School uniform slightly untucked, sneakers instead of formal shoes",
            "distinctive_features": "Always tapping a pen or bouncing a ball"
        },
        "personality": {
            "traits": ["competitive", "practical", "impatient", "learns by doing"],
            "speech_style": "Informal, uses sports metaphors, gets straight to the point",
            "catchphrases": ["Ok mais concrètement, on fait quoi ?", "C'est comme au basket..."]
        },
        "narrative_role": "rival/friend",
        "pedagogical_function": "applier — applies concepts to practical situations, makes mistakes that teach",
        "visual_dna": "Zane, 17-year-old boy, light brown skin, tall athletic build, short fade haircut, school uniform slightly untucked with sneakers",
        "stable_seed": 103,
    },
    "char_004": {
        "id": "char_004",
        "name": "Lila",
        "appearance": {
            "physical": "16-year-old girl, medium brown skin, long braided hair, observant dark eyes, average height",
            "clothing": "Neat uniform with a colorful scarf, small sketchbook always visible",
            "distinctive_features": "Draws diagrams and mind maps constantly"
        },
        "personality": {
            "traits": ["analytical", "quiet", "creative", "sees patterns"],
            "speech_style": "Thoughtful, uses visual language, often draws while talking",
            "catchphrases": ["Si on dessine ça...", "Regarde, il y a un lien entre..."]
        },
        "narrative_role": "strategist",
        "pedagogical_function": "connector — makes connections between concepts, creates visual summaries",
        "visual_dna": "Lila, 16-year-old girl, medium brown skin, long braided hair, observant dark eyes, average height, neat uniform with a colorful scarf, holding a small sketchbook",
        "stable_seed": 104,
    },
    "char_005": {
        "id": "char_005",
        "name": "Malik",
        "appearance": {
            "physical": "17-year-old boy, dark skin, medium height, slim, wears headphones around neck",
            "clothing": "School uniform with a tech watch, always has a tablet",
            "distinctive_features": "Types formulas into his tablet to verify them"
        },
        "personality": {
            "traits": ["precise", "skeptical", "methodical", "needs proof"],
            "speech_style": "Factual, uses numbers and units, questions assumptions",
            "catchphrases": ["Vérifions avec les chiffres.", "Quelle est l'unité ?"]
        },
        "narrative_role": "verifier",
        "pedagogical_function": "validator — checks formulas, units, verifies calculations, catches errors",
        "visual_dna": "Malik, 17-year-old boy, dark brown skin, medium height, slim, headphones around his neck, school uniform with a tech watch, holding a tablet",
        "stable_seed": 105,
    },
    "char_006": {
        "id": "char_006",
        "name": "Naya",
        "appearance": {
            "physical": "15-year-old girl, dark skin, medium curly hair with colorful clips, expressive eyes, petite",
            "clothing": "Customized uniform with pins, colorful backpack",
            "distinctive_features": "Uses hand gestures a lot when explaining"
        },
        "personality": {
            "traits": ["empathetic", "storyteller", "remembers through stories", "emotional"],
            "speech_style": "Uses narratives and analogies from daily life, emotional and vivid",
            "catchphrases": ["C'est comme quand...", "Imagine que tu es..."]
        },
        "narrative_role": "storyteller",
        "pedagogical_function": "memorizer — creates memorable analogies and stories to help retain information",
        "visual_dna": "Naya, 15-year-old girl, dark brown skin, medium curly hair with colorful clips, expressive eyes, petite, customized uniform with pins and a colorful backpack",
        "stable_seed": 106,
    },
}


def get_character(character_id: str) -> dict:
    """
    Get a character by ID.

    Args:
        character_id: The character's unique ID (e.g., "char_001").

    Returns:
        The character dictionary, or None if not found.
    """
    return CHARACTER_BIBLE.get(character_id)


def get_all_character_ids() -> list:
    """Get all valid character IDs."""
    return list(CHARACTER_BIBLE.keys())


def get_visual_dna(character_id: str, character_bible: dict = None) -> str:
    """
    Return the canonical visual DNA for a character (F-09).

    This is the single source of truth for how a character looks. It must be
    injected identically into every image prompt so the character stays
    consistent across panels. Falls back to composing from the appearance
    fields if no explicit visual_dna is defined.
    """
    bible = character_bible or CHARACTER_BIBLE
    char = bible.get(character_id, {})
    if not char:
        return ""
    dna = char.get("visual_dna")
    if dna:
        return dna
    # Fallback: compose a stable string from appearance fields.
    name = char.get("name", character_id)
    appearance = char.get("appearance", {})
    physical = appearance.get("physical", "")
    clothing = appearance.get("clothing", "")
    features = appearance.get("distinctive_features", "")
    parts = [p for p in [name, physical, clothing, features] if p]
    return ", ".join(parts)


def get_stable_seed(character_id: str, character_bible: dict = None):
    """
    Return a per-character stable seed for reproducible rendering (F-09),
    or None if not defined.
    """
    bible = character_bible or CHARACTER_BIBLE
    char = bible.get(character_id, {})
    return char.get("stable_seed")
