"""
Thin wrapper around top-level `db.py` so imports like `from app.db import ...`
work in both layouts.
"""

from db import *  # noqa: F401,F403

