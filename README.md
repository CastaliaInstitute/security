# InquiryInstitute / security

Central place for **security automation** and **supply-chain checks** for the [InquiryInstitute](https://github.com/InquiryInstitute) organization. This repository contains no application credentials: only workflows, policy files, and documentation.

## GitHub setup

1. **Create the repository** under the `InquiryInstitute` org (e.g. `InquiryInstitute/security`) and push this directory as the default branch (recommended name: `main`).

2. **Enable** in repository **Settings** (org owners can also use the API):
   - **Dependency graph / Dependabot alerts** — required for [Dependency review](.github/workflows/dependency-review.yml). If the graph is off, enable **Dependabot alerts** (this turns on vulnerability data and the graph) or run:  
     `gh api -X PUT repos/InquiryInstitute/security/vulnerability-alerts` (with admin token).
   - **Actions** → *General* → *Actions permissions* → allow the workflows you need, and for forked PRs consider “Require approval for all outside collaborators” if the repo is public.
   - **Code security and analysis** → enable **Dependabot** alerts, **Dependabot security updates** (if desired), and **Secret scanning** (and **push protection** if available on your plan) for the org or repo.
   - **Code scanning** → ensure workflows are allowed to upload SARIF (OpenSSF Scorecard and Trivy do this on the default branch).

3. **Branch protection** (recommended) on `main` / `master`: require PR reviews, require status checks (Gitleaks, and others as you adopt them), restrict who can push.

4. **Organization defaults** (optional but strong): [organization-level security configurations](https://docs.github.com/en/enterprise-cloud@latest/code-security/code-scanning/setting-up-code-scanning-for-a-repository#about-code-scanning) and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) to enforce the same for all org repos.

## What runs in CI

| Workflow | Role |
|----------|------|
| [Gitleaks](.github/workflows/gitleaks.yml) | Installs the [open-source Gitleaks CLI](https://github.com/gitleaks/gitleaks) and scans full git history and the tree for accidental secrets. (The `gitleaks/gitleaks-action` wrapper is not used: it [requires a commercial license](https://github.com/gitleaks/gitleaks-action) for organization-owned repositories.) |
| [Dependency review](.github/workflows/dependency-review.yml) | On pull requests from branches in this repo, compares `base` and `head` and flags new vulnerable dependencies. |
| [OpenSSF Scorecard](.github/workflows/scorecard.yml) | Weekly and on push: repository security posture; uploads SARIF to the Security tab. |
| [Trivy](.github/workflows/trivy.yml) | Filesystem scan for misconfigurations and embedded secrets; SARIF upload on the default branch where applicable. |
| [Dependabot](.github/dependabot.yml) | Weekly grouped updates for GitHub Actions dependencies. |
| [Organization inventory](.github/workflows/org-inventory.yml) | Weekly: runs [`scripts/organization_inventory.py`](scripts/organization_inventory.py) and **commits** updates to [`inventory/`](inventory/) when the org snapshot changes (Gitleaks/Trivy/Scorecard skip `inventory/**`-only pushes). |

**Fork note:** Dependency review is limited for PRs that originate from forks; the workflow is skipped when the head repository is not this repository so runs do not fail for token-only limitations.

### Organization inventory token

The inventory job needs `gh` credentials that can list **all** org repositories. Configure an **organization secret** on `InquiryInstitute` named `ORG_INVENTORY_TOKEN` using a [fine-grained personal access token](https://github.com/settings/tokens) (or a classic PAT) with at least: **read** access to the organization and **metadata + contents (read-only)** for all org repositories the snapshot should include. If this secret is missing, the workflow falls back to `GITHUB_TOKEN`, which may return only a **subset** of private repositories. The token is used only in the `organization_inventory` workflow, not written into the repo.

## Local hygiene

- Do not commit anything matching [.gitignore](.gitignore). Treat `.env`, key files, and cloud `credentials` files as **never** committed.
- For findings from automation, fix the issue or, if a false positive, add a **documented, minimal** allowlist entry in [.gitleaks.toml](.gitleaks.toml) or [.trivyignore](.trivyignore) via a reviewed PR.

## Reporting vulnerabilities

See [SECURITY.md](SECURITY.md).
