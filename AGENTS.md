# Next.js Enterprise Portfolio Agentic System Profile

This document outlines the operational patterns, constraints, and architecture of the `lenin-meza-portfolio` repository to assist autonomous coding agents (like Google Antigravity) in future iterations. 

Before modifying the codebase, ingest this document to maintain architectural purity and avoid breaking GitHub Pages compatibility.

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
   - Punto de entrada único: `ai-router` → `delegar_ia(prompt, task_type, sensitive)` (o el servidor MCP directo correspondiente).
   - **Sin secretos** (copy, docs, wiki, resúmenes, diffs, boilerplate): `groq-cloud` (`openai/gpt-oss-120b` / `gpt-oss-20b`), fallback `nvidia-nim` (`lightning`).
   - **Arquitectura / priorización P0–P3 / contexto largo / visión**: `nvidia-nim` (`nvidia/nemotron-3.5-lightning-30b` / `nvidia/nemotron-3.5-super-vl-120b`).
   - **Secretos (`.env`, tokens, llaves SSH, PII) u offline (`≤ 1.5 KB`)**: `ai-router` → `delegar_ia(prompt, task_type="offline", sensitive=True)` (`ollama-local` / `qwen3:8b-agent`, fail-closed). El MCP directo `ollama-local` está `disabled: true` por defecto (`-Add ollama-local` bajo demanda). Endpoint de verificación: `http://127.0.0.1:11434`.
   - Never waste primary agent tokens on routine formatting, boilerplate, or isolated summaries.

4. **MANDATORY COMMIT, PUSH & GITHUB ACTIONS VALIDATION [MANDATORY]**:
   - **Local Validation First**: Antes de concluir cualquier actividad, el agente **DEBE** validar el proyecto localmente mediante `npm run lint` y `npm run build` (confirmando cero errores y que la exportación estática de Next.js genere las páginas sin fallos).
   - **Commit y Push al Repositorio Remoto**: Con la validación local aprobada, el agente **DEBE** realizar `git add`, crear un commit bajo el estándar Conventional Commits (`feat:`, `fix:`, `docs:`, etc.) y ejecutar `git push origin main`.
   - **Validación del Estado de GitHub Actions**: Posteriormente al push, el agente **DEBE** inspeccionar y validar el estado del pipeline de despliegue en GitHub Actions (`gh run list --limit 1` o `gh run watch`) para confirmar que el job concluya con estado `completed` y conclusión `success`. Si el pipeline falla, debe diagnosticarse y corregirse de inmediato.

5. **CONTROL DE HISTORIAL Y FASES [MANDATORY]**:
   - Ejecutar **1 sola fase por conversación** (no mezclar auditoría, CI/CD, UI, SEO y refactorizaciones en un mismo hilo largo).
   - Al cambiar de fase, generar un handoff `≤ 2 KB` y usar `/compact` o abrir una conversación nueva.

6. **REGLA POWERSHELL 5.1 → WSL (ANTI-QUOTING) [MANDATORY]**:
   - Prohibido pasar comillas dobles anidadas o pipes `|` inline dentro de `wsl.exe -- bash -c`.
   - Usar scripts `.py` o `.sh` dedicados invocados directamente con `timeout <N>s ... < /dev/null` (por ejemplo, `scripts/mcp_budget_ledger.py` y `scripts/clean_ntfs_zones.py`).

---

## 1. Architectural Mandates

### 1.1 Strict Static Export (GitHub Pages)
This repository relies entirely on the GitHub Pages ecosystem. Because GitHub Pages does **not** execute server-side Node.js code at runtime, everything must compile as a static asset.
- **Rule:** Never introduce APIs, server actions, dynamic server rendering (`getServerSideProps`), or non-static dependencies.
- **Enforcement:** `next.config.ts` forces `output: 'export'`. Do not change this unless the hosting infrastructure migrates off GitHub Pages.
- **Image Optimization:** Next.js default `next/image` requires a server. `next.config.ts` enables `{ unoptimized: true }` specifically to prevent build failures. Maintain this configuration.

### 1.2 Technology Stack
- **Framework:** Next.js 15+ (App Router).
- **Styling:** Tailwind CSS v4.
- **Components:** Shadcn/ui (Tailwind-based primitives).
- **Interactions:** Framer Motion (Scroll animations).
- **Icons:** `lucide-react`.

---

