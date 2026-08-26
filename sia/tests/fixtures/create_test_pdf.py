"""
Create a test PDF fixture for the PDF Processor tests.

This generates a small PDF containing:
- A title (heading level 1)
- Several concepts with headings (level 2)
- A definition
- Two formulas
- An example
- Relations between concepts (implicit in text structure)

Run this script once to create the fixture:
    python tests/fixtures/create_test_pdf.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def create_test_pdf():
    """Create a test PDF using PyMuPDF (fitz)."""
    import fitz

    output_path = Path(__file__).parent / "test_physics.pdf"

    doc = fitz.open()

    # --- PAGE 1: Introduction ---
    page1 = doc.new_page(width=595, height=842)  # A4

    # Title
    page1.insert_text(
        (50, 60), "Les Lois de Newton",
        fontsize=24, fontname="helv"
    )

    # Introduction paragraph
    page1.insert_text(
        (50, 110),
        "La mécanique newtonienne est le fondement de la physique classique.",
        fontsize=11, fontname="helv"
    )
    page1.insert_text(
        (50, 130),
        "Elle décrit le mouvement des objets soumis à des forces.",
        fontsize=11, fontname="helv"
    )

    # Section heading
    page1.insert_text(
        (50, 180), "Concept de Force",
        fontsize=16, fontname="helv"
    )

    # Definition
    page1.insert_text(
        (50, 220),
        "Une force est une interaction entre deux objets qui peut modifier",
        fontsize=11, fontname="helv"
    )
    page1.insert_text(
        (50, 240),
        "l'état de mouvement ou la forme d'un objet. Elle est caractérisée",
        fontsize=11, fontname="helv"
    )
    page1.insert_text(
        (50, 260),
        "par une direction, un sens et une intensité.",
        fontsize=11, fontname="helv"
    )

    # --- PAGE 2: Laws ---
    page2 = doc.new_page(width=595, height=842)

    page2.insert_text(
        (50, 60), "Première loi de Newton",
        fontsize=16, fontname="helv"
    )
    page2.insert_text(
        (50, 100),
        "Tout corps persévère dans son état de repos ou de mouvement",
        fontsize=11, fontname="helv"
    )
    page2.insert_text(
        (50, 120),
        "rectiligne uniforme, à moins qu'une force extérieure n'agisse sur lui.",
        fontsize=11, fontname="helv"
    )

    page2.insert_text(
        (50, 180), "Deuxième loi de Newton",
        fontsize=16, fontname="helv"
    )
    page2.insert_text(
        (50, 220),
        "L'accélération d'un objet est proportionnelle à la force nette",
        fontsize=11, fontname="helv"
    )
    page2.insert_text(
        (50, 240),
        "qui s'exerce sur lui et inversement proportionnelle à sa masse.",
        fontsize=11, fontname="helv"
    )

    # --- PAGE 3: Formulas ---
    page3 = doc.new_page(width=595, height=842)

    page3.insert_text(
        (50, 60), "Formules fondamentales",
        fontsize=16, fontname="helv"
    )

    # Formula 1
    page3.insert_text(
        (200, 120), "F = m × a",
        fontsize=14, fontname="helv"
    )
    page3.insert_text(
        (50, 160),
        "où F est la force en Newton (N), m est la masse en kilogramme (kg),",
        fontsize=11, fontname="helv"
    )
    page3.insert_text(
        (50, 180),
        "et a est l'accélération en mètre par seconde carrée (m/s²).",
        fontsize=11, fontname="helv"
    )

    # Section: Weight
    page3.insert_text(
        (50, 240), "Poids d'un objet",
        fontsize=16, fontname="helv"
    )
    page3.insert_text(
        (50, 280),
        "Le poids est la force d'attraction gravitationnelle exercée",
        fontsize=11, fontname="helv"
    )
    page3.insert_text(
        (50, 300),
        "par la Terre sur un objet.",
        fontsize=11, fontname="helv"
    )

    # Formula 2
    page3.insert_text(
        (200, 350), "P = m × g",
        fontsize=14, fontname="helv"
    )
    page3.insert_text(
        (50, 390),
        "où P est le poids en Newton (N), m la masse en kg,",
        fontsize=11, fontname="helv"
    )
    page3.insert_text(
        (50, 410),
        "et g l'intensité de la pesanteur (g ≈ 9,81 m/s² sur Terre).",
        fontsize=11, fontname="helv"
    )

    # --- PAGE 4: Example ---
    page4 = doc.new_page(width=595, height=842)

    page4.insert_text(
        (50, 60), "Exemple d'application",
        fontsize=16, fontname="helv"
    )
    page4.insert_text(
        (50, 100),
        "Un objet de masse m = 5 kg est posé sur une table.",
        fontsize=11, fontname="helv"
    )
    page4.insert_text(
        (50, 120),
        "Calculons son poids :",
        fontsize=11, fontname="helv"
    )
    page4.insert_text(
        (50, 150),
        "P = m × g = 5 × 9,81 = 49,05 N",
        fontsize=11, fontname="helv"
    )
    page4.insert_text(
        (50, 180),
        "L'objet exerce donc une force de 49,05 Newton sur la table.",
        fontsize=11, fontname="helv"
    )

    # Save
    doc.save(str(output_path))
    doc.close()

    print(f"Test PDF created: {output_path}")
    print(f"Pages: 4")
    print(f"Content: title, definitions, 2 formulas, example")
    return str(output_path)


if __name__ == "__main__":
    create_test_pdf()
