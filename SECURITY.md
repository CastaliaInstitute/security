# Security policy

## Reporting a vulnerability

Please **do not** open a public issue for security-sensitive reports. Use GitHub [private security advisories](https://github.com/InquiryInstitute/security/security/advisories/new) for this repository once it exists on GitHub, or contact your org maintainers through an agreed private channel (e.g. org security email) if the repository is not yet created.

## Attack surface and controls (this repository)

| Area | Risk | Mitigation |
|------|------|------------|
| **Stored secrets** | High | No keys or tokens in-tree; `.gitignore` and [Gitleaks](.github/workflows/gitleaks.yml) reduce accidental commits. Enable **secret scanning** and **push protection** on GitHub. |
| **CI workflows** | Medium | Trivy, Scorecard, and GitHub-owned actions, plus a shell-installed **Gitleaks binary** (not the commercial gitleaks-action) with [Dependabot](.github/dependabot.yml) for action updates. Review before merging; prefer pinning to commit SHAs for the strongest supply-chain posture if the org policy requires it. |
| **Workflow `GITHUB_TOKEN`** | Low–medium | Workflows use minimal [permissions](https://docs.github.com/en/actions/reference/authentication-in-a-workflow#permissions-for-the-github_token) where set; forked PRs receive restricted `GITHUB_TOKEN` and cannot exfiltrate `secrets` from the base repo by default. |
| **SARIF uploads** | Low | Upload steps run in trusted repo context; results are for visibility in the Security / Code scanning UI. |
| **Scorecard** `publish_results` | Low | Publishes analysis to GitHub’s integration; ensure org policy allows this. |
| **Outdated dependencies in workflows** | Medium | Address via Dependabot PRs and org-wide rules. |

The [`inventory/`](inventory/) files are a **read-only** mirror of public GitHub API data (and private repos only to the extent the `ORG_INVENTORY_TOKEN` / workflow token can read them). They must not be hand-edited to add secrets. They do **not** by themselves show every DNS name or public endpoint—only what appears in repository names, descriptions, and homepage fields.

This list is not exhaustive. As you add languages, containers, or infrastructure-as-code, extend scanning (e.g. CodeQL, container scanning, OPA) and this document in the same change.

## Secure development

- Use short-lived, scoped tokens for any automation; store them in **GitHub Environments** or org secrets, not in the repo.
- After cloning, run `git log` and a local secret scan before adding sensitive material anywhere in your workflow.
