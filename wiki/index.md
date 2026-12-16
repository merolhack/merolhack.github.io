# LLM Wiki Catalog & Master Index

> **Architecture Reference**: [Karpathy LLM Wiki Pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)  
> **Repository**: `merolhack/merolhack.github.io` (`lenin-meza-portfolio`)  
> **Schema & Guidelines**: [`wiki/schema.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/schema.md)  
> **Activity Log**: [`wiki/log.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/log.md)

---

## 🏛️ Architecture of this Wiki

Per the **Karpathy LLM Wiki pattern**, this knowledge base is modularized in the `wiki/` directory:

1. **Raw Sources (Immutable)**: The actual repository code and configuration (`src/`, `package.json`, `next.config.ts`, `.github/workflows/deploy.yml`, `public/`).
2. **The Schema**: Defined in [`wiki/schema.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/schema.md), dictating how agents ingest sources, answer queries, and run lint passes.
3. **The Wiki**: A structured, modular directory of markdown files in [`wiki/`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/) maintained continuously by AI agents.

```mermaid
graph LR
    Index["wiki/index.md<br/>(Master Entry & Catalog)"] --> Schema["wiki/schema.md<br/>(Rules & Lifecycle)"]
    Index --> Log["wiki/log.md<br/>(Event Timeline)"]
    
    Index --> Mod1["wiki/overview.md"]
    Index --> Mod2["wiki/architecture.md"]
    Index --> Mod3["wiki/design-system.md"]
    Index --> Mod4["wiki/subject-profile.md"]
    Index --> Mod5["wiki/projects-and-repositories.md"]
    Index --> Mod6["wiki/telemetry-and-analytics.md"]
    Index --> Mod7["wiki/operational-playbooks.md"]
    Index --> Mod8["wiki/model-delegation.md"]
    Index --> Mod9["wiki/audit-history.md"]
```

---

## ⚡ MANDATORY OPERATIONAL RULES FOR ALL AGENTS [REQUIRED]

All autonomous agents (including Google Antigravity) interacting with this repository **MUST** adhere to these core mandates on every prompt and task:

1. **FIRST USE LLM WIKI & UPDATE MODULARLY AT THE END [MANDATORY]**:
   - **Knowledge First**: Before inspecting or modifying code, always consult the **LLM Wiki** ([`wiki/index.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/index.md)) to understand the system architecture, domain data, and operational constraints without re-reading the entire codebase.
   - **Modular End-of-Task Sync**: At the conclusion of **every** coding or configuration task, the agent **MUST** update the LLM Wiki in a modular fashion: update the relevant topic page in `wiki/`, refresh [`wiki/index.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/index.md) if new concepts arose, and append an entry to [`wiki/log.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/log.md).

2. **CODEBASE MEMORY KNOWLEDGE GRAPH [MANDATORY]**:
   - **Target Project**: `home-merolhack-fl-merolhack.github.io` (`/home/merolhack/fl/merolhack.github.io`).
   - **Tool Priority**: ALWAYS query `codebase-memory` MCP tools (`search_graph`, `query_graph`, `trace_path`, `get_code_snippet`, `detect_changes`) for code discovery, symbols, callers, and route references BEFORE falling back to broad text search or grep.
   - **Sync**: Verify index freshness with `index_status(project="home-merolhack-fl-merolhack.github.io")` and run `detect_changes` after modifications.

3. **DELEGACIÓN MULTI-PROVEEDOR (`ai-router`) PARA AHORRO DE TOKENS [MANDATORY]**:
   - Punto de entrada único: `ai-router` → `delegar_ia(prompt, task_type, sensitive)`.
   - Sin secretos (copy, docs, wiki, resúmenes, diffs, boilerplate): `groq-cloud` (`openai/gpt-oss-120b` / `gpt-oss-20b`), fallback `nvidia-nim` (`lightning`).
   - Arquitectura / P0–P3 / contexto largo / visión: `nvidia-nim` (`nvidia/nemotron-3.5-lightning-30b` / `nvidia/nemotron-3.5-super-vl-120b`).
   - Secretos (`.env`, tokens, llaves SSH, PII) u offline (`≤ 1.5 KB`): `ollama-local` (`qwen3:8b-agent`, `offline_only=True`, fail-closed).

4. **MANDATORY COMMIT, PUSH & GITHUB ACTIONS VALIDATION [MANDATORY]**:
   - **Local Validation First**: Antes de concluir cualquier actividad, el agente **DEBE** validar localmente con `npm run lint` y `npm run build` (garantizando 0 errores y exportación estática Next.js limpia).
   - **Commit y Push al Repositorio Remoto**: Con la validación local aprobada, el agente **DEBE** ejecutar `git add`, crear un commit bajo el estándar Conventional Commits (`feat:`, `fix:`, `docs:`, etc.) y hacer `git push origin main`.
   - **Validación del Estado de GitHub Actions**: Posterior al push, el agente **DEBE** verificar el pipeline de GitHub Actions (`gh run list --limit 1` o `gh run watch`) asegurando estado `completed` y conclusión `success`.

