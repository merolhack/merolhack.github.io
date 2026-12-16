# Secondary Model Delegation & MCP Governance (`ai-router`)

> **Index**: [Catalog](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/index.md) | **Schema**: [Schema & Operations](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/schema.md)

---

## 1. Overview & Architectural Motivation

To conserve primary agent cognitive tokens and enforce clean routing across cloud and local inference providers, agents operating on this repository **MUST** route mechanical, documentation, isolated architecture, vision, or sensitive tasks through `ai-router` → `delegar_ia(prompt, task_type, sensitive)` (or the corresponding direct MCP server).

```mermaid
flowchart TD
    Task["Incoming Task / Sub-task"] --> Check{"Multi-file edit, Git/CI,<br/>or core architecture?"}

    Check -- Yes --> Primary["Primary Agent (Antigravity)<br/>Direct Execution"]

    Check -- No --> Secret{"Contains secrets (.env, tokens,<br/>SSH, PII) or offline_only?"}

    Secret -- "Yes (≤ 1.5 KB)" --> Ollama["ollama-local (qwen3:8b-agent)<br/>Fail-closed, /api/chat think:false"]
    Secret -- No --> Kind{"Task Type?"}

    Kind -- "Copy, docs, wiki, diffs, boilerplate" --> Groq["groq-cloud<br/>openai/gpt-oss-120b / gpt-oss-20b<br/>Fallback: nvidia-nim (lightning)"]
    Kind -- "P0–P3, architecture, long context" --> NimText["nvidia-nim<br/>nvidia/nemotron-3.5-lightning-30b<br/>Fallback: groq-cloud (gpt-oss-120b)"]
    Kind -- "Vision / screenshots / mockups" --> NimVision["nvidia-nim<br/>nvidia/nemotron-3.5-super-vl-120b<br/>No fallback"]
```

---

## 2. Routing Policy & Provider Matrix

| Tipo de Tarea | Proveedor Primario | Modelo | Fallback Único |
| :--- | :--- | :--- | :--- |
| **Copy, wiki, docs, resúmenes, diffs, boilerplate (sin secretos)** | `groq-cloud` | `openai/gpt-oss-120b` (`gpt-oss-20b` formato simple) | `nvidia-nim` (`lightning`) |
| **Arquitectura, priorización P0–P3, contexto largo** | `nvidia-nim` | `nvidia/nemotron-3.5-lightning-30b` | `groq-cloud` (`gpt-oss-120b`) |
| **Visión / capturas / mockups** | `nvidia-nim` | `nvidia/nemotron-3.5-super-vl-120b` | Ninguno |
| **Secretos (`.env`, tokens, llaves SSH, PII) u offline (`≤ 1.5 KB`)** | `ollama-local` | `qwen3:8b-agent` (`offline_only=True`) | **Ninguno (fail-closed)** |

- **Entry Point**: `ai-router` → `delegar_ia(prompt, task_type, sensitive)`.
- **Local Guardrail**: `ollama-local` uses `/api/chat` with `think: false` and rejects prompts `> 1.5 KB` without secrets in `< 5 ms` when `offline_only=False` (`[ROUTE_TO_GROQ]`).

---

## 3. Mandatory Delegation Matrix

| Category | Delegation Rule | Target / Engine |
| :--- | :---: | :--- |
| **Docstrings, comments, type annotations & boilerplate** | **MUST DELEGATE** | `ai-router` → `groq-cloud` (`openai/gpt-oss-120b`) |
| **Markdown cleanup, wiki updates & isolated summaries** | **MUST DELEGATE** | `ai-router` → `groq-cloud` (`openai/gpt-oss-120b`) |
| **P0–P3 prioritization & isolated architecture analysis** | **MUST DELEGATE** | `ai-router` → `nvidia-nim` (`lightning`) |
| **Screenshot / mockup visual inspection** | **MUST DELEGATE** | `ai-router` → `nvidia-nim` (`super_vl`) |
| **Secrets / PII / offline tasks (`≤ 1.5 KB`)** | **MUST DELEGATE** | `ai-router` → `ollama-local` (`qwen3:8b-agent`, `offline_only=True`) |
| **Multi-file architectural decisions & refactoring** | **DO NOT DELEGATE** | Primary Agent (Antigravity) |
| **Git operations, CI/CD & live deployments** | **DO NOT DELEGATE** | Primary Agent (Antigravity) |
| **Security audits & high-consequence changes** | **DO NOT DELEGATE** | Primary Agent (Antigravity) |

---

## 4. Telemetry & Budget Auditing

Run the project ledger script to inspect local (`.metrics/ai_telemetry.jsonl`) and global telemetry (`Fallo %`, `P95`, quota alerts `≤ 20%`, `ALERTA ESTABILIDAD`, and `ALERTA ROUTING`):

```bash
npm run ops:ledger
```

---

## 5. Gestión Automática de Perfiles MCP (Windows / Antigravity IDE)

- **Alcance:** Aplica **exclusivamente en Windows usando Antigravity IDE** (en otros IDEs o sistemas operativos el proceso cambia).
- **Script global:** `C:\Users\lenin\.gemini\config\mcp_profile.ps1` con `-Profile auto -Workspace "<ruta_workspace>"`.
- **Perfil de este repositorio:** `nextjs` (habilita `codebase-memory`, `ai-router`, `chrome-devtools`, `cloudflare`, `cloudflare-docs`).
- **Regla de recarga:** Si reporta `OK`, continuar sin recargar; si reporta `CHANGED`, notificar en una línea qué servidores se activaron/desactivaron para ejecutar `Ctrl + Shift + P` → `Developer: Reload Window`. Al finalizar tareas web/media/research, regresar a `core` o `python`.
