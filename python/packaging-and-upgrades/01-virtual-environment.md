# Virtual environment

A virtual environment keeps one project's packages apart from the system Python.

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

## Check

```bash
which python
```

The path must be inside `.venv`. If it is not, `pip` is using the system Python.

## Rules

- Use `python -m pip`, not `pip`, so the right Python is used.
- Do not move or copy a venv folder. It stores absolute paths. Create a new one instead.
- Do not commit `.venv` or `.env`.
- Do not update system packages with `pip`. Use `apt`.

## With uv (faster)

```bash
uv venv
```

```bash
uv pip install -r requirements.txt
```
