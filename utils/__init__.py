"""
PPT Generator Utilities Module
This module contains utility functions for processing PowerPoint presentations, text, and LLM interactions.
"""

from .pptx_processor import process_pptx_template, create_presentation, choose_layout
from .text_processor import split_text_into_slides, is_markdown, process_markdown_text, process_plain_text
from .llm_handler import generate_slide_content, generate_with_anthropic, generate_with_openai, generate_with_gemini

__version__ = "1.0.0"
__author__ = "Anant Sathe"
__all__ = [
    'process_pptx_template',
    'create_presentation',
    'choose_layout',
    'split_text_into_slides',
    'is_markdown',
    'process_markdown_text',
    'process_plain_text',
    'generate_slide_content',
    'generate_with_anthropic',
    'generate_with_openai',
    'generate_with_gemini'
]