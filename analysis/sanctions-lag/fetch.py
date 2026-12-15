"""Download the US, UK and EU sanctions lists. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit  # noqa: E402

FILES = {
    "us.xml": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ENHANCED.XML",
    "uk.xml": "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.xml",
    # The token is a fixed public value printed on the Commission's own feed, not a credential.
    "eu.csv": "https://webgate.ec.europa.eu/fsd/fsf/public/files/csvFullSanctionsList_1_1/content?token=dG9rZW4tMjAxNw",
}

if __name__ == "__main__":
    plate_kit.fetch(HERE, FILES)
