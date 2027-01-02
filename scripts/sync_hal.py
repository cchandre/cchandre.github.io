#!/usr/bin/env python3
"""
Synchronize publications from HAL into `_bibliography/papers.bib` for al-folio,
merging curated manual entries (`_bibliography/manual_entries.bib`) and honors.

Usage:
    # Fetch directly from the HAL Search API:
    python3 scripts/sync_hal.py

    # Restrict strictly to deposits linked to IdHAL (authIdHal_s:cristel-chandre):
    python3 scripts/sync_hal.py --idhal-only

    # Regenerate from previously saved local HAL exports (hal_full.bib + hal_full.json):
    python3 scripts/sync_hal.py --from-local-dir /path/to/dir
"""

import argparse
import json
import os
import re
import urllib.parse
import urllib.request

DEFAULT_QUERY = (
    'authIdHal_s:cristel-chandre OR '
    'authFullName_s:"Cristel Chandre" OR '
    'authFullName_s:"C. Chandre" OR '
    'authFullName_s:"C Chandre"'
)
IDHAL_QUERY = "authIdHal_s:cristel-chandre"

HAL_API_BASE = "https://api.archives-ouvertes.fr/search/"

# Highlighted publications shown in the "Selected Publications" section on About page
SELECTED_HAL_IDS = {
    "hal-05465405",  # JMP 2026 - Hamiltonian hydrodynamic reductions of 1D Vlasov
    "hal-05339202",  # PRE 2026 - Extended phase-space symplectic integration
    "hal-04563732",  # Cell 2025 - Genetically encoded reporters of actin filament organization
    "hal-04632811",  # SoftwareX 2024 - QMol-grid
}

# Links to open-source code repositories keyed by HAL ID
CODE_BY_HAL_ID = {
    "hal-04563732": "https://github.com/cchandre/Polarimetry",
    "hal-03588456": "https://github.com/cchandre/Polarimetry",
    "hal-04704286": "https://github.com/cchandre/HamLorenz",
    "hal-04661388": "https://github.com/cchandre/KH",
    "hal-04194791": "https://github.com/cchandre/GC2D",
    "hal-03692599": "https://github.com/cchandre/Vlasov1D",
    "hal-03356676": "https://github.com/cchandre/ConfKAM",
    "hal-01860373": "https://github.com/cchandre/Guiding-Center",
}

# Paper honors / editorial highlights keyed by HAL ID -> (award_name, award_text)
HONORS_BY_HAL_ID = {
    "hal-04563732": (
        "Highlight",
        "Featured in CNRS Actualites; Fig. 5A Honorable Mention, 2026 Drosophila Image Award.",
    ),
    "hal-03588456": (
        "JCB Spotlight",
        "Featured as a Spotlight in the March 2023 issue of JCB, and selected in the Mechanobiology 2023 and Structural Biology 2023 collections.",
    ),
    "hal-03692599": (
        "Wolfram Staff Pick",
        "Accompanying Mathematica notebook featured in Wolfram Community Staff Picks and Publication Materials.",
    ),
    "hal-02006343": (
        "PRA Kaleidoscope",
        "Featured in the Kaleidoscope images of Physical Review A.",
    ),
    "hal-01735561": (
        "Physics Buzz",
        "Featured in APS Physics Buzz (2018).",
    ),
    "hal-01435251": (
        "PRA Kaleidoscope",
        "Featured in the Kaleidoscope images of Physical Review A.",
    ),
    "hal-01159293": (
        "PRA Kaleidoscope",
        "Featured in the Kaleidoscope images of Physical Review A.",
    ),
    "hal-01091713": (
        "Editors' Suggestion",
        "Selected as a Physical Review A Editors' Suggestion and featured in PRA Kaleidoscope images.",
    ),
    "hal-00877940": (
        "AMU Major Pub.",
        "Selected in Publications majeures 2014 of the College of Sciences, Aix-Marseille University.",
    ),
    "hal-00564601": (
        "Journal Cover",
        "Cover of Physics of Fluids Vol. 23 Issue 7; among the 20 most downloaded articles (July–August 2011).",
    ),
    "hal-00455495": (
        "CNRS Highlight",
        "Featured as Actualite Scientifique of INP-CNRS.",
    ),
    "hal-00089094": (
        "Physics World",
        "Featured in Physics World (2005).",
    ),
}

