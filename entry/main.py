#!/usr/bin/env python3
"""Entrypoint: render the Dec 4 2026 news-image broadsheet."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate_image import main

if __name__ == "__main__":
    main()
