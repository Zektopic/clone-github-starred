# Security Policy

## Supported Versions

Security fixes are applied to the `main` branch of `Zektopic/clone-github-starred`.

| Version / Branch | Supported |
| --- | --- |
| `main` | Yes |

## Reporting a Vulnerability

If you discover a security vulnerability in this repository, please report it responsibly:

1. **Do not** open a public GitHub issue with exploit details or leaked credentials.
2. Use GitHub's **Private Vulnerability Reporting** ("Report a vulnerability" under the **Security** tab of `Zektopic/clone-github-starred`), or contact the repository maintainers privately via GitHub.
3. Include a clear description of the issue, steps to reproduce, and potential impact.

We aim to acknowledge vulnerability reports within 72 hours and provide a fix or mitigation guidance as quickly as possible.

## Operational Security Guidance

- Prefer passing your GitHub Personal Access Token via the `GITHUB_TOKEN` environment variable (or an untracked `.env` file) instead of `--token` on the command line so tokens are not recorded in shell history or visible in process listings.
- Grant only the minimum required token scopes (read-only access to public/starred repositories, or `repo` only when cloning private repositories).
- Never commit `.env` files, personal access tokens, or `--json-summary` artifacts containing sensitive paths.
