# Godot 4 Asset QA Assistant & SDET Automation Harness

![SDET Quality Gate](https://github.com/kdeksamnu/godot-asset-qa-harness/actions/workflows/sdet-ci.yml/badge.svg)

**Role:** Solo Developer & SDET · **Stack:** Python, `pytest`, Playwright, DeepEval, FastAPI, Godot 4 (GDScript/GLSL), GitHub Actions

A three-layer automated verification harness validating a Godot 4 shader and asset QA assistant. Rather than relying solely on manual spot checks or flaky LLM judges, the pipeline separates deterministic contract/budget checks, browser E2E fault injection, and grounded AI remediation guardrails inside a merge-blocking GitHub Actions workflow.

## Verification Architecture

| Layer | Tooling | Scope & Failure Guarantees |
| :--- | :--- | :--- |
| **1. Unit, API & Engine Contracts** | `pytest`, FastAPI `TestClient`, Godot 4 Headless | Validates VRAM (`<= 64 MB`), vertex LOD (`<= 100k`), emission (`[0.0, 4.0]`), roughness (`[0.0, 1.0]`), HTTP `422` schema rejections, and real Godot 4 exported manifests |
| **2. E2E UI & Fault Injection** | `pytest-playwright` (Page Object Model) | Verifies happy/defect UI workflows plus `page.route` HTTP `500` and network-abort degradation, automatically capturing Playwright traces and screenshots on failure |
| **3. AI Guardrails & Evals** | `DeepEval` (Custom `BaseMetric` + optional `GEval` / `FaithfulnessMetric`) | 12-case golden dataset blocking hallucinated shader uniforms (`u_*`), enforcing `PASS:`/`FAIL:` output contracts, and resisting prompt injection in scene names/notes |
| **4. CI Release Gate** | GitHub Actions (`.github/workflows/sdet-ci.yml`) | Boots FastAPI, waits on `/health`, executes all three test layers on every push/PR, and uploads JUnit XML, self-contained HTML reports, and failure traces |

## Project Structure

```text
godot-asset-qa-harness/
├── app/                         # FastAPI service (/health, /api/inspect) + minimal HTML QA UI
├── godot_sample/                # Godot 4 .tscn scene, .gdshader, and headless GDScript validator
├── tests/
│   ├── unit/                    # pytest boundary, Pydantic 422, and Godot manifest integration tests
│   ├── e2e/                     # Playwright Page Object Model (POM) + network fault-injection tests
│   └── evals/                   # 12-case golden dataset + DeepEval deterministic & live-judge suite
└── .github/workflows/           # Merge-blocking SDET Quality Gate workflow
```

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
playwright install chromium
python -m pytest -v --tracing retain-on-failure --html=reports/local-report.html --self-contained-html
```

### Optional: Export a Fresh Manifest From Godot 4 (Headless)

```bash
godot --headless --path godot_sample --script res://validate_scene.gd
python -m pytest tests/unit/test_godot_manifest.py -v
```

### Optional: Enable Live DeepEval LLM-as-a-Judge Metrics

Deterministic guardrails run free on every commit with zero API keys. To add live `FaithfulnessMetric` and `GEval` checks locally or via GitHub Actions `workflow_dispatch`:

```bash
export OPENAI_API_KEY="your-key"
RUN_LIVE_LLM_EVALS=1 python -m pytest tests/evals -v
```
