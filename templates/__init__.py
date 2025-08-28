"""
PPT Generator Templates Module
This module contains default templates for the PowerPoint generator.
"""

import os
from pathlib import Path

# Get the directory of this file
TEMPLATES_DIR = Path(__file__).parent

# Define default template path
DEFAULT_TEMPLATE_PATH = TEMPLATES_DIR / "default_template.pptx"

__version__ = "1.0.0"
__author__ = "Anant Sathe"
__all__ = ['TEMPLATES_DIR', 'DEFAULT_TEMPLATE_PATH']