#!/usr/bin/env python3
"""
Refresh inventory/*.json and companion markdown from `gh repo list` for a GitHub org.
Requires: `gh` in PATH, authenticated (GH_TOKEN or `gh auth login`).

To list *all* org repositories (including private), the token must have
organization repository read. The default GITHUB_TOKEN in Actions is often
limited; set the organization secret ORG_INVENTORY_TOKEN to a fine-grained PAT
with "Contents: Read" on the org (or "Metadata" + repo read as appropriate) for
a full export.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "inventory"
ORG = os.environ.get("GITHUB_ORG", "InquiryInstitute")

# Hostnames in repo names, descriptions, or that we care about
FQDN = re.compile(
    r"\b([a-z0-9][-a-z0-9.]*"
    r"\.(?:inquiry\.institute|castalia\.institute|castalia\.foundation))\b",
    re.IGNORECASE,
)
# Any http(s) URL in description — keep host if it looks org-relevant
URL_IN_TEXT = re.compile(r"https?://([^/\s\"'<>#]+)", re.IGNORECASE)


def sh(args: list[str], *, check: bool = True) -> str:
    r = subprocess.run(
        args,
        cwd=ROOT,
        text=True,
        check=check,
        capture_output=True,
    )
    if check and r.returncode != 0:
        print(r.stderr, file=sys.stderr)
    return r.stdout


def _add_host(bucket: set[str], raw: str) -> None:
    h = raw.strip().lower()
    h = h.rstrip("/.:")
    h = h.split("@", 1)[-1]
    h = h.split(":", 1)[0]  # drop :port
    if h.startswith("www."):
        h = h[4:]
    if len(h) < 4 or re.search(r"[^\w.%-]", h):
        return
    if "." not in h:
        return
    bucket.add(h)


def collect_hosts(repos: list[dict]) -> list[str]:
    out: set[str] = set()
    for r in repos:
        name = r.get("name") or ""
        desc = r.get("description") or ""
        home = r.get("homepageUrl")
        for blob in (name, desc):
            for m in FQDN.finditer(blob):
                _add_host(out, m.group(1))
        if home:
            try:
                n = urlparse(home).netloc
                if n:
                    _add_host(out, n)
            except (OSError, ValueError, AttributeError):
                pass
        for m in URL_IN_TEXT.finditer(desc or ""):
            g = m.group(1)
            if g and (
                "inquiry" in g
                or "castalia" in g
                or g.endswith("github.io")
                or g.endswith("fly.io")
                or g.endswith("thirdroom.io")
            ):
                _add_host(out, g)
    return sorted(out, key=str.lower)


def _previous_count(OUT: Path) -> int | None:
    p = OUT / "github-repos.json"
    if not p.is_file():
        return None
    try:
        prior = json.loads(p.read_text(encoding="utf-8"))
        m = prior.get("meta") or {}
        c = m.get("count")
        if isinstance(c, int) and c > 0:
            return c
    except (json.JSONDecodeError, OSError):
        return None
    return None


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    prev = _previous_count(OUT)
    raw = sh(
        [
            "gh",
            "repo",
            "list",
            ORG,
            "--limit",
            "1000",
            "--json",
            "name,visibility,description,url,homepageUrl,isArchived,updatedAt,pushedAt",
        ]
    )
    repos: list[dict] = json.loads(raw)
    repos.sort(key=lambda r: (r.get("name") or "").lower())
    n = len(repos)
    if prev is not None and n < prev:
        print(
            f"Refusing to write inventory: {n} repos is fewer than the previous {prev}. "
            "The GitHub token likely cannot see all org repositories. "
            "Set the organization secret ORG_INVENTORY_TOKEN to a PAT with org repo read, "
            "or run with `gh auth` locally.",
            file=sys.stderr,
        )
        return 1

    meta = {
        "organization": ORG,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "count": len(repos),
        "byVisibility": {
            "PUBLIC": sum(1 for r in repos if r.get("visibility") == "PUBLIC"),
            "PRIVATE": sum(1 for r in repos if r.get("visibility") == "PRIVATE"),
        },
        "archived": sum(1 for r in repos if r.get("isArchived")),
    }
    snapshot = {
        "meta": meta,
        "repositories": repos,
    }
    (OUT / "github-repos.json").write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    hosts = collect_hosts(repos)
    (OUT / "known-hosts.txt").write_text("\n".join(hosts) + ("\n" if hosts else ""), encoding="utf-8")
    lines = [
        f"# {ORG} — repository list",
        "",
        f"Generated: `{meta['generatedAt']}` · **{meta['count']}** repositories —",
        f" public **{meta['byVisibility']['PUBLIC']}**, private **{meta['byVisibility']['PRIVATE']}**.",
        "",
        "| Name | Visibility | Updated | Description |",
        "|------|------------|---------|-------------|",
    ]
    for r in repos:
        d = (r.get("description") or "").replace("|", "\\|").replace("\n", " ")
        if len(d) > 120:
            d = d[:117] + "…"
        lines.append(
            f"| {r.get('name', '')!s} | {r.get('visibility', '')!s} | "
            f"{(r.get('updatedAt') or '')[:10]!s} | {d} |"
        )
    (OUT / "repositories.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    hostlines = [
        f"# Hostnames (from org metadata only)",
        "",
        f"**{len(hosts)}** values derived from repository names, descriptions, and `homepage` fields.",
        "This is *not* a full DNS or certificate-transparency export.",
        "",
    ]
    hostlines.extend(f"- `{h}`" for h in hosts)
    (OUT / "known-hosts.md").write_text("\n".join(hostlines) + "\n", encoding="utf-8")
    print(f"OK: {len(repos)} repos, {len(hosts)} host rows → {OUT}/", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
