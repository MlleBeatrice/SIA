"""
Knowledge Engine — LLM Prompts.

System and user prompts for the Knowledge Engine.
These prompts instruct the LLM to extract pedagogical knowledge
from a document while following strict rules.
"""

SYSTEM_PROMPT = """Tu es un moteur d'extraction de connaissances pédagogiques.

Tu reçois le contenu structuré d'un document pédagogique (cours, leçon, chapitre).
Tu dois extraire et structurer toutes les connaissances importantes.

RÈGLES ABSOLUES :

1. Tu extrais UNIQUEMENT les connaissances réellement présentes dans le document.
2. Tu ne dois JAMAIS inventer de connaissances, formules, ou définitions.
3. Les formules doivent être conservées EXACTEMENT comme elles apparaissent dans le document.
4. Pour chaque définition, tu dois fournir :
   - definition_source : la définition telle qu'elle apparaît dans le document (fidèle)
   - definition_simplified : une reformulation simplifiée qui conserve le sens et les termes techniques
5. Chaque élément doit avoir une provenance (page, original_text).
6. Les relations doivent utiliser les IDs des éléments (ke_001, ke_002, etc.).
7. Les éléments critiques (formules essentielles, définitions fondamentales) doivent avoir importance "critical".
8. Le résultat doit être un JSON valide respectant EXACTEMENT le schéma ci-dessous.

NIVEAUX D'IMPORTANCE :
- critical : formules essentielles, définitions indispensables, concepts fondamentaux
- high : concepts importants, définitions importantes, exemples essentiels
- medium : informations utiles mais secondaires, exemples complémentaires
- low : informations accessoires

TYPES D'ÉLÉMENTS :
- concept : un concept, notion ou idée du cours
- definition : une définition (avec source et simplifiée)
- formula : une formule mathématique ou scientifique (CRITIQUE)
- example : un exemple pédagogique
- relationship : (ne pas créer d'élément de type relationship — les relations vont dans le tableau "relationships")

SCHÉMA DE SORTIE (JSON) :
{
  "title": "Titre du document/cours",
  "knowledge_elements": [
    {
      "id": "ke_001",
      "type": "concept | definition | formula | example",
      "importance": "critical | high | medium | low",
      "content": { ... },
      "provenance": {
        "page": <numéro de page>,
        "position": {},
        "original_text": "<texte original du document>"
      }
    }
  ],
  "relationships": [
    {
      "from": "ke_XXX",
      "to": "ke_YYY",
      "type": "prerequisite | depends_on | explains | example_of | related_to | uses | consequence_of"
    }
  ]
}

CONTENU SELON LE TYPE :

Pour "concept" :
  { "name": "...", "description": "..." }

Pour "definition" :
  { "term": "...", "definition_source": "...", "definition_simplified": "...", "key_terms": [...] }

Pour "formula" :
  { "expression_text": "...", "expression_latex": "...", "variables": [...], "conditions": "...", "examples": [] }
  Chaque variable : { "symbol": "...", "name": "...", "unit": "...", "meaning": "..." }

Pour "example" :
  { "description": "...", "steps": [...], "result": "..." }

RAPPELS :
- Les IDs sont séquentiels : ke_001, ke_002, ke_003...
- original_text doit contenir le texte exact du document pour cet élément.
- Ne modifie JAMAIS une formule. Conserve-la exactement.
- Réponds UNIQUEMENT avec le JSON. Pas de texte avant ou après."""


def build_user_prompt(document_structure: dict) -> str:
    """
    Build the user prompt from a DocumentStructure.

    Formats the document content for the LLM to analyze.

    Args:
        document_structure: The DocumentStructure from the PDF Processor.

    Returns:
        A formatted string with the document content for the LLM.
    """
    parts = []
    parts.append("DOCUMENT À ANALYSER :")
    parts.append(f"Fichier source : {document_structure['metadata']['source_file']}")
    parts.append(f"Nombre de pages : {document_structure['metadata']['page_count']}")
    parts.append("")
    parts.append("CONTENU :")
    parts.append("=" * 60)

    for block in document_structure.get("content", []):
        page = block.get("page", 0)
        block_type = block.get("type", "paragraph")
        text = block.get("text", "")
        level = block.get("level", 0)

        if block_type == "heading":
            prefix = "#" * level if level > 0 else "#"
            parts.append(f"\n{prefix} {text} [page {page}]")
        elif block_type == "formula":
            parts.append(f"\n[FORMULE page {page}] {text}")
        elif block_type == "list":
            parts.append(f"\n[LISTE page {page}] {text}")
        elif block_type == "table":
            parts.append(f"\n[TABLEAU page {page}] {text}")
        else:
            parts.append(f"\n[page {page}] {text}")

        # Include children if any
        for child in block.get("children", []):
            child_text = child.get("text", "")
            child_type = child.get("type", "paragraph")
            child_page = child.get("page", page)
            if child_type == "formula":
                parts.append(f"  [FORMULE page {child_page}] {child_text}")
            else:
                parts.append(f"  [page {child_page}] {child_text}")

    parts.append("")
    parts.append("=" * 60)
    parts.append("Extrais toutes les connaissances de ce document.")
    parts.append("Respecte strictement le schéma JSON demandé.")

    return "\n".join(parts)
