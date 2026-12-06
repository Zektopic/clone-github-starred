# Zektopic SaaS Product Plan & Strategic Roadmap

> **Addresses:** `Zektopic/clone-github-starred#5`, `Zektopic/clone-github-starred#6`, `Zektopic/clone-github-starred#7`  
> **Primary Product:** **ZekMirror** (Managed GitHub & GitLab Archive, Starred-Graph Mirror & Posture Platform)  
> **Portfolio Thesis:** Open-core sovereignty-first developer, edge-AI, and infrastructure software under **Zektopic**.

---

## Executive Motive & Open-Core Thesis ("The Motive Forward")

Zektopic builds practical, hardware- and sovereignty-aware open-source systems—ranging from repository archival (`clone-github-starred` / `github-mirror-daemon`), native edge NVR clients (`frigate-android`, `RSTP-CCTV-App`), Kubernetes FinOps agents (`kubesage`), to accessibility hardware/software (`zekals-containerized`, `zekals-android`).

**Why move forward into SaaS products:**
1. **Sustainable OSS Engineering:** Open-source libraries earn trust and adoption; managed multi-tenant cloud services and compliance tooling fund ongoing maintenance, security audits, and hardware testing without enclosing the core source code.
2. **Zero-Ops Operational Value:** Self-hosting a mirror daemon, backup storage lifecycle, encrypted mobile alert relay, or continuous Kubernetes right-sizing loop requires credentials management, retry queues, alert routing, and observability. Teams happily pay to outsource that operational burden while keeping portable open formats.
3. **No Vendor Lock-In Guarantee:** Every Zektopic SaaS tier pairs with open CLI tools (`github_clone.py`), open formats (standard Git bare repos, Git bundles, SARIF/JSON reports), and self-hosted Docker/Forgejo deployment paths so users never lose control of their code or data.

---

## Market Analysis

### Target Customer Segments

| Segment | Core Pain Point | Willingness to Pay | Entry Motion |
|---|---|---|---|
| **Power Indie Developers & Researchers** | Starred repositories get deleted, force-pushed, or privatized; discovering previously starred tools offline is painful | \$7–\$12 / mo | Open-source `clone-github-starred` CLI & GitHub Action |
| **Startups & Engineering SMBs (10–150 devs)** | SOC 2 / ISO 27001 controls require verifiable off-GitHub code + release artifact disaster recovery | \$49–\$149 / mo | 1-click GitHub App onboarding + encrypted R2/S3 mirror |
| **Consultancies, Universities & Public Agencies** | Air-gapped or sovereign archival of org repos + starred dependency trees + self-hosted Forgejo mirrors | \$399+ / mo or annual license | Self-hosted container image / BYOC bucket integration |

### Competitive Landscape & Zektopic's Wedge

| Solution | Strengths | Gaps Zektopic Exploits |
|---|---|---|
| **SaaS Git Backup Vendors (e.g., Rewind/BackHub)** | Turnkey org backups | Expensive per-seat/per-repo tiers; no starred-graph archival; opaque proprietary snapshots |
| **DIY Cron Scripts (`github-clone`, Gitea mirrors)** | Free, transparent | Brittle rate-limit handling, no SHA-256 bundle verification, no drift alerting, no point-in-time UI |
| **ZekMirror (Zektopic)** | **Open-core Python/Go engine + portable Git bundles** | **Starred + org coverage, incremental fast-forward/bundle snapshots, CVE/secret audit hooks, BYO R2/S3 or managed storage** |

### Target Unit Economics (12-Month Horizon)
- **Cloud Storage & Transfer Cost:** Cloudflare R2 zero-egress object storage (~ \$0.015/GiB-month) + compressed incremental Git bundles keeps COGS under **\$1.20/user/month** at the Pro tier (~50 GiB deduplicated storage), targeting **>80% gross margin**.
- **Break-Even Milestone:** ~65 paying Team workspaces or ~400 Pro accounts covers cloud control-plane hosting, CI infrastructure, and part-time maintainer support.

---

## Product

### Flagship SaaS Product: **ZekMirror**
Evolving directly from `Zektopic/clone-github-starred`:

1. **Core Capabilities (v1.0 MVP):**
   - **Starred & Org Synchronization:** Automated scheduled and webhook-triggered backups of GitHub user starred repos, organization repositories, branches, tags, wikis, and release metadata.
   - **Incremental Sync & Verification:** Fast-forward updates (`--update` semantics in OSS CLI) paired with content-addressable Git bundle snapshots and `git fsck` integrity checks in SaaS.
   - **BYO Storage & Sovereign Export:** Stream encrypted bundles to Cloudflare R2, AWS S3, Backblaze B2, or push mirrors directly into customer-owned **Forgejo** / Gitea instances.
   - **Actionable Telemetry:** Machine-readable run manifests (`--json-summary`), tombstoned-upstream detection (alerts when a starred repo is archived, renamed, or deleted), and restore drills.
