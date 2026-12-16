# Kinetix

**English** | [Русский](README.ru.md)

A layered mathematical programming and queueing theory solver built with **FastAPI** (`Python 3.12`) and **Vue 3** (`TypeScript`, `Tailwind CSS`, `Pinia`, `KaTeX`). All computations run in real time using exact rational arithmetic (`fractions.Fraction`) with step-by-step derivations, simplex tableaux, potential-method iteration matrices, and interactive SVG plots.

The application operates in two modes: **Textbook Variant** (pre-loaded problems from the course manual) and **Custom Input** (interactive editors for arbitrary problems), with no external database or state storage required.

---

## Architecture

The backend (`app/main.py`) follows a clean layered structure: `api` → `services` → `domain` (pure mathematical solvers and formatting), paired with a static SPA frontend (`frontend/`) served via Nginx or Vite.

```text
┌────────────────────────────────────────────────────────────────────────┐
│                    Vue 3 + TypeScript SPA (frontend/)                  │
│  4 Method Tabs │ Textbook / Custom Mode │ KaTeX Math │ SVG 2D Plot     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP/JSON (/api/presets, /api/solve/*)
┌───────────────────────────────────▼────────────────────────────────────┐
│                       FastAPI Layer (app/api/v1/)                      │
│  ResponseOK / ResponseError │ RequestValidationError │ DomainError     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                     Service Layer (app/services/)                      │
│  PresetService (presets + LP conversion) │ SolverService               │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                   Domain Layer (app/domain/solvers/)                   │
│ • GraphicalSolver   (2D vertices, recession cone, level lines)         │
│ • SimplexSolver     (exact Fraction, 1-phase & 2-phase, Bland's rule)  │
│ • PotentialSolver   (Least Cost / NW, Union-Find degeneracy, cycles)   │
│ • QueueingSolver    (Erlang M/M/n/0, M/M/n/m, M/M/n/∞ + 6 Q&A)         │
└────────────────────────────────────────────────────────────────────────┘
```

### Key Architectural Details
* **Exact Rational Arithmetic (`app/domain/formatting.py`):** Every solver converts inputs to `fractions.Fraction` so simplex tableaux, potentials, vertex coordinates, and Erlang probabilities produce exact fractions alongside decimal values and LaTeX strings (`FormattedNumber`), eliminating floating-point drift.
* **Stateless Computation:** Textbook presets (`app/domain/presets_data.py`) store only problem inputs; every time a preset is opened or custom inputs are submitted, the solver computes all iterations from scratch in real time.
* **Transportation-to-Simplex Cross-Check (`transportation_to_simplex`):** Any transportation problem can be converted automatically into its canonical LP formulation (dropping the redundant last demand equality for full row rank) and solved via the two-phase simplex solver to verify the optimal cost.
* **Modern Web UI (`frontend/src/`):** Restrained, gradient-free light/dark theme (`light-dark()` + FOUC-free `<meta name="color-scheme">`), keyboard-scrollable semantic tables, step-by-step iteration navigator, and bundled `KaTeX` fonts.

---

## Core Features

### 1. Graphical Method (`app/domain/solvers/graphical.py`)
* Solves 2-variable LP problems (`max`/`min`, `<=`/`>=`/`=`, optional `x₁, x₂ >= 0`).
* Computes axis intercepts, pairwise boundary intersections, and counterclockwise convex feasible polygon vertices.
* Analyzes the recession cone to accurately distinguish finite optima, alternative optimal edges, infeasible systems, and unbounded objectives (`F → +∞` or `F → −∞`).
* Renders a live SVG coordinate plane (`GraphicalPlot.vue`) with constraint lines, shaded feasible region, vertices, gradient vector, and optimal level line.
* **Built-in Variant 6 (p. 9):** `3x₁ + 5x₂ >= 8`, `−3x₁ + 10x₂ <= 16`, `x₁, x₂ >= 0`, `F = x₁ − 4x₂ → min` (`F → −∞`).

### 2. Simplex Method (`app/domain/solvers/simplex.py`)
* Supports arbitrary numbers of variables and mixed constraints (`<=`, `>=`, `=`), automatically choosing direct standard simplex or two-phase simplex with artificial variables.
* Uses Dantzig's rule with Bland's anti-cycling fallback and detects `optimal`, `unbounded`, and `infeasible` outcomes.
* Outputs canonical form and every simplex tableau (`C_b`, `Δ_j`, `θ`, highlighted pivot row, column, and element).
* **Built-in Variant 6:** `−3x₁ + x₂ + x₃ <= 1`, `−x₁ − 2x₂ + 2x₃ <= 7`, `x₁ − 3x₂ + x₃ <= 1`, `Z_max = 2x₁ + 3x₂ + 2x₃` (`Z → +∞`).

### 3. Transportation Problem — Method of Potentials (`app/domain/solvers/transportation.py`)
* Handles both closed and open models (automatically adds a zero-cost fictitious supplier or consumer when total supply differs from total demand).
* Supports initial basic feasible plans via **Least Cost** or **Northwest Corner** methods.
* Resolves degeneracy with a Union-Find bipartite spanning tree (`m + n − 1` basis cells), computes potentials `u_i, v_j`, free-cell deltas `Δ_ij`, closed `+`/`−` cycles, and step size `θ`.
* **Built-in Variant 6 (p. 26):** 3×4 closed model (`a = [60, 20, 20]`, `b = [20, 10, 30, 40]`, `F* = 450`), plus one-click Simplex cross-check.