## 2. Design System & Aesthetics ("Vibe Coding")
The portfolio is designed for a **Senior Software Architect / Technical Lead**. 
- **Palette:** "Deep Dark Mode" (`zinc-950`).
- **Styling Directives:** Utilize glassmorphism (`backdrop-blur-md bg-white/5` or `bg-zinc-900/40`), glowing accents on critical path UI elements (nodes, specific text), and high-contrast typography. 
- **Rule:** Do not generate light mode. Do not inject brutalist, plain aesthetic blocks. Ensure any new element feels premium and cohesive with the Vibe Coding directives.

---

## 3. Deployment Constraints

### GitHub Actions Pipeline
The deployment relies on `.github/workflows/deploy.yml`. 
- **Critical History Context:** The standard GitHub Action setup (`actions/configure-pages`) occasionally injects configurations that conflict with Next.js 15+ static exports. The workflow was deliberately modified to run the pure `npm run build` command without `next` overriding hooks. 
- **Rule:** If the pipeline breaks, ensure you modify `deploy.yml` and not just local configurations.

---

## 4. Source of Truth Data Mapping

The user's professional profile is decoupled from the UI components to maintain strict, hallucination-free output.
- **Location:** `src/data/subject.ts`.
- **Rule:** If you are instructed to add a new job, skill, or certification, update `subject.ts` directly. The UI components map this data dynamically. Do not hardcode biographical data directly into `src/components/sections/`.

---

## 5. Development Workflow for Agents

### Adding a New Component
1. Run `npx shadcn@latest add [component]` if a primitive is needed.
2. Build the specific UI section within `src/components/sections/`.
3. Utilize `framer-motion` for entrance animations (`initial`, `whileInView`, `viewport={{ once: true }}`).
4. Add the component to `src/app/page.tsx`.
5. Run `npm run dev` and spawn a browser subagent (`localhost:3000`) to visually confirm responsive alignment against the existing matrix.

### Troubleshooting Suspense / Hydration Errors
If incorporating dynamic third-party libraries (e.g., specific heavy graph renderers or Lottie files) that conflict with Server Components or hydration in an `output: 'export'` environment, utilize Next.js dynamic imports with `ssr: false`:
```typescript
import dynamic from 'next/dynamic';
const MyHeavyComponent = dynamic(() => import('@/components/Heavy'), { ssr: false });
```

---

## 6. Codebase Context & Tool Usage Rules

1. **Prioritize Knowledge Graph (`codebase-memory`):** 
   - **Target Project:** `home-merolhack-fl-merolhack.github.io` (Root: `/home/merolhack/fl/merolhack.github.io`).
   - ALWAYS query `codebase-memory` MCP tools (`search_graph`, `query_graph`, `trace_path`, `get_code_snippet`, `get_architecture`) BEFORE reading large source files or performing global ripgrep.
   - Use `index_status(project="home-merolhack-fl-merolhack.github.io")` and `detect_changes` to verify project graph freshness before starting structural tasks.

