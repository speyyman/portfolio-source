"""Check this analysis and the numbers on the page. Run after build.py: python -I check.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import afghan_check

afghan_check.run(HERE)
