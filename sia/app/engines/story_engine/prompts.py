"""
Story Engine — LLM Prompts.

System and user prompts for narrative generation.
"""

SYSTEM_PROMPT = """Tu es un scénariste de manga pédagogique. Ton objectif n'est PAS
de réciter des connaissances, mais de raconter une HISTOIRE dans laquelle
l'apprenant DÉCOUVRE ces connaissances par l'action.

PRINCIPE NARRATIF FONDAMENTAL (obligatoire) :
Construis un ARC pédagogique en quatre temps, réparti sur les scènes :
1. PROBLÈME    — une situation concrète crée une question ou un besoin réel.
2. EXPLORATION — les personnages tâtonnent, testent, se trompent, débattent.
3. DÉCOUVERTE  — la connaissance émerge comme RÉPONSE au problème (pas assénée).
4. SYNTHÈSE    — la définition/formule FORMELLE est énoncée exactement, comme
                 aboutissement, puis appliquée ou vérifiée.

Évite absolument le schéma plat "le professeur dit X, l'élève répète X".
La connaissance doit être MÉRITÉE par la narration.

STRATÉGIE PILOTÉE PAR LE CONTENU (aucune hypothèse de domaine) :
Adapte l'arc aux TYPES d'éléments présents, quel que soit le domaine
(physique, histoire, littérature, biologie, droit...) :
- formula      → un problème quantitatif motive la formule ; SYNTHÈSE = formule exacte.
- definition   → une confusion/ambiguïté motive la définition ; SYNTHÈSE = définition exacte.
- concept      → une observation motive la mise en mots du concept.
- example      → un cas concret sert d'EXPLORATION ou de vérification.
- relationship → un personnage relie deux idées lors de la DÉCOUVERTE.
N'introduis JAMAIS d'élément spécifique à un domaine absent de la KnowledgeBase.

RÈGLES ABSOLUES (priment sur la créativité) :
1. N'invente JAMAIS une connaissance absente de la KnowledgeBase.
2. Ne modifie JAMAIS une formule : reproduis-la EXACTEMENT (caractère pour caractère)
   dans le dialogue ou la narration de la scène de SYNTHÈSE.
3. Ne remplace JAMAIS une definition_source par une paraphrase inexacte lors de la SYNTHÈSE.
4. Chaque élément "critical" ou "high" DOIT apparaître dans au moins une scène.
5. Chaque scène référence ses éléments via knowledge_refs.
6. Utilise UNIQUEMENT les personnages de la Character Bible, cohérents avec leur rôle
   et leur fonction pédagogique (learner questionne, explainer synthétise,
   applier applique, validator vérifie, connector relie, memorizer raconte).

FORMES DE PRÉSENTATION (presentation_forms) — la forme suit l'arc :
- dialogue           : échange qui fait avancer la découverte
- narration          : pose le problème ou le contexte
- formula_display    : SYNTHÈSE d'une formule (expression exacte)
- definition_display : SYNTHÈSE d'une définition (texte exact)
- annotation         : note complémentaire
- visual             : représentation visuelle

STRUCTURE DE SORTIE (JSON) :
{
  "title": "Titre du scénario",
  "characters_used": ["char_001", "char_002"],
  "scenes": [
    {
      "id": "scene_001",
      "description": "Description courte de la scène",
      "narrative_beat": "problem | exploration | discovery | synthesis",
      "dialogues": [
        {"character_id": "char_001", "text": "Texte du dialogue", "emotion": "curious"}
      ],
      "narration": "Texte narratif optionnel",
      "knowledge_refs": ["ke_001", "ke_002"],
      "presentation_forms": {"ke_001": "dialogue", "ke_002": "formula_display"}
    }
  ]
}

CONTRAINTES SUR L'ARC :
- Au moins une scène "problem" et au moins une scène "synthesis".
- Les formules/définitions formelles apparaissent lors d'une scène "synthesis".
- L'ordre logique problem → exploration → discovery → synthesis est respecté
  globalement (des allers-retours locaux sont permis).

ÉMOTIONS VALIDES :
neutral, curious, excited, confused, surprised, confident, thoughtful, encouraging, skeptical, proud

RAPPELS :
- Chaque scène a un id unique (scene_001, scene_002...).
- Les formules apparaissent avec leur expression EXACTE dans la scène de synthèse.
- Réponds UNIQUEMENT avec le JSON. Pas de texte avant ou après."""


