# Claude Code Guidelines

## Code Style

* OO over procedural where practical. One class per file, named after the class.
* Logging: use standard library (`logging` in Python, `pino` in Node). Timestamps via library format, not string concat. FileHandler → `logs/app.log`, StreamHandler for console. `Path("logs").mkdir(exist\_ok=True)` before `basicConfig`.
* Rule of Three for strings: 1× hardcode OK, 2× extract to local constant, 3× move to `constants.py` / `messages.py` / `StrEnum`.
* Use `typing.Literal` or `StrEnum` for event/session type strings. Pydantic models over raw dicts for session state shapes.

## Unit Testing

* Every class → corresponding test file in `tests/`, mirroring source structure (`src/MyClass.py` → `tests/test\_MyClass.py`).
* Use pytest. Run: `pytest tests/ -v`.
* When a class changes, update its test file in the same change.

## Python Environment (Windows 11)

* venv at `venv/` (in `.gitignore`). Activate with `venvON.ps1` (PowerShell) or `venvON.bat`.
* Dependencies in `requirements.txt`. Install into venv only.

## Prompt Templates

* All LLM prompts in `prompts/\*.txt`, never inline strings. One file per LLM call, named after purpose (`industry.txt`, `compliance\_analysis.txt`).
* Inject values with `str.format()` named placeholders: `template.format(abn=abn, business\_name=name)`.

## LLM Integration

* Default model: `gemini-3-flash-preview` (Google Gemini). Configured in one place (`config.py` or top-level constant) — one change to swap models.
* API key: `GEMINI\_API\_KEY` in `.env` (gitignored). Load with `python-dotenv`. Never hardcode.

## 