5. **CONTROL DE HISTORIAL Y FASES [MANDATORY]**:
   - Ejecutar **1 sola fase por conversación**; al cambiar de fase generar un handoff `≤ 2 KB` y usar `/compact` o abrir conversación nueva.

6. **REGLA POWERSHELL 5.1 → WSL (ANTI-QUOTING) [MANDATORY]**:
   - Prohibido pasar comillas dobles anidadas o pipes `|` inline en `wsl.exe -- bash -c`; usar scripts `.py`/`.sh` dedicados con `timeout <N>s ... < /dev/null`.

---

## 📚 Categorized Knowledge Pages

### 1. System Foundations & Architecture
| Page | Summary | Key Topics |
| :--- | :--- | :--- |
| [`overview.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/overview.md) | High-level system purpose, decoupling strategy, and zero-server infrastructure. | Portfolio Goals, Static Architecture, Single Source of Truth |
| [`architecture.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/architecture.md) | Technical constraints, Next.js static export mandates, and dependency tree. | `output: 'export'`, React 19, Tailwind v4, Directory Layout |
| [`design-system.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/design-system.md) | Vibe Coding standards, Deep Dark Mode, glassmorphism, and Framer Motion. | Design Tokens, Scroll Fades, Hero Indicator, Navbar Thresholds |

### 2. Subject & Domain Model
| Page | Summary | Key Topics |
| :--- | :--- | :--- |
| [`subject-profile.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/subject-profile.md) | Biographical profile, 17+ years enterprise career timeline, and skills matrix. | Lenin Meza, BaaS, Incode Biometrics, VoIP GCP, Togaf/Bian |
| [`projects-and-repositories.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/projects-and-repositories.md) | Production platforms (Cadensa, DQRO.mx, Freelance México), KDP book, and git repos. | Personal Platforms, MACH Playbook (314p), PressVitals, OMniLeads |

### 3. Operations, Telemetry & AI Workflows
| Page | Summary | Key Topics |
| :--- | :--- | :--- |
| [`telemetry-and-analytics.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/telemetry-and-analytics.md) | GA4 tracking stream, Google Search Console HTML verification, and JSON-LD. | GA4 `G-8STYZ8GZRJ`, Search Console Token, Schema.org Person |
| [`operational-playbooks.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/operational-playbooks.md) | CI/CD GitHub Pages deployment, UI component creation, and gotchas. | `.github/workflows/deploy.yml`, Actions Overrides, Hydration |
| [`model-delegation.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/model-delegation.md) | Multi-provider delegation & MCP governance (`ai-router`, `groq-cloud`, `nvidia-nim`, `ollama-local`). | `delegar_ia`, `qwen3:8b-agent`, Fail-Closed, Budget Ledger, `mcp_profile.ps1` |
| [`audit-history.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/audit-history.md) | Complete version changelog and architectural decision milestone records. | Releases v1.0.0 through v1.0.7 |

---

## 📁 Source Documents (Raw Layer)

| Source File | Description | Mapped Wiki Target |
| :--- | :--- | :--- |
| [`src/data/subject.ts`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/src/data/subject.ts) | Master biographical data & repo lists | [`subject-profile.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/subject-profile.md) & [`projects-and-repositories.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/projects-and-repositories.md) |
| [`next.config.ts`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/next.config.ts) | Static export and unoptimized images | [`architecture.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/architecture.md) |
| [`package.json`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/package.json) | NPM dependencies & runtime versions | [`architecture.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/architecture.md) |
| [`.github/workflows/deploy.yml`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/.github/workflows/deploy.yml) | GitHub Actions CI/CD deployment workflow | [`operational-playbooks.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/operational-playbooks.md) |
| [`public/google7d4ec8c5344a17de.html`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/public/google7d4ec8c5344a17de.html) | Search Console verification token | [`telemetry-and-analytics.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/telemetry-and-analytics.md) |
| [`AGENTS.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/AGENTS.md) | Agent operational rules & model delegation | [`schema.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/schema.md) & [`model-delegation.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/model-delegation.md) |
| [`scripts/mcp_budget_ledger.py`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/scripts/mcp_budget_ledger.py) | MCP telemetry ledger (`Fallo %`, `P95`, alerts) | [`model-delegation.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/model-delegation.md) & [`operational-playbooks.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/operational-playbooks.md) |
| [`scripts/clean_ntfs_zones.py`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/scripts/clean_ntfs_zones.py) | Pure Python `*:Zone.Identifier` cleaner | [`operational-playbooks.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/operational-playbooks.md) |
