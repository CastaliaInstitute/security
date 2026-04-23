# Organization inventory (generated)

Files in this directory are **machine- and human-readable snapshots** of the `InquiryInstitute` GitHub organization. They are updated by [`.github/workflows/org-inventory.yml`](../.github/workflows/org-inventory.yml) (weekly and on demand), which **commits to `main`**, or by running `python3 scripts/organization_inventory.py` locally with `gh` authenticated.

| File | Contents |
|------|----------|
| `github-repos.json` | Full `gh repo list --json` export plus `meta` (counts, timestamp). |
| `repositories.md` | Markdown table of all repositories (name, visibility, date, description). |
| `known-hosts.txt` | One hostname per line, sorted, from names/descriptions/homepages. |
| `known-hosts.md` | Same hostnames as a bullet list for quick reading. |

**Scope:** hostnames are **not** a complete external attack-surface or DNS enumeration—only what appears in GitHub metadata. For a full subdomain map, use your DNS provider, CT logs, or an approved discovery process.

**Token:** for a complete list of **private** repositories in CI, configure the organization secret `ORG_INVENTORY_TOKEN` (see [README](../README.md)). With only the default `GITHUB_TOKEN`, GitHub may return a **partial** list.
