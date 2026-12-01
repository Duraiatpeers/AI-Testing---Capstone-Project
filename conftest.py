"""
What this does:
    Makes the project folder importable from the test file, so pytest can find
    warranty_app and your evaluation dataset.

How to run it:
    Not run directly. pytest picks it up automatically.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