2. **Zektopic Suite Expansion (Months 6–18):**
   - **ZekOps FinOps (`kubesage`):** Managed Kubernetes cost & right-sizing control plane reusing the same Stripe/GitHub App auth & telemetry pipeline.
   - **ZekNVR Cloud Relay (`frigate-android` / `RSTP-CCTV-App`):** Optional end-to-end-encrypted WebSocket/WireGuard relay and push gateway for self-hosted NVR tablets and cameras without port-forwarding.

### Packaging & Pricing Tiers

| Tier | Price | Limits & Included Features |
|---|---|---|
| **OSS CLI (`clone-github-starred`)** | **Free (MIT)** | Unlimited local `--starred` / `--org` cloning, `--update`, `--dry-run`, `--json-summary`, GitHub API rate-limit backoff |
| **ZekMirror Pro** | **\$9 / mo** | Managed daily sync of up to 500 starred/personal repos, deletion/archive alerts, 30-day bundle retention, 50 GiB managed R2 storage |
| **ZekMirror Team** | **\$49 / mo** (10 seats) | Hourly webhook-driven org + dependency star sync, BYO S3/R2 KMS encryption, 365-day point-in-time restore, JSON compliance audit export |
| **ZekMirror Enterprise / Self-Hosted** | **\$299 / mo** | Air-gapped Docker/Helm appliance, SSO/SAML, custom retention SLAs, Forgejo active-active mirroring, dedicated support SLA |

### Delivery Milestones
- **Days 1–30 (OSS Foundation — Now):** Upgrade `github_clone.py` (`GITHUB_TOKEN` env support, `--update`, `--dry-run`, `--json-summary`), comprehensive unit test suite, `workflow_dispatch` CI, and complete product blueprint.
- **Days 31–60 (ZekMirror Alpha):** GitHub App OAuth onboarding, Cloudflare Worker/API webhook receiver, ephemeral container worker queue, R2 bundle storage, and Web dashboard MVP.
- **Days 61–90 (Public Beta & Launch):** Upstream deletion diffing, 1-click point-in-time restore, Stripe billing, interactive pricing/estimator site, and Product Hunt / Hacker News launch.

---

## Website

The public web presence builds on Zektopic's Next.js stack (`nextjs-blog-zektopic` / Cloudflare Workers & Pages) to minimize latency and infrastructure overhead.

- **Sitemap & Information Architecture:**
  - `/` — Positioning hero ("Never Lose a Repository or Starred Dependency Again"), live architecture diagram, and OSS-to-Cloud comparison.
  - `/product` — Deep dive on incremental Git bundles, BYO R2/S3 encryption, and upstream tombstone detection.
  - `/cli` — Zero-friction quickstart for `clone-github-starred` (`pip install` / Docker one-liner / `--json-summary` CI example).
  - `/pricing` — Interactive **Repository Footprint Estimator** (input repo count + average size → instant Pro vs. Team vs. Self-Hosted cost breakdown).
  - `/docs` & `/changelog` — MDX guides, REST/webhook API docs, and transparent release history.
  - `/status` & `/app` — Public worker uptime metrics and multi-tenant customer dashboard.

---

## Marketing

1. **Bottom-Up PLG Open-Source Funnel:**
   - Every README (`clone-github-starred`, `frigate-android`, `kubesage`) clearly documents standalone self-hosted usage first, then offers a 1-click **Managed Cloud / Sync with ZekMirror** link for teams that do not want to manage cron servers or tokens.
2. **Ecosystem Distribution:**
   - Publish a reusable **GitHub Marketplace Action** wrapping `github_clone.py --update --json-summary` so developers test ZekMirror inside GitHub Actions in under 2 minutes.
3. **High-Signal Technical Content:**
   - Write concrete post-mortems and engineering benchmarks (*"Why `git clone` Fails at Scale on 2,000 Starred Repos"*, *"Verifying Off-GitHub DR With Content-Addressable Git Bundles"*, *"How We Trimmed Native OpenSSL & Added KVM Android CI to Frigate-Android"*).
4. **Launch Cadence:**
   - Soft launch to GitHub stars/watchers and niche DevOps/self-hosted communities (`r/selfhosted`, `Hacker News Show HN`, `Dev.to`), iterating on onboarding friction before paid acquisition.

---

## WorkFlows

### Customer Onboarding & Continuous Sync Lifecycle

