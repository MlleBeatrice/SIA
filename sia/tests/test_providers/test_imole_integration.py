"""
Integration Tests for Imọlẹ Provider — REQUIRES REAL API KEY.

These tests make actual API calls and consume cauris.
DO NOT run automatically in CI/CD.

Usage:
    1. Set IMOLE_API_KEY in your .env file
    2. Run: python -m pytest tests/test_providers/test_imole_integration.py -v -s

Tests:
- test_text_generation: Basic text response
- test_structured_output: JSON structured response with validation
- test_image_generation: Manga-style illustration
- test_character_consistency: Multiple images of same character
"""

import sys
import os
import json
import time
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.config import load_env, get_imole_api_key, get_imole_text_model, get_imole_image_model
from app.providers.imole.client import ImoleClient
from app.providers.imole.llm_provider import ImoleLLMProvider
from app.providers.imole.image_provider import ImoleImageProvider
from app.providers.exceptions import ProviderConfigurationError

# Load env at test time
load_env()

# Skip all tests if API key is not configured
IMOLE_API_KEY = get_imole_api_key()
SKIP_REASON = (
    "IMOLE_API_KEY not configured. "
    "Set it in .env to run integration tests."
)

pytestmark = pytest.mark.skipif(not IMOLE_API_KEY, reason=SKIP_REASON)

# Output directory for test artifacts
OUTPUT_DIR = Path(__file__).parent.parent.parent / "data" / "output" / "test_imole"


def setup_module():
    """Create output directory for test artifacts."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def get_client() -> ImoleClient:
    """Create a configured ImoleClient."""
    return ImoleClient(api_key=IMOLE_API_KEY)


# ============================================================
# TEST: Text Generation (basic)
# ============================================================

class TestTextGeneration:
    """Test basic text generation with Imọlẹ."""

    def test_text_generation(self):
        """
        Verify that Imọlẹ can produce a coherent text response.
        A simple request to confirm the API is working.
        """
        client = get_client()
        model = get_imole_text_model()
        provider = ImoleLLMProvider(client=client, model=model)

        start = time.time()
        response = provider.generate(
            system_prompt="Réponds uniquement avec une phrase courte en français.",
            user_prompt="Confirme que cette API fonctionne correctement."
        )
        duration = time.time() - start

        print(f"\n{'='*50}")
        print("TEXT GENERATION TEST")
        print(f"{'='*50}")
        print(f"Model: {model}")
        print(f"Duration: {duration:.2f}s")
        print(f"Response: {response}")
        print(f"Response length: {len(response)} chars")
        print(f"{'='*50}")

        assert response, "Response should not be empty"
        assert len(response) > 5, "Response should be meaningful"

        # Save result
        result = {
            "test": "text_generation",
            "model": model,
            "duration_seconds": round(duration, 2),
            "response": response,
            "success": True,
        }
        with open(OUTPUT_DIR / "text_result.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)


# ============================================================
# TEST: Structured Output (JSON)
# ============================================================

class TestStructuredOutput:
    """Test structured JSON output for SIA's Knowledge Engine."""

    def test_structured_output(self):
        """
        Verify that Imọlẹ can produce valid structured JSON
        matching the format needed by SIA's Knowledge Engine.
        """
        client = get_client()
        model = get_imole_text_model()
        provider = ImoleLLMProvider(client=client, model=model)

        system_prompt = """Tu es un assistant qui extrait des connaissances pédagogiques.
Réponds UNIQUEMENT avec un JSON valide, sans texte avant ou après.
Le JSON doit avoir exactement cette structure :
{
  "knowledge_elements": [
    {
      "id": "ke_001",
      "type": "concept",
      "importance": "high",
      "content": {
        "name": "...",
        "description": "..."
      }
    },
    {
      "id": "ke_002",
      "type": "formula",
      "importance": "critical",
      "content": {
        "expression_text": "...",
        "expression_latex": "...",
        "variables": []
      }
    }
  ]
}"""

        user_prompt = """Extrais les connaissances de ce texte :
"La force est une interaction entre deux objets.
La deuxième loi de Newton s'exprime par la formule F = m × a,
où F est la force en Newton, m la masse en kg et a l'accélération en m/s²."
"""

        start = time.time()
        result = provider.structured_generate(system_prompt, user_prompt)
        duration = time.time() - start

        print(f"\n{'='*50}")
        print("STRUCTURED OUTPUT TEST")
        print(f"{'='*50}")
        print(f"Model: {model}")
        print(f"Duration: {duration:.2f}s")
        print(f"Response type: {type(result).__name__}")
        print(f"Response: {json.dumps(result, ensure_ascii=False, indent=2)}")
        print(f"{'='*50}")

        # Validate structure
        assert isinstance(result, dict), "Response should be a dictionary"
        assert "knowledge_elements" in result, "Should contain knowledge_elements"

        elements = result["knowledge_elements"]
        assert isinstance(elements, list), "knowledge_elements should be a list"
        assert len(elements) >= 1, "Should have at least 1 element"

        # Check element structure
        for elem in elements:
            assert "id" in elem, f"Element missing 'id': {elem}"
            assert "type" in elem, f"Element missing 'type': {elem}"
            assert "content" in elem, f"Element missing 'content': {elem}"
            assert elem["type"] in ["concept", "definition", "formula", "example"], \
                f"Invalid type: {elem['type']}"

        # Check if formula is present with correct fields
        formulas = [e for e in elements if e["type"] == "formula"]
        if formulas:
            f = formulas[0]
            assert "expression_text" in f["content"], "Formula missing expression_text"

        # Save result
        test_result = {
            "test": "structured_output",
            "model": model,
            "duration_seconds": round(duration, 2),
            "response": result,
            "valid_json": True,
            "valid_schema": True,
            "element_count": len(elements),
            "success": True,
        }
        with open(OUTPUT_DIR / "structured_result.json", "w", encoding="utf-8") as f:
            json.dump(test_result, f, ensure_ascii=False, indent=2)