JOURNAL_ABBR_RULES = [
    ("physical review letters", "PRL"),
    ("physical review a", "PRA"),
    ("physical review e", "PRE"),
    ("physical review research", "PRR"),
    ("physics of plasmas", "PoP"),
    ("journal of mathematical physics", "JMP"),
    ("physica d", "Physica D"),
    ("communications in nonlinear science", "CNSNS"),
    ("annals of physics", "Ann. Phys."),
    ("journal of physics a", "JPA"),
    ("journal of physics b", "JPB"),
    ("plasma physics and controlled fusion", "PPCF"),
    ("journal of cell biology", "JCB"),
    ("siam journal on applied dynamical systems", "SIADS"),
    ("softwarex", "SoftwareX"),
    ("european physical journal d", "EPJD"),
    ("physics letters a", "PLA"),
    ("physics reports", "Phys. Rep."),
    ("journal of fluid mechanics", "JFM"),
    ("journal of plasma physics", "JPP"),
    ("journal of chemical physics", "JCP"),
    ("nonlinearity", "Nonlinearity"),
    ("nuclear fusion", "NF"),
    ("europhysics letters", "EPL"),
    ("epl", "EPL"),
    ("chaos", "Chaos"),
    ("cell", "Cell"),
]

DROP_FIELDS = {
    "hal_id",
    "hal_version",
    "swhid",
    "keywords",
    "url",
}

FIELD_ORDER = [
    "abbr",
    "bibtex_show",
    "selected",
    "award_name",
    "award",
    "title",
    "author",
    "editor",
    "journal",
    "booktitle",
    "publisher",
    "volume",
    "number",
    "pages",
    "year",
    "month",
    "doi",
    "arxiv",
    "hal",
    "pdf",
    "code",
    "note",
    "abstract",
]


