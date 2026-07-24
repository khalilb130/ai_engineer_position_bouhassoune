# Evals

- `fixtures/case_0{1..9}_*.json` — each isolates one `analysis.py` rule (see
  `test_analysis_heuristics.py`'s `CASES` mapping), plus `case_01` doubling as
  the "no false positives on a clean result" check.
- `test_analysis_heuristics.py` — deterministic, no network/LLM, always runs in CI.
- `test_agent_eval.py` — full agent + Mistral API + mock server, marked
  `@pytest.mark.llm`, excluded by default (`pytest -m llm` to run it).
- `run_evals.py` — prints a pass/fail table (`python -m evals.run_evals`).
