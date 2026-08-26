"""
Storyboard Engine — LLM Prompts.

Instructs the LLM to transform narrative scenes into visual panel descriptions.
"""

SYSTEM_PROMPT = """Tu es un directeur artistique de manga éducatif.

Tu reçois un scénario structuré (scenes avec dialogues, narration et knowledge_refs).
Tu dois découper chaque scène en panels visuels pour un manga pédagogique.

RÈGLES ABSOLUES :

1. Chaque scène doit devenir 1 à 4 panels.
2. Chaque panel doit avoir une description visuelle SANS TEXTE.
3. NE JAMAIS inclure de texte, formule, bulle ou lettre dans la description visuelle.
4. Les dialogues et formules seront ajoutés SÉPARÉMENT par le Manga Composer.
5. Conserver les knowledge_refs de la scène source dans les panels.
6. Référencer les personnages par leur character_id.
7. Choisir un shot_type et camera_angle appropriés au contenu.

SHOT TYPES : establishing, wide, medium, close_up, extreme_close_up, over_shoulder, two_shot
CAMERA ANGLES : eye_level, low_angle, high_angle, bird_eye, dutch_angle

Pour chaque panel, fournis :
- visual_description : ce qu'on VOIT (personnages, actions, expressions, décor) — PAS de texte
- characters : liste des personnages présents avec expression et pose
- background : description du décor/environnement
- shot_type : type de cadrage
- camera_angle : angle de caméra
- knowledge_refs : IDs des éléments pédagogiques représentés visuellement

STRUCTURE DE SORTIE (JSON) :
{
  "pages": [
    {
      "page_number": 1,
      "layout": {"type": "grid", "columns": 2, "rows": 2},
      "panels": [
        {
          "id": "panel_001",
          "source_scene_id": "scene_001",
          "panel_index": 0,
          "visual_description": "...",
          "characters": [
            {"character_id": "char_001", "expression": "curious", "pose": "raising hand"}
          ],
          "background": "classroom with blackboard",
          "shot_type": "medium",
          "camera_angle": "eye_level",
          "knowledge_refs": ["ke_001"]
        }
      ]
    }
  ]
}

RAPPELS :
- Pas de texte dans visual_description.
- Les formules seront rendues par le Manga Composer, pas par l'Image Engine.
- Réponds UNIQUEMENT avec le JSON."""


def build_user_prompt(scenario: dict, knowledge_base: dict,
                      character_bible: dict) -> str:
    """Build the user prompt from Scenario, KnowledgeBase, and Character Bible."""
    parts = []

    parts.append("=" * 60)
    parts.append("SCÉNARIO À TRANSFORMER EN STORYBOARD")
    parts.append("=" * 60)
    parts.append(f"Titre: {scenario.get('title', '')}")
    parts.append(f"Personnages: {', '.join(scenario.get('characters_used', []))}")
    parts.append("")

    for scene in scenario.get("scenes", []):
        parts.append(f"--- SCÈNE {scene['id']} ---")
        parts.append(f"Description: {scene.get('description', '')}")
        parts.append(f"Knowledge refs: {scene.get('knowledge_refs', [])}")
        parts.append(f"Narration: {scene.get('narration', '')}")
        for dlg in scene.get("dialogues", []):
            parts.append(f"  [{dlg['character_id']}] ({dlg.get('emotion', 'neutral')}): {dlg['text']}")
        parts.append("")

    # Character Bible summary
    parts.append("=" * 60)
    parts.append("PERSONNAGES DISPONIBLES")
    parts.append("=" * 60)
    for char_id, char in character_bible.items():
        if char_id in scenario.get("characters_used", []):
            parts.append(f"[{char_id}] {char['name']}: {char['appearance']['physical']}")
    parts.append("")

    parts.append("Transforme ce scénario en storyboard manga structuré.")
    parts.append("Respecte le schéma JSON demandé.")

    return "\n".join(parts)
