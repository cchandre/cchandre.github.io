#!/usr/bin/env python3
"""
Synchronize public GitHub repositories for `cchandre` into `_data/software.yml`.

Usage:
    # Fetch directly from the GitHub REST API (uses GITHUB_TOKEN if set):
    python3 scripts/sync_github_repos.py

    # Regenerate from a local JSON file exported from the GitHub API:
    python3 scripts/sync_github_repos.py --from-local-json /path/to/github_repos.json
"""

import argparse
import json
import os
import urllib.request

GITHUB_USER = "cchandre"
GITHUB_API_URL = f"https://api.github.com/users/{GITHUB_USER}/repos?per_page=100&sort=pushed"

EXCLUDED_REPOS = {
    "cchandre.github.io",
}

# Featured repositories (in display order) with curated display metadata & logos
FEATURED_REPO_OVERRIDES = {
    "pyhamsys": {
        "title": "pyHamSys",
        "logo": "/assets/img/software/pyhamsys.svg",
        "description": "Python library for modeling, analyzing, and simulating Hamiltonian systems with high-order symplectic-split integrators.",
        "language": "Python",
        "extra_links": [
            {"label": "PyPI", "url": "https://pypi.org/project/pyhamsys/"},
        ],
    },
    "Polarimetry": {
        "title": "PyPOLAR",
        "logo": "/assets/img/logo_pypolar.png",
        "description": "Desktop application for polarization-resolved microscopy (1PF, 2PF, SHG, CARS, SRS, 4POLAR 3D) measuring molecular orientation and order.",
        "language": "Python",
        "extra_links": [
            {"label": "Website", "url": "https://www.fresnel.fr/polarimetry/"},
        ],
    },
}

# Featured non-GitHub packages preserved on every sync
EXTRA_FEATURED = [
    {
        "title": "QMol-grid",
        "url": "https://doi.org/10.1016/j.softx.2024.101968",
        "logo": "/assets/img/software/qmol_grid.svg",
        "description": "Object-oriented MATLAB package (with F. Mauger) for 1D quantum-mechanical TDSE and TDDFT simulations in atomic and molecular systems.",
        "language": "MATLAB",
        "stars": 0,
        "link_label": "SoftwareX 2024",
        "extra_links": [],
    },
]

# Custom logos & clean language overrides for non-featured GitHub repositories
REPO_LOGOS = {
    "Notebook-Article": "/assets/img/software/notebook_article.svg",
    "Vlasov1D": "/assets/img/software/vlasov1d.svg",
    "Guiding-Center": "/assets/img/software/guiding_center.svg",
    "GC2D": "/assets/img/software/gc2d.svg",
    "HamLorenz": "/assets/img/software/hamlorenz.svg",
    "KH": "/assets/img/software/kh.svg",
    "ConfKAM": "/assets/img/software/confkam.svg",
    "VM15D": "/assets/img/software/vm15d.svg",
    "Quasiperiodic_Frenkel-Kontorova": "/assets/img/software/frenkel_kontorova.svg",
    "OCDM": "/assets/img/software/ocdm.svg",
    "RG": "/assets/img/software/rg.svg",
    "PolarimetryContour": "/assets/img/software/polarimetry_contour.svg",
}

REPO_LANGUAGE_OVERRIDES = {
    "Vlasov1D": "Wolfram / Python",
    "KH": "Python / MATLAB",
    "PolarimetryContour": "MATLAB",
    "Notebook-Article": "Jupyter",
}

DEFAULT_LOGO = "/assets/img/software/default.svg"