```mermaid
flowchart LR
    U[Developer / Org Admin] -->|"Install GitHub App (read-only metadata + contents)"| Auth[API Gateway & OAuth]
    Auth -->|Create Schedule + Storage Policy| DB[(PostgreSQL Control Plane)]
    GH[GitHub Push / Star Webhook] -->|HMAC Verified| Ing[Webhook Ingest]
    Cron[Cron Scheduler] --> Q[(Sync Job Queue)]
    Ing --> Q
    Q --> W["Ephemeral Sync Worker (Sandbox Container)"]
    W -->|Fetch Ephemeral KMS Installation Token| GHAPI[GitHub REST + Git Smart HTTP]
    W -->|Create / Verify Incremental Bundle| R2[(Cloudflare R2 / Customer S3 / Forgejo)]
    W -->|Emit JSON Summary + Integrity Hash| DB
    DB -->|Tombstone / Failure Alert| Notify[Email / Slack / Webhook]
```

### Internal Engineering CI/CD & Release Workflow
1. **Pull Request Gate:** Mandatory unit tests (`python -m unittest discover tests`), static linting, lockfile vulnerability scanning, and least-privilege GitHub Actions `permissions: { contents: read }`.
2. **Staging Canary:** Merged `main` commits build signed minimal container images, run integration smoke tests against ephemeral mock Git remotes, and deploy to staging.
3. **Production Rollout & Rollback:** Blue/green worker rollover triggered only after zero failed health checks; immutable bundle versioning ensures workers can roll back without corrupting tenant archives.

---

## Support

| Support Channel / SLA | OSS CLI | ZekMirror Pro | ZekMirror Team | Enterprise / Self-Hosted |
|---|---|---|---|---|
| **GitHub Issues & Discussions** | Best-effort community | Included | Included | Included |
| **Email & Discord Support** | — | 48 business hours | 24 business hours | 4h P1 / 12h P2 SLA |
| **Automated Incident Handling** | Client exit codes & logs | Retry queue + email digest | Dead-letter alert + Slack webhook | PagerDuty / Webhook + Dedicated Engineer |
| **Self-Service Diagnostics** | `--dry-run`, `--json-summary` | Run logs in dashboard | 365-day audit log + JSON export | Prometheus `/metrics` + OTel export |

**Operational Guardrails for Support:**
- Failed sync jobs automatically enter an exponential-backoff retry queue with categorized errors (`auth_revoked`, `rate_limited`, `upstream_deleted`, `storage_quota`) so users get actionable fixes instead of generic failures.

---

## Architecture

ZekMirror separates a thin, high-availability **Control Plane** from a horizontally scalable, network-isolated **Execution Plane**:

```mermaid
flowchart TB
    subgraph ControlPlane["Control Plane (Stateless API + Metadata)"]
        UI["Next.js Dashboard & Marketing Site"] --> API["API Gateway (REST / Webhooks)"]
        API --> Auth["GitHub App OAuth & RBAC"]
        API --> PG[("PostgreSQL (Tenants, Policies, Run Summaries)")]
        API --> Billing["Billing Engine (Stripe / LemonSqueezy)"]
        Sched["Cron + Webhook Dispatcher"] --> Queue[("Redis / NATS JetStream Queue")]
    end

    subgraph Security["Secrets & Key Management"]
        KMS["KMS / Envelope Encryption"]
    end

    subgraph ExecPlane["Execution Plane (Isolated Ephemeral Workers)"]
        Worker["Git Sync Worker Pool (Rootless Containers)"]
        Engine["Sync Engine (github_clone CLI core + Git Bundles)"]
        Worker --- Engine
    end

    subgraph StorageObs["Storage & Observability"]
        Obj[("Cloudflare R2 / BYO S3 (Encrypted Git Bundles)")]
        Mirror["Optional Target Forgejo / S3 Mirror"]
        Obs["Prometheus + Grafana + OpenTelemetry"]
    end

    Queue --> Worker
    Worker -->|"Short-lived App Token (In-Memory Only)"| KMS
    Worker -->|"Incremental Fetch + fsck"| Obj
    Worker -->|"Optional Active Mirror Push"| Mirror
    Worker -->|"JSON Run Telemetry"| PG
    API & Worker --> Obs
```

### Key Architectural Principles
1. **Least-Privilege Credentials:** Long-lived PATs are discouraged; cloud tenants authenticate via short-lived GitHub App installation tokens decrypted in-memory via envelope KMS and discarded immediately after sync.
2. **Tenant Isolation:** Each sync job executes in an ephemeral rootless container with an isolated temporary workspace directory that is wiped after bundle verification (`git bundle verify`), preventing cross-tenant filesystem leakage.
3. **Immutable Content-Addressable Storage:** Repositories are stored as verified Git bundles indexed by commit SHA-256 trees, enabling fast deduplication, zero-downtime restores, and clean interoperability with `git clone` outside ZekMirror.
4. **Cost-Predictable Compute:** Heavy Git pack/compression workloads run on autoscaled spot/self-hosted Linux workers separated from user-facing API traffic.