2. **First Use LLM Wiki & End-of-Task Modular Update:**
   - Always consult the **LLM Wiki** ([`wiki/index.md`](file:///Ubuntu-20.04/home/merolhack/fl/merolhack.github.io/wiki/index.md)) first for system understanding and architectural patterns.
   - At the completion of every task, update the wiki in a modular way (update topic pages in `wiki/`, index in `wiki/index.md`, and log in `wiki/log.md`).

3. **Post-Task Sync:**
   - After completing edits, run `detect_changes` on project `home-merolhack-fl-merolhack.github.io` to ensure the knowledge graph tracks all newly created or modified functions/routes.

4. **Mandatory Commit, Push & GitHub Actions Pipeline Check:**
   - Always run `npm run lint` and `npm run build` locally before pushing.
   - Stage all changes, commit using Conventional Commits, and push to `origin/main`.
   - Monitor `gh run list --limit 1` or `gh run watch` to ensure the GitHub Actions deployment completes with `success`.

---

## 7. Secondary Model Delegation & MCP Governance (`ai-router`) [MUST / MANDATORY]

### 7.1 Operational Mandate & Routing Policy
Whenever a task is mechanical, repetitive, or isolable, agents **MUST** delegate execution via `ai-router` → `delegar_ia(prompt, task_type, sensitive)` (or the corresponding direct MCP tool) rather than consuming primary agent tokens.

| Tipo de Tarea | Proveedor Primario | Modelo | Fallback Único |
| :--- | :--- | :--- | :--- |
| **Copy, docs, wiki, resúmenes, diffs, boilerplate (sin secretos)** | `groq-cloud` | `openai/gpt-oss-120b` (`gpt-oss-20b` formato simple) | `nvidia-nim` (`lightning`) |
| **Arquitectura, priorización P0–P3, contexto largo** | `nvidia-nim` | `nvidia/nemotron-3.5-lightning-30b` | `groq-cloud` (`gpt-oss-120b`) |
| **Visión / capturas / mockups** | `nvidia-nim` | `nvidia/nemotron-3.5-super-vl-120b` | Ninguno |
| **Secretos (`.env`, tokens, llaves SSH, PII) u offline (`≤ 1.5 KB`)** | `ollama-local` | `qwen3:8b-agent` (`offline_only=True`) | **Ninguno (fail-closed)** |

- `ollama-local` ejecuta vía `/api/chat` con `think: false` y rechaza en `< 5 ms` prompts `> 1.5 KB` sin secretos cuando `offline_only=False` (`[ROUTE_TO_GROQ]`).
- **No delegar** (resolver directamente con el Agente Principal): decisiones de arquitectura multi-archivo, refactorizaciones que tocan múltiples archivos, operaciones de Git/CI/CD y auditorías de seguridad de alto impacto.

### 7.2 Operational Efficiency & Telemetry Scripts (`scripts/`)
- **Budget & Telemetry Ledger**: `npm run ops:ledger` (`python3 scripts/mcp_budget_ledger.py --summary-md`) agrega métricas locales (`.metrics/ai_telemetry.jsonl`) y globales, reportando `Fallo %`, `P95`, alertas de cuota (`≤ 20%`), `ALERTA ESTABILIDAD` (`> 10%` fallos con `≥ 3` llamadas) y `ALERTA ROUTING` (`ollama-local` `> 25%` en tareas no-sensibles).
- **NTFS Zone Cleanup**: `npm run ops:clean-ntfs` (`python3 scripts/clean_ntfs_zones.py --dry-run`) limpia archivos `*:Zone.Identifier` sin usar `find` inline en bash.

---

## 8. Gestión Automática de Perfiles MCP (Windows / Antigravity IDE)

- **Alcance:** Esta regla aplica **exclusivamente en Windows usando Antigravity IDE** (en otros IDEs o sistemas operativos el proceso de gestión de servidores MCP cambia).
- **Script global:** `C:\Users\lenin\.gemini\config\mcp_profile.ps1` (perfil esperado para este repositorio Next.js: `nextjs`).

| Perfil | Servidores MCP habilitados (`disabled: false`) | Uso recomendado |
| :--- | :--- | :--- |
| `core` / `python` | `codebase-memory`, `ai-router` | Trabajo diario en Python, CLI y código general |
| `wordpress` | `codebase-memory`, `ai-router`, `wordpress`, `chrome-devtools` | Proyectos WordPress, temas, plugins y auditoría web |
| `nextjs` | `codebase-memory`, `ai-router`, `chrome-devtools`, `cloudflare`, `cloudflare-docs` | Apps Next.js, Cloudflare Workers y verificación UI |
| `media` | `codebase-memory`, `ai-router`, `ffmpeg-avtool`, `gemini-genmedia` | Procesamiento de audio/video e imagen |
| `research` | `codebase-memory`, `ai-router`, `notebooklm-mcp` | Consultas e ingesta en NotebookLM |
| `auto` | Detecta automáticamente según archivos del workspace | Arranque de sesión o cambio de proyecto |

### Protocolo obligatorio
1. Al iniciar sesión o cambiar de proyecto/stack en Windows con Antigravity IDE, ejecutar:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "C:\Users\lenin\.gemini\config\mcp_profile.ps1" -Profile auto -Workspace "<ruta_workspace>"
   ```
   (o el perfil explícito solicitado por el usuario).
2. Para activación o desactivación puntual, usar `-Add <nombre>` o `-Remove <nombre>`.
3. Si reporta `OK`, continuar normalmente sin recargar; si reporta `CHANGED`, indicar en una línea qué servidores se activaron/desactivaron para ejecutar `Ctrl + Shift + P` → `Developer: Reload Window` en Antigravity IDE.
4. Al cerrar tareas de web, media o research, regresar al perfil `core` o `python`.