def fetch_github_repos() -> list:
    headers = {
        "User-Agent": "cchandre.github.io-repo-sync/1.0",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(GITHUB_API_URL, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def yaml_str(val: str) -> str:
    return json.dumps(str(val), ensure_ascii=False)


def dump_software_yaml(featured: list, repositories: list) -> str:
    lines = [
        "# Auto-generated from GitHub API via scripts/sync_github_repos.py",
        "# Re-run `python3 scripts/sync_github_repos.py` to refresh.",
        "",
        "featured:",
    ]

    def emit_items(items):
        for item in items:
            lines.append(f"  - title: {yaml_str(item['title'])}")
            lines.append(f"    url: {yaml_str(item['url'])}")
            lines.append(f"    logo: {yaml_str(item['logo'])}")
            lines.append(f"    description: {yaml_str(item['description'])}")
            lines.append(f"    language: {yaml_str(item['language'])}")
            lines.append(f"    stars: {int(item.get('stars', 0))}")
            lines.append(f"    link_label: {yaml_str(item.get('link_label', 'GitHub'))}")
            extras = item.get("extra_links") or []
            if extras:
                lines.append("    extra_links:")
                for ex in extras:
                    lines.append(f"      - label: {yaml_str(ex['label'])}")
                    lines.append(f"        url: {yaml_str(ex['url'])}")
            else:
                lines.append("    extra_links: []")

    emit_items(featured)
    lines.append("")
    lines.append("repositories:")
    emit_items(repositories)
    lines.append("")
    return "\n".join(lines)


def build_software_data(raw_repos: list) -> tuple:
    repos_by_name = {
        r["name"]: r
        for r in raw_repos
        if not r.get("private") and not r.get("fork") and not r.get("archived") and r["name"] not in EXCLUDED_REPOS
    }

    featured = []
    for repo_name, ov in FEATURED_REPO_OVERRIDES.items():
        r = repos_by_name.pop(repo_name, None)
        if not r:
            continue
        featured.append(
            {
                "title": ov.get("title", r["name"]),
                "url": r["html_url"],
                "logo": ov.get("logo", DEFAULT_LOGO),
                "description": ov.get("description") or r.get("description") or "Scientific software repository.",
                "language": ov.get("language") or r.get("language") or "Code",
                "stars": r.get("stargazers_count", 0),
                "link_label": "GitHub",
                "extra_links": ov.get("extra_links", []),
            }
        )
    featured.extend(EXTRA_FEATURED)

    # Sort remaining repos by pushed_at descending (most recently active first)
    remaining = sorted(
        repos_by_name.values(),
        key=lambda r: (r.get("pushed_at") or "", r.get("stargazers_count", 0)),
        reverse=True,
    )

    repositories = []
    for r in remaining:
        name = r["name"]
        extras = []
        hp = (r.get("homepage") or "").strip()
        if hp and hp.startswith("http"):
            extras.append({"label": "Website", "url": hp})
        repositories.append(
            {
                "title": name,
                "url": r["html_url"],
                "logo": REPO_LOGOS.get(name, DEFAULT_LOGO),
                "description": (r.get("description") or "Research code repository.").strip(),
                "language": REPO_LANGUAGE_OVERRIDES.get(name) or r.get("language") or "Code",
                "stars": r.get("stargazers_count", 0),
                "link_label": "GitHub",
                "extra_links": extras,
            }
        )

    return featured, repositories


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description="Sync public GitHub repositories into _data/software.yml")
    parser.add_argument("--from-local-json", help="Read GitHub API JSON from a local file")
    parser.add_argument(
        "--output",
        default=os.path.join(repo_root, "_data", "software.yml"),
        help="Destination YAML path (default: _data/software.yml)",
    )
    args = parser.parse_args()

    if args.from_local_json:
        with open(args.from_local_json, encoding="utf-8") as f:
            raw_repos = json.load(f)
    else:
        print(f"Fetching public repositories for {GITHUB_USER} from GitHub...")
        raw_repos = fetch_github_repos()

    featured, repositories = build_software_data(raw_repos)
    out_yaml = dump_software_yaml(featured, repositories)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(out_yaml)
    print(f"Wrote {len(featured)} featured packages and {len(repositories)} repositories to {args.output}")


if __name__ == "__main__":
    main()
