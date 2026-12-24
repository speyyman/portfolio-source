"""Download this page's inputs into raw/. Run: python -I fetch.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit

FILES = {
    "fts_requirements_funding_afg.csv":
        "https://data.humdata.org/dataset/6a60da4e-253f-474f-8683-7c9ed9a20bf9/resource/96cc8cda-120f-483a-a7ce-5f89af4d99ee/download/fts_requirements_funding_afg.csv",
    "ipc_afg_national_long.csv":
        "https://data.humdata.org/dataset/c49d7959-1c24-4ef6-a975-12428461f292/resource/34d93f17-96db-40a8-a490-ec97990d9d45/download/ipc_afg_national_long.csv",
    "ipc_afg_area_long.csv":
        "https://data.humdata.org/dataset/c49d7959-1c24-4ef6-a975-12428461f292/resource/d54e6696-0280-49b4-b839-5e8399bc4651/download/ipc_afg_area_long.csv",
    "fts_plan_1502_year.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1502&groupby=year",
    "fts_plan_645_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=645&groupby=organization",
    "fts_plan_672_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=672&groupby=organization",
    "fts_plan_929_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=929&groupby=organization",
    "fts_plan_1031_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1031&groupby=organization",
    "fts_plan_1057_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1057&groupby=organization",
    "fts_plan_1100_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1100&groupby=organization",
    "fts_plan_1117_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1117&groupby=organization",
    "fts_plan_1185_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1185&groupby=organization",
    "fts_plan_1263_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1263&groupby=organization",
    "fts_plan_1502_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1502&groupby=organization",
    "fts_plan_1703_organization.json":
        "https://api.hpc.tools/v1/public/fts/flow?planId=1703&groupby=organization",
}

plate_kit.fetch(HERE, FILES)
