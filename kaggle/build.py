"""Turn each kaggle/<name>/notebook.py into notebook.ipynb and kernel-metadata.json.

Run: python -I kaggle/build.py <kaggle-username> [--public]
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLES = {
    "sudan-violence-and-counts": "Sudan recorded violence and how death counts change",
    "displacement-from-sudan": "Displacement from Sudan 2015 to 2025",
    "solar-forecast-skill": "How much of a solar forecast is skill",
}


def cells(source):
    for kind, body in re.findall(r"(?ms)^# %%( \[markdown\])?\n(.*?)(?=^# %%|\Z)", source):
        body = body.strip("\n")
        if kind:
            body = "\n".join(line[2:] if line.startswith("# ") else line.lstrip("#") for line in body.split("\n"))
            yield {"cell_type": "markdown", "metadata": {}, "source": body.splitlines(True)}
        else:
            yield {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": body.splitlines(True)}


def main(user, public):
    for name, title in TITLES.items():
        folder = HERE / name
        notebook = {"cells": list(cells((folder / "notebook.py").read_text(encoding="utf-8"))), "nbformat": 4, "nbformat_minor": 4,
                    "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                 "language_info": {"name": "python"}}}
        meta = {"id": f"{user}/{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')}", "title": title, "code_file": "notebook.ipynb",
                "language": "python", "kernel_type": "notebook", "is_private": not public, "enable_gpu": False,
                "enable_internet": True, "dataset_sources": [], "competition_sources": [], "kernel_sources": []}
        (folder / "notebook.ipynb").write_text(json.dumps(notebook, indent=1) + "\n", encoding="utf-8", newline="\n")
        (folder / "kernel-metadata.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(meta["id"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "USERNAME", "--public" in sys.argv)
