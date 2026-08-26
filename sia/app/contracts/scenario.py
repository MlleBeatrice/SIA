"""
Data Contract: Scenario

This is the output of the Story Engine and the input of the Storyboard Engine.
It represents a narrative structure built from the KnowledgeBase.
"""

# Valid presentation forms for knowledge elements in scenes
VALID_PRESENTATION_FORMS = [
    "dialogue",
    "narration",
    "formula_display",
    "definition_display",
    "annotation",
    "visual",
]

# Valid emotions for character dialogues
VALID_EMOTIONS = [
    "neutral", "curious", "excited", "confused", "surprised",
    "confident", "thoughtful", "encouraging", "skeptical", "proud",
]
