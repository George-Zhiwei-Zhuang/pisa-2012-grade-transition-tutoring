"""Rebuild a byte-verifiable study extract and construct the analysis sample."""

from contextlib import ExitStack
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXTRACT = ROOT / "data/processed/students.csv.gz"
SOURCES = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
SYSTEMS = {"QCN": "Shanghai", "TAP": "Chinese Taipei"}
REPLICATES = [f"W_FSTR{i}" for i in range(1, 81)]
WEIGHTS = ["W_FSTUWT", *REPLICATES]
IDENTIFIERS = ["CNT", "SCHOOLID", "STIDSTD"]
FIELDS = [*IDENTIFIERS, "ST03Q01", "ST03Q02", "ST01Q01", "QUESTID",
          "ST57Q04", "ST04Q01", "ESCS", *WEIGHTS]
NONRESPONSE = [9997, 9998, 9999]


def file_hash(path, *, decompressed=False):
    open_file = gzip.open if decompressed else open
    with open_file(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_official(path, spec):
    if path.stat().st_size != spec["bytes"] or file_hash(path) != spec["sha256"]:
        raise ValueError(f"{path.name} does not match the documented OECD release. "
                         "Check the source manifest or use an empty download directory.")


def fetch_official(raw_dir):
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for role, spec in SOURCES["sources"].items():
        path = raw_dir / spec["filename"]
        if path.exists():
            check_official(path, spec)
        else:
            with tempfile.TemporaryDirectory(dir=raw_dir) as tmpdir:
                partial = Path(tmpdir) / path.name
                request = Request(spec["url"], headers={"User-Agent": "PISA-2012-replication/1.0"})
                print(f"Downloading {path.name} from OECD", flush=True)
                with urlopen(request, timeout=180) as response, partial.open("wb") as out:
                    shutil.copyfileobj(response, out, length=1024 * 1024)
                check_official(partial, spec)
                partial.replace(path)
        paths[role] = path
    return paths


def field_slices(sas_path):
    layout = sas_path.read_text(encoding="latin-1")
    pattern = r"^[ \t]*(\w+)[ \t]+(\d+)[ \t]*-[ \t]*(\d+)[ \t]*$"
    positions = {name.upper(): slice(int(first) - 1, int(last))
                 for name, first, last in re.findall(pattern, layout, re.MULTILINE)}
    return [positions[name] for name in FIELDS]


def write_extract(paths, target):
    """Copy the selected source columns, preserving original codes and record order."""
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    positions = field_slices(paths["layout"])
    country_position = positions[FIELDS.index("CNT")]
    countries = {code.encode("ascii") for code in SYSTEMS}
    with ExitStack() as stack:
        archive = stack.enter_context(ZipFile(paths["students"]))
        rows = stack.enter_context(archive.open(SOURCES["student_member"]))
        dest = stack.enter_context(target.open("wb"))
        compressed = stack.enter_context(gzip.GzipFile(filename="", mode="wb", fileobj=dest,
                                                       compresslevel=6, mtime=0))
        stream = stack.enter_context(io.TextIOWrapper(compressed, encoding="ascii", newline=""))
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for row in rows:
            if row[country_position] in countries:
                writer.writerow([row[col].strip().decode("ascii") for col in positions])


def verify_extract(path):
    expected = (ROOT / "verification/extract_sha256.txt").read_text().split()[0]
    actual = file_hash(path, decompressed=True)
    if actual != expected:
        raise ValueError("Study extract checksum differs from the released CSV content.")
    return actual


def rebuild_extract(raw_dir):
    official = fetch_official(raw_dir)
    EXTRACT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=EXTRACT.parent) as tmpdir:
        candidate = Path(tmpdir) / EXTRACT.name
        write_extract(official, candidate)
        verify_extract(candidate)
        candidate.replace(EXTRACT)


def read_extract(path=EXTRACT):
    df = pd.read_csv(path, dtype={name: "string" for name in IDENTIFIERS})
    if df.columns.to_list() != FIELDS:
        raise ValueError("Source fields differ from the documented layout.")
    if df[IDENTIFIERS].isna().any().any() or df.duplicated(IDENTIFIERS).any():
        raise ValueError("Missing or duplicated public-use student identifier.")
    if set(df.CNT.unique()) != set(SYSTEMS) or not df.ST03Q02.eq(1996).all():
        raise ValueError("Unexpected geography or birth cohort.")
    weights = df[WEIGHTS].to_numpy(dtype=float)
    if (not np.isfinite(weights).all() or (weights < 0).any()
            or (df.W_FSTUWT <= 0).any()):
        raise ValueError("A survey weight is missing, non-finite or outside its range.")
    # Form B did not contain ST57Q04 in these two systems.
    if not df.loc[df.QUESTID.eq(2), "ST57Q04"].eq(9997).all():
        raise ValueError("Unexpected questionnaire routing for form B.")
    df["month"] = df.ST03Q01.where(df.ST03Q01.between(1, 12))
    df["upper"] = df.ST01Q01.ge(10).where(df.ST01Q01.between(7, 12)).astype(float)
    df["hours"] = df.ST57Q04.mask(df.ST57Q04.isin(NONRESPONSE))
    if (df.hours.dropna() < 0).any():
        raise ValueError("Negative weekly tutoring hours.")
    df["participation"] = df.hours.gt(0).where(df.hours.notna()).astype(float)
    df["female"] = df.ST04Q01.eq(1).where(df.ST04Q01.isin([1, 2])).astype(float)
    df["escs"] = df.ESCS.mask(df.ESCS.isin(NONRESPONSE))
    return df
