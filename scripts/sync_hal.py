#!/usr/bin/env python3
"""
Synchronize publications from HAL into `_bibliography/papers.bib` for al-folio.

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
import sys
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
    "hal-03692599",  # PoP 2022 - Four-field Hamiltonian fluid closures
    "hal-02129399",  # PRL 2020 - Envelope-driven recollisions
}

# Optional links to open-source code repositories keyed by HAL ID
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
    req = urllib.request.Request(url, headers={"User-Agent": "cchandre.github.io-hal-sync/1.0"})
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
    if doc_type == "UNDEFINED" or et == "unpublished":
        return "Preprint"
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
        # Skip whitespace and commas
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
        # Verify the opening brace matches the closing brace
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
    """Clean whitespace and balance braces so jekyll-scholar/bibtex-ruby parses safely."""
    v = re.sub(r"\s+", " ", val).strip()
    # Escape bare unescaped % (which acts as BibTeX comment in some parsers)
    v = re.sub(r"(?<!\\)%", r"\\%", v)
    # Remove any unbalanced braces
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
    # Replace braces in abstracts so LaTeX filter doesn't misinterpret them
    t = t.replace("{", "(").replace("}", ")")
    t = re.sub(r"(?<!\\)%", r"\\%", t)
    return t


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


def build_papers_bib(raw_bib: str, meta_json: dict) -> tuple:
    docs_by_hal = {}
    for doc in meta_json.get("response", {}).get("docs", []):
        hid = doc.get("halId_s")
        if hid:
            docs_by_hal[hid] = doc

    parsed = parse_bibtex_entries(raw_bib)
    seen_keys = set()
    seen_hal_ids = set()
    records = []

    for entry_type, cite_key, raw_fields in parsed:
        hal_id = strip_outer_braces(raw_fields.get("hal_id", ""))
        if hal_id and hal_id in seen_hal_ids:
            continue
        if cite_key in seen_keys:
            continue

        # Normalize cite key to safe characters (letters, digits, _, -, :)
        safe_key = re.sub(r"[^A-Za-z0-9_:-]", "_", cite_key)
        while safe_key in seen_keys:
            safe_key += "_2"

        meta = docs_by_hal.get(hal_id, {})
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

        # Ensure year is present
        if "year" not in cleaned or not re.match(r"^\d{4}$", cleaned["year"]):
            yr = meta.get("producedDateY_i")
            if yr:
                cleaned["year"] = str(yr)

        # Ensure DOI from metadata if missing
        if "doi" not in cleaned and meta.get("doiId_s"):
            cleaned["doi"] = re.sub(r"^https?://(dx\.)?doi\.org/", "", meta["doiId_s"].strip())

        # HAL identifier for al-folio's native HAL button
        if hal_id:
            cleaned["hal"] = hal_id

        # arXiv identifier for al-folio's native arXiv button
        if meta.get("arxivId_s"):
            cleaned["arxiv"] = meta["arxivId_s"].strip()

        # PDF link from HAL if available
        if "pdf" not in cleaned and meta.get("fileMain_s"):
            cleaned["pdf"] = meta["fileMain_s"].strip()

        # Abstract from HAL metadata (prefer English abstract)
        abs_list = meta.get("en_abstract_s") or meta.get("abstract_s") or []
        if abs_list and isinstance(abs_list, list) and abs_list[0].strip():
            cleaned["abstract"] = clean_abstract(abs_list[0])

        # Abbreviation badge for _data/venues.yml
        abbr = map_abbr(cleaned.get("journal", ""), entry_type, meta.get("docType_s", ""))
        if abbr:
            cleaned["abbr"] = abbr

        # Expandable BibTeX button
        cleaned["bibtex_show"] = "true"

        # Selected publications for About page
        if hal_id in SELECTED_HAL_IDS:
            cleaned["selected"] = "true"

        # Associated open-source code repository
        if hal_id in CODE_BY_HAL_ID:
            cleaned["code"] = CODE_BY_HAL_ID[hal_id]

        # Skip entries missing a valid year or title
        if not cleaned.get("title") or not cleaned.get("year"):
            continue

        year_int = int(re.search(r"\d{4}", cleaned["year"]).group(0))
        seen_keys.add(safe_key)
        if hal_id:
            seen_hal_ids.add(hal_id)
        records.append((year_int, hal_id or safe_key, entry_type, safe_key, cleaned))

    # Sort descending by year, then by HAL ID descending
    records.sort(key=lambda r: (r[0], r[1]), reverse=True)

    header = (
        "---\n"
        "---\n\n"
        "% Auto-generated from HAL via scripts/sync_hal.py\n"
        "% Re-run `python3 scripts/sync_hal.py` to refresh publications.\n\n"
    )
    body = "\n\n".join(format_entry(et, ck, fl) for _, _, et, ck, fl in records) + "\n"
    return header + body, len(records)


def main():
    parser = argparse.ArgumentParser(description="Sync HAL publications into _bibliography/papers.bib")
    parser.add_argument("--idhal-only", action="store_true", help="Query only authIdHal_s:cristel-chandre")
    parser.add_argument("--from-local-dir", help="Read hal_full.bib and hal_full.json from a local directory")
    parser.add_argument(
        "--output",
        default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_bibliography", "papers.bib"),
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

    bib_out, count = build_papers_bib(raw_bib, meta_json)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(bib_out)
    print(f"Wrote {count} cleaned publications to {args.output}")


if __name__ == "__main__":
    main()