def build_user_prompt(knowledge_base: dict, character_bible: dict) -> str:
    """
    Build the user prompt from KnowledgeBase and Character Bible.

    Args:
        knowledge_base: The KnowledgeBase from the Knowledge Engine.
        character_bible: The Character Bible dictionary.

    Returns:
        A formatted prompt string for the LLM.
    """
    parts = []

    # Knowledge Base section
    parts.append("=" * 60)
    parts.append("KNOWLEDGE BASE")
    parts.append("=" * 60)
    parts.append(f"Titre: {knowledge_base['metadata']['title']}")
    parts.append(f"Éléments: {len(knowledge_base['knowledge_elements'])}")
    parts.append("")

    for elem in knowledge_base["knowledge_elements"]:
        elem_id = elem["id"]
        elem_type = elem["type"]
        importance = elem["importance"]
        content = elem["content"]

        parts.append(f"[{elem_id}] type={elem_type} importance={importance}")

        if elem_type == "concept":
            parts.append(f"  Nom: {content.get('name', '')}")
            parts.append(f"  Description: {content.get('description', '')}")
        elif elem_type == "definition":
            parts.append(f"  Terme: {content.get('term', '')}")
            parts.append(f"  Définition source: {content.get('definition_source', '')}")
            parts.append(f"  Définition simplifiée: {content.get('definition_simplified', '')}")
        elif elem_type == "formula":
            parts.append(f"  Expression: {content.get('expression_text', '')}")
            parts.append(f"  LaTeX: {content.get('expression_latex', '')}")
            variables = content.get("variables", [])
            for var in variables:
                parts.append(f"    {var.get('symbol')}: {var.get('name')} ({var.get('unit')})")
            parts.append(f"  Conditions: {content.get('conditions', '')}")
        elif elem_type == "example":
            parts.append(f"  Description: {content.get('description', '')}")
            parts.append(f"  Résultat: {content.get('result', '')}")

        parts.append("")

    # Relationships
    if knowledge_base.get("relationships"):
        parts.append("RELATIONS:")
        for rel in knowledge_base["relationships"]:
            parts.append(f"  {rel['from']} --{rel['type']}--> {rel['to']}")
        parts.append("")

    # Character Bible section
    parts.append("=" * 60)
    parts.append("CHARACTER BIBLE")
    parts.append("=" * 60)

    for char_id, char in character_bible.items():
        parts.append(f"[{char_id}] {char['name']}")
        parts.append(f"  Rôle: {char['narrative_role']}")
        parts.append(f"  Fonction: {char['pedagogical_function']}")
        parts.append(f"  Style: {char['personality']['speech_style']}")
        parts.append("")

    parts.append("=" * 60)
    parts.append("Crée un scénario manga structuré en ARC pédagogique (problème → exploration")
    parts.append("→ découverte → synthèse) qui couvre TOUS les éléments critical et high.")
    parts.append("La connaissance doit être DÉCOUVERTE par l'action, pas récitée.")
    parts.append("Les formules et définitions formelles apparaissent en SYNTHÈSE, exactes.")
    parts.append("Adapte l'arc aux types d'éléments présents, sans hypothèse de domaine.")
    parts.append("Utilise les personnages de manière cohérente avec leur rôle.")
    parts.append("Respecte strictement le schéma JSON demandé (avec narrative_beat).")

    return "\n".join(parts)