def fetch_url(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "cchandre.github.io-hal-sync/1.1"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()


def map_abbr(journal: str, entry_type: str, doc_type: str) -> str:
    jl = (journal or "").lower().strip()
    if jl:
        for needle, abbr in JOURNAL_ABBR_RULES:
            if needle == "cell":
                if jl == "cell":
                    return abbr
            elif needle in jl:
                return abbr
    et = entry_type.lower()
    if doc_type in ("OUV", "COUV") or et in ("book", "incollection"):
        return "Book"
    if doc_type == "COMM" or et == "inproceedings":
        return "Proc."
    return ""


def parse_bibtex_entries(raw_bib: str):
    """Parse raw BibTeX text into a list of (entry_type, cite_key, fields_dict)."""
    entries = []
    i = 0
    n = len(raw_bib)
    while i < n:
        at = raw_bib.find("@", i)
        if at == -1:
            break
        m = re.match(r"@([a-zA-Z]+)\s*\{\s*([^,\s]+)\s*,", raw_bib[at:])
        if not m:
            i = at + 1
            continue
        entry_type = m.group(1).lower()
        cite_key = m.group(2).strip()
        pos = at + m.end()
        depth = 1
        start_body = pos
        while pos < n and depth > 0:
            ch = raw_bib[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            pos += 1
        body = raw_bib[start_body : pos - 1]
        fields = parse_fields(body)
        entries.append((entry_type, cite_key, fields))
        i = pos
    return entries


def parse_fields(body: str) -> dict:
    """Parse key = value pairs inside a BibTeX entry body."""
    fields = {}
    i = 0
    n = len(body)
    while i < n:
        while i < n and body[i] in " \t\r\n,":
            i += 1
        if i >= n:
            break
        eq = body.find("=", i)
        if eq == -1:
            break
        key = body[i:eq].strip().lower()
        i = eq + 1
        while i < n and body[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        if body[i] == "{":
            depth = 0
            start = i + 1
            while i < n:
                if body[i] == "{":
                    depth += 1
                elif body[i] == "}":
                    depth -= 1
                    if depth == 0:
                        val = body[start:i]
                        i += 1
                        break
                i += 1
            else:
                val = body[start:]
        elif body[i] == '"':
            i += 1
            start = i
            while i < n and body[i] != '"':
                if body[i] == "\\" and i + 1 < n:
                    i += 2
                else:
                    i += 1
            val = body[start:i]
            i += 1
        else:
            start = i
            while i < n and body[i] not in ",\r\n":
                i += 1
            val = body[start:i].strip()
        fields[key] = val.strip()
    return fields


def strip_outer_braces(val: str) -> str:
    v = val.strip()
    while len(v) >= 2 and v[0] == "{" and v[-1] == "}":
        depth = 0
        matched_end = True
        for idx, ch in enumerate(v):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and idx < len(v) - 1:
                    matched_end = False
                    break
        if matched_end and depth == 0:
            v = v[1:-1].strip()
        else:
            break
    return v


def sanitize_bibtex_value(val: str) -> str:
    v = re.sub(r"\s+", " ", val).strip()
    v = re.sub(r"(?<!\\)%", r"\\%", v)
    out = []
    depth = 0
    for ch in v:
        if ch == "{":
            depth += 1
            out.append(ch)
        elif ch == "}":
            if depth > 0:
                depth -= 1
                out.append(ch)
        else:
            out.append(ch)
    if depth > 0:
        out.append("}" * depth)
    return "".join(out)


def clean_abstract(text: str) -> str:
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    t = t.replace("{", "(").replace("}", ")")
    t = re.sub(r"(?<!\\)%", r"\\%", t)
    return t


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", title.lower())


def format_entry(entry_type: str, cite_key: str, fields: dict) -> str:
    lines = [f"@{entry_type}{{{cite_key},"]
    ordered_keys = [k for k in FIELD_ORDER if k in fields and fields[k]]
    extra_keys = [k for k in sorted(fields) if k not in FIELD_ORDER and fields[k]]
    all_keys = ordered_keys + extra_keys
    for idx, k in enumerate(all_keys):
        val = fields[k]
        comma = "," if idx < len(all_keys) - 1 else ""
        if k == "title":
            lines.append(f"  {k:<12} = {{{{{val}}}}}{comma}")
        else:
            lines.append(f"  {k:<12} = {{{val}}}{comma}")
    lines.append("}")
    return "\n".join(lines)


def build_papers_bib(raw_bib: str, meta_json: dict, manual_bib: str = "") -> tuple:
    docs_by_hal = {}
    for doc in meta_json.get("response", {}).get("docs", []):
        hid = doc.get("halId_s")
        if hid:
            docs_by_hal[hid] = doc

    parsed = parse_bibtex_entries(raw_bib)
    seen_keys = set()
    seen_hal_ids = set()
    seen_dois = set()
    seen_titles = set()
    records = []

    for entry_type, cite_key, raw_fields in parsed:
        hal_id = strip_outer_braces(raw_fields.get("hal_id", ""))
        if hal_id and hal_id in seen_hal_ids:
            continue
        if cite_key in seen_keys:
            continue

        safe_key = re.sub(r"[^A-Za-z0-9_:-]", "_", cite_key)
        while safe_key in seen_keys:
            safe_key += "_2"

        meta = docs_by_hal.get(hal_id, {})
        doc_type = (meta.get("docType_s") or "").upper()
        # Exclude preprints / unpublished working papers
        if entry_type == "unpublished" or doc_type in ("UNDEFINED", "PREPRINT"):
            continue
        cleaned = {}

        for k, v in raw_fields.items():
            if k in DROP_FIELDS:
                continue
            v_clean = sanitize_bibtex_value(strip_outer_braces(v))
            if not v_clean:
                continue
            if k == "doi":
                v_clean = re.sub(r"^https?://(dx\.)?doi\.org/", "", v_clean)
            if k == "pages":
                v_clean = re.sub(r"(?<!-)-(?!-)", "--", v_clean)
            cleaned[k] = v_clean

        if "year" not in cleaned or not re.match(r"^\d{4}$", cleaned["year"]):
            yr = meta.get("producedDateY_i")
            if yr:
                cleaned["year"] = str(yr)

        if "doi" not in cleaned and meta.get("doiId_s"):
            cleaned["doi"] = re.sub(r"^https?://(dx\.)?doi\.org/", "", meta["doiId_s"].strip())

        if hal_id:
            cleaned["hal"] = hal_id

        if meta.get("arxivId_s"):
            cleaned["arxiv"] = meta["arxivId_s"].strip()

        if "pdf" not in cleaned and meta.get("fileMain_s"):
            cleaned["pdf"] = meta["fileMain_s"].strip()

        abs_list = meta.get("en_abstract_s") or meta.get("abstract_s") or []
        if abs_list and isinstance(abs_list, list) and abs_list[0].strip():
            cleaned["abstract"] = clean_abstract(abs_list[0])

        abbr = map_abbr(cleaned.get("journal", ""), entry_type, meta.get("docType_s", ""))
        if abbr:
            cleaned["abbr"] = abbr

        cleaned["bibtex_show"] = "true"

        if hal_id in SELECTED_HAL_IDS:
            cleaned["selected"] = "true"

        if hal_id in CODE_BY_HAL_ID:
            cleaned["code"] = CODE_BY_HAL_ID[hal_id]

        if hal_id in HONORS_BY_HAL_ID:
            award_name, award_text = HONORS_BY_HAL_ID[hal_id]
            cleaned["award_name"] = award_name
            cleaned["award"] = award_text

        if not cleaned.get("title") or not cleaned.get("year"):
            continue

        year_int = int(re.search(r"\d{4}", cleaned["year"]).group(0))
        seen_keys.add(safe_key)
        if hal_id:
            seen_hal_ids.add(hal_id)
        if cleaned.get("doi"):
            seen_dois.add(cleaned["doi"].lower())
        seen_titles.add(norm_title(cleaned["title"]))
        records.append((year_int, hal_id or safe_key, entry_type, safe_key, cleaned))

    # Merge curated manual entries (skipping any already present on HAL by DOI or title)
    if manual_bib.strip():
        for entry_type, cite_key, raw_fields in parse_bibtex_entries(manual_bib):
            cleaned = {}
            for k, v in raw_fields.items():
                v_clean = sanitize_bibtex_value(strip_outer_braces(v))
                if not v_clean:
                    continue
                if k == "doi":
                    v_clean = re.sub(r"^https?://(dx\.)?doi\.org/", "", v_clean)
                cleaned[k] = v_clean
            if not cleaned.get("title") or not cleaned.get("year"):
                continue
            doi_l = cleaned.get("doi", "").lower()
            t_norm = norm_title(cleaned["title"])
            if (doi_l and doi_l in seen_dois) or (t_norm in seen_titles):
                continue
            safe_key = re.sub(r"[^A-Za-z0-9_:-]", "_", cite_key)
            while safe_key in seen_keys:
                safe_key += "_2"
            cleaned.setdefault("bibtex_show", "true")
            year_int = int(re.search(r"\d{4}", cleaned["year"]).group(0))
            seen_keys.add(safe_key)
            if doi_l:
                seen_dois.add(doi_l)
            seen_titles.add(t_norm)
            records.append((year_int, safe_key, entry_type, safe_key, cleaned))

    records.sort(key=lambda r: (r[0], r[1]), reverse=True)

    header = (
        "---\n"
        "---\n\n"
        "% Auto-generated from HAL + _bibliography/manual_entries.bib via scripts/sync_hal.py\n"
        "% Re-run `python3 scripts/sync_hal.py` to refresh publications.\n\n"
    )
    body = "\n\n".join(format_entry(et, ck, fl) for _, _, et, ck, fl in records) + "\n"
    return header + body, len(records)


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description="Sync HAL publications into _bibliography/papers.bib")
    parser.add_argument("--idhal-only", action="store_true", help="Query only authIdHal_s:cristel-chandre")
    parser.add_argument("--from-local-dir", help="Read hal_full.bib and hal_full.json from a local directory")
    parser.add_argument(
        "--manual-bib",
        default=os.path.join(repo_root, "_bibliography", "manual_entries.bib"),
        help="Optional curated BibTeX entries to merge (default: _bibliography/manual_entries.bib)",
    )
    parser.add_argument(
        "--output",
        default=os.path.join(repo_root, "_bibliography", "papers.bib"),
        help="Destination BibTeX path (default: _bibliography/papers.bib)",
    )
    args = parser.parse_args()

    if args.from_local_dir:
        with open(os.path.join(args.from_local_dir, "hal_full.bib"), encoding="utf-8") as f:
            raw_bib = f.read()
        with open(os.path.join(args.from_local_dir, "hal_full.json"), encoding="utf-8") as f:
            meta_json = json.load(f)
    else:
        query = IDHAL_QUERY if args.idhal_only else DEFAULT_QUERY
        encoded_q = urllib.parse.quote(query)
        bib_url = f"{HAL_API_BASE}?q={encoded_q}&wt=bibtex&rows=1000&sort=producedDate_tdate+desc"
        json_url = (
            f"{HAL_API_BASE}?q={encoded_q}&wt=json&rows=1000&sort=producedDate_tdate+desc"
            "&fl=halId_s,uri_s,doiId_s,arxivId_s,en_abstract_s,abstract_s,docType_s,producedDateY_i,journalTitle_s,fileMain_s"
        )
        print(f"Fetching BibTeX from HAL ({'IdHAL only' if args.idhal_only else 'IdHAL + author variants'})...")
        raw_bib = fetch_url(bib_url).decode("utf-8")
        print("Fetching JSON metadata from HAL...")
        meta_json = json.loads(fetch_url(json_url).decode("utf-8"))

    manual_bib = ""
    if args.manual_bib and os.path.exists(args.manual_bib):
        with open(args.manual_bib, encoding="utf-8") as f:
            manual_bib = f.read()

    bib_out, count = build_papers_bib(raw_bib, meta_json, manual_bib)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(bib_out)
    print(f"Wrote {count} cleaned publications to {args.output}")


if __name__ == "__main__":
    main()