# ============================================================
# TEST: Image Generation
# ============================================================

class TestImageGeneration:
    """Test image generation with Imọlẹ."""

    def test_image_generation(self):
        """
        Verify that Imọlẹ can produce a manga-style illustration.
        The prompt explicitly requests NO TEXT (as per SIA architecture).
        """
        client = get_client()
        model = get_imole_image_model()
        provider = ImoleImageProvider(client=client, model=model)

        prompt = (
            "Original educational manga character, young African student, "
            "standing in a classroom, expressive face, clean manga-inspired "
            "illustration, dynamic pose, colorful. "
            "NO TEXT, NO LETTERS, NO SPEECH BUBBLES, NO LOGOS, NO WATERMARKS."
        )

        start = time.time()
        result = provider.generate_image(
            prompt=prompt,
            width=1024,
            height=1024,
            style="retro_anime",
            seed=12345,
        )
        duration = time.time() - start

        print(f"\n{'='*50}")
        print("IMAGE GENERATION TEST")
        print(f"{'='*50}")
        print(f"Model: {model}")
        print(f"Workflow: retro_anime")
        print(f"Seed: 12345")
        print(f"Duration: {duration:.2f}s")
        print(f"Has image_url: {bool(result.get('image_url'))}")
        print(f"Has image_data: {bool(result.get('image_data'))}")
        print(f"{'='*50}")

        # Save the image if available
        has_image = result.get("image_data") or result.get("image_url")
        if has_image:
            output_path = OUTPUT_DIR / "test_manga_character.png"
            try:
                saved_path = provider.save_image(result, str(output_path))
                print(f"Image saved to: {saved_path}")
            except Exception as e:
                print(f"Could not save image: {e}")

        # Save metadata
        metadata = {
            "test": "image_generation",
            "model": model,
            "workflow": "retro_anime",
            "seed": 12345,
            "duration_seconds": round(duration, 2),
            "has_image": bool(has_image),
            "image_url": result.get("image_url", ""),
            "success": bool(has_image),
        }
        with open(OUTPUT_DIR / "image_result.json", "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        assert has_image, "Should produce an image (URL or data)"


# ============================================================
# TEST: Character Consistency
# ============================================================

class TestCharacterConsistency:
    """
    Test visual consistency of a character across multiple scenes.
    This measures Imọlẹ's ability to maintain character identity.
    """

    CHARACTER_DESCRIPTION = (
        "Original manga character: young African girl, age 16, "
        "short curly black hair with purple highlights, "
        "bright brown eyes, wearing a white school uniform with blue accents, "
        "round face, warm smile. Manga art style."
    )

    SCENES = [
        {
            "id": "scene_1",
            "prompt_suffix": "Standing at a blackboard, explaining, confident pose. Classroom background.",
            "filename": "character_scene_1.png",
        },
        {
            "id": "scene_2",
            "prompt_suffix": "Sitting at a desk, reading a book, concentrated expression. Library background.",
            "filename": "character_scene_2.png",
        },
        {
            "id": "scene_3",
            "prompt_suffix": "Running in a school hallway, excited expression, dynamic motion. School corridor background.",
            "filename": "character_scene_3.png",
        },
    ]

    def test_character_consistency(self):
        """
        Generate the same character in 3 different scenes.
        Compare visually for consistency.
        Uses the same seed to try to maintain consistency.
        """
        client = get_client()
        model = get_imole_image_model()
        provider = ImoleImageProvider(client=client, model=model)

        results = []
        base_seed = 42424

        print(f"\n{'='*50}")
        print("CHARACTER CONSISTENCY TEST")
        print(f"{'='*50}")
        print(f"Character: {self.CHARACTER_DESCRIPTION[:80]}...")
        print(f"Scenes: {len(self.SCENES)}")
        print(f"Base seed: {base_seed}")
        print(f"{'='*50}")

        for scene in self.SCENES:
            full_prompt = (
                f"{self.CHARACTER_DESCRIPTION} "
                f"{scene['prompt_suffix']} "
                "NO TEXT, NO LETTERS, NO SPEECH BUBBLES, NO LOGOS."
            )

            print(f"\nGenerating {scene['id']}...")
            start = time.time()

            try:
                result = provider.generate_image(
                    prompt=full_prompt,
                    width=1024,
                    height=1024,
                    style="retro_anime",
                    seed=base_seed,
                )
                duration = time.time() - start

                has_image = result.get("image_data") or result.get("image_url")
                print(f"  Duration: {duration:.2f}s")
                print(f"  Has image: {has_image}")

                if has_image:
                    output_path = OUTPUT_DIR / scene["filename"]
                    try:
                        provider.save_image(result, str(output_path))
                        print(f"  Saved: {output_path}")
                    except Exception as e:
                        print(f"  Save error: {e}")

                results.append({
                    "scene_id": scene["id"],
                    "duration_seconds": round(duration, 2),
                    "has_image": bool(has_image),
                    "seed": base_seed,
                    "success": bool(has_image),
                })

            except Exception as e:
                print(f"  ERROR: {e}")
                results.append({
                    "scene_id": scene["id"],
                    "error": str(e),
                    "success": False,
                })

        # Save consistency report
        report = {
            "test": "character_consistency",
            "model": model,
            "workflow": "retro_anime",
            "character_description": self.CHARACTER_DESCRIPTION,
            "base_seed": base_seed,
            "scenes": results,
            "notes": (
                "Visual consistency must be evaluated manually. "
                "Compare: face, hair, clothing, proportions, style."
            ),
        }
        with open(OUTPUT_DIR / "consistency_result.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"\n{'='*50}")
        print("Results saved. Evaluate consistency visually.")
        print(f"{'='*50}")

        # At least one scene should succeed
        successes = [r for r in results if r.get("success")]
        assert len(successes) >= 1, "At least one scene should generate successfully"


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
