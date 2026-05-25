import sys
from pathlib import Path

# Ensure the scripts directory is on sys.path so that validate_spec
# (and other sibling modules) can be imported without package qualification.
sys.path.insert(0, str(Path(__file__).parent))