### 4. Queueing Theory — Erlang Models (`app/domain/solvers/queueing.py`)
* Supports Markovian queueing systems `M/M/n/0` (loss system), `M/M/n/m` (finite queue), and `M/M/n/∞` (infinite queue with stability check `ρ/n < 1`).
* Computes `μ`, `ρ`, `p₀`, state probabilities `p_k`, refusal probability `p_отк`, relative throughput `Q`, absolute throughput `A`, average busy channels `k̄`, queue metrics, distribution chart, and structured answers to all 6 control questions.
* **Built-in Variant 1 (Gas Station, `λ = 3`):** `M/M/4/0` with `n = 4`, `T_обс = 1` (`p₀ = 8/131`, `p_отк = 27/131`, `Q = 104/131`, `A = 312/131`).

---

## Technology Stack

| Component | Technologies |
|---|---|
| **Backend & API** | Python 3.12, `FastAPI`, `Uvicorn`, `Pydantic v2`, `pydantic-settings`, `fractions.Fraction` |
| **Frontend & Math UI** | Vue 3.5, TypeScript 5.5, Vite 5.4, Pinia 2.2, Tailwind CSS 3.4, `KaTeX`, `lucide-vue-next` |
| **Infrastructure & QA** | Docker, Docker Compose, GitHub Actions, `ruff`, `mypy`, `pytest`, `httpx`, `vue-tsc`, `pre-commit` |

---

## Repository Structure

```text
.
├── app/
│   ├── api/
│   │   ├── dependencies.py  # SolverService DI and client IP extraction
│   │   └── v1/              # Routers: presets.py (/api/presets) and solvers.py (/api/solve/*)
│   ├── core/                # Settings (pydantic-settings) and DomainError exceptions
│   ├── domain/
│   │   ├── formatting.py    # Fraction conversion and LaTeX expression formatting
│   │   ├── presets_data.py  # Built-in textbook presets
│   │   └── solvers/         # transportation.py, simplex.py, graphical.py, queueing.py
│   ├── schemas/             # Pydantic request/response models and FormattedNumber
│   ├── services/            # PresetService (incl. transportation_to_simplex) and SolverService
│   └── main.py              # FastAPI entrypoint, middleware, exception handlers, /health, /ready
├── frontend/
│   ├── src/
│   │   ├── api/             # Typed fetch wrapper for /api/*
│   │   ├── components/      # Common (KatexFormula, ThemeToggle) and solver panels/steps/SVG plot
│   │   ├── stores/          # Pinia solver state store
│   │   └── types/           # TypeScript contracts matching Pydantic schemas
│   ├── package.json
│   └── vite.config.ts       # Proxies /api to http://127.0.0.1:51236 in dev
├── tests/                   # Unit and API tests (24 tests across all 4 solvers and endpoints)
├── .github/workflows/       # CI/CD: ruff + mypy + pytest & vite build → SSH/SCP deploy → TG notify
├── docker-compose.yml       # backend service bound to 127.0.0.1:51236:8000
├── Dockerfile               # Image based on python:3.12-slim
├── pyproject.toml           # ruff, mypy, and pytest configuration
├── mypy.ini                 # mypy configuration
├── .pre-commit-config.yaml  # ruff, ruff-format, conventional-pre-commit, mypy hooks
├── requirements.txt         # Runtime dependencies
├── requirements-dev.txt     # QA dependencies (pytest, httpx, ruff, mypy)
├── README.md                # English documentation (primary)
├── README.ru.md             # Russian documentation
└── .env.example             # Environment variables template
```

---

## Build & Run

### 1. Environment Variables

Clone the repository and optionally create `.env`:

```bash
git clone https://github.com/Chabupelik/Kinetix.git
cd Kinetix
cp .env.example .env
```

Variables in `.env.example`:

```env
APP_NAME=Kinetix
SHOW_DOCS=true
CORS_ORIGINS=*
```

### 2. Running with Docker Compose (VPS)

```bash
docker compose up -d --build
```

The backend container exposes `127.0.0.1:51236:8000` with a `/health` check; static frontend files (`frontend/dist`) are served by Nginx alongside proxying `/api/` to `http://127.0.0.1:51236`.

### 3. Local Development & Checks

Backend:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --host 127.0.0.1 --port 51236 --reload
```

Frontend:

```bash
cd frontend
npm ci
npm run dev
```

Code quality checks (matching CI in `.github/workflows/deploy.yml`):

```bash
ruff check app tests
ruff format --check app tests
mypy app --ignore-missing-imports
python -m pytest -v tests

cd frontend
npx vue-tsc --noEmit
npm run build
```

### 4. CI/CD (`.github/workflows/deploy.yml`)

Triggered on push to `main` or manually (`workflow_dispatch`):
1. **`test-backend`** — runs `ruff check app tests`, `ruff format --check app tests`, `mypy app --ignore-missing-imports`, and `python -m pytest -v tests`.
2. **`build-frontend`** — runs `npm ci`, `npx vue-tsc --noEmit`, `npm run build`, and uploads the `frontend-dist` artifact.
3. **`deploy`** — connects over SSH (`SERVER_IP`, `SERVER_USER`, `SSH_PRIVATE_KEY`, `SERVER_PORT` variable defaulting to `22`), syncs `~/Kinetix` to `origin/main`, runs `docker compose up -d --build`, and copies `frontend/dist` to the VPS via SCP.
4. **`notify`** — sends a Telegram status and duration report (`BOT_TOKEN`, `TG_NOTIFY_CHAT_ID`).

---

## License

This project is licensed under the **[MIT](LICENSE)** License.
