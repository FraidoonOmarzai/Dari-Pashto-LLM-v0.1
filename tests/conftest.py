import sys
from pathlib import Path

# Make the repository root importable (eval/, scripts/) without changing pyproject.toml.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
