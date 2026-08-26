"""
Storyboard Engine — Transforms a Scenario into visual panel instructions.

The Storyboard Engine translates narrative scenes into structured
visual descriptions that the Image Engine and Manga Composer can consume.

It does NOT generate images or render text.
"""

from app.engines.storyboard_engine.engine import StoryboardEngine

__all__ = ["StoryboardEngine"]
