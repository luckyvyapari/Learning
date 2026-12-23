# Python packages, Python version and Playwright

Replace `<user>`, `<project-folder>`, `<old-version>` and `<new-version>` with your values.

Activate the virtual environment before you use `pip`. The prompt must start with `(myenv)`. If it does not, `pip` uses the system Python.

```bash
source /home/<user>/myenv/bin/activate
```

Contents: [Run the application](#1-run-the-application) · [pip-audit](#2-python-pip-audit) · [Python version](#3-python-virtual-environment) · [Package update](#4-python-package-update) · [Playwright](#5-playwright-upgrade)

## 1. Run the application

Use this after a server restart, a Python upgrade or a package upgrade, or when the application does not run.

### How to do

```bash
cd <project-folder>
```

```bash
source /home/<user>/myenv/bin/activate
```

Use one of these commands. To discard the output (recommended):

```bash
nohup myenv/bin/fastapi run api.py > /dev/null 2>&1 &
```

To keep the output in a file, for example to find an error:

```bash
nohup myenv/bin/fastapi run api.py > output.txt 2>&1 &
```

| Part | Job |
|---|---|
| `nohup` | Keeps the application running after you log out or close SSH |
| `> /dev/null` | Deletes the normal output |
| `> output.txt` | Writes the normal output to a file. `>>` adds to the file |
| `2>&1` | Sends the error output to the same place |
| `&` | Runs in the background |

### How to verify

```bash
pgrep -af "fastapi run"
```

```bash
curl -I http://localhost:8000
```

The first command must show the process. Any HTTP status code means that the application runs.

### How to stop

Stop the application before you start it again. Two instances cannot use the same port.

```bash
pkill -f "fastapi run"
```

## 2. Python pip-audit

Expected: 0 vulnerable packages.

**Problem:** some packages have known security vulnerabilities.

### How to do

Find the vulnerabilities. If there is none, stop here.

```bash
pip-audit
```

Fix them.

```bash
pip-audit --fix
```

Update `requirements.txt` (go to its folder first).

```bash
pip freeze > requirements.txt
```

If Playwright was updated, install the matching browser ([section 5](#after-a-package-update)). Restart the application.

### How to verify

```bash
cat requirements.txt
```

```bash
pip check
```

```bash
pip-audit
```

`pip check` must show `No broken requirements found`. `pip-audit` must show no vulnerability.

## 3. Python virtual environment

Expected: the latest Python version.

**Problem:** the virtual environment uses an old Python version.

### How to do

1. Update pyenv and install the new version.

```bash
cd ~/.pyenv && git pull
```

```bash
pyenv install --list | grep "<new-version>"
```

```bash
pyenv install <new-version>
```

2. Back up the current virtual environment.

```bash
cp -r /home/<user>/myenv /home/<user>/myenv_backup_<old-version>
```

```bash
ls /home/<user>/ | grep myenv
```

3. Replace the virtual environment.

```bash
rm -rf /home/<user>/myenv
```

```bash
~/.pyenv/versions/<new-version>/bin/python -m venv /home/<user>/myenv
```

```bash
source /home/<user>/myenv/bin/activate
```

4. Install the packages (go to the folder with `requirements.txt` first).

```bash
pip install -r requirements.txt
```

```bash
pip install uvicorn
```

```bash
pip install python-dotenv
```

5. Start the application ([section 1](#1-run-the-application)).

### How to verify

```bash
~/.pyenv/versions/<new-version>/bin/python --version
```

```bash
/home/<user>/myenv/bin/python3 --version
```

Both must show the new version.

## 4. Python package update

**Problem:** packages are not at the latest version.

> **Warning:** this updates all outdated packages, including major versions. A major version can change how a package works. Read the dry run (step 3) before you update, and test after the update.

### How to do

1. Back up the package list.

```bash
pip freeze > requirements-backup.txt
```

2. Show the outdated packages. If the list is empty, stop here.

```bash
pip list --outdated
```

3. Do a dry run. This does not change the packages.

```bash
pip list --outdated --format=json | python -c "import sys,json; print(' '.join(p['name'] for p in json.load(sys.stdin)))" | xargs -r python -m pip install --upgrade --dry-run
```

4. If the dry run shows no error, update.

```bash
pip list --outdated --format=json | python -c "import sys,json; print(' '.join(p['name'] for p in json.load(sys.stdin)))" | xargs -r python -m pip install --upgrade
```

5. Update `requirements.txt` (go to its folder first).

```bash
pip freeze > requirements.txt
```

6. If Playwright was updated, install the matching browser ([section 5](#after-a-package-update)). Restart the application.

### How to verify

```bash
pip check
```

```bash
pip list --outdated
```

`pip check` must show `No broken requirements found`. The outdated list must be empty (a package can stay if another package needs its older version). Then verify the application and test a few websites.

### Rollback (only if the application does not work)

```bash
pip install -r requirements-backup.txt
```

Restart the application. The rollback does not remove packages that the update added. For an exact copy of the old environment, use the backup from section 3.

## 5. Playwright upgrade

### Upgrade to a specified version

1. Back up the package list.

```bash
python -m pip freeze > ~/requirements_before_playwright_upgrade.txt
```

2. Install the new version.

```bash
python -m pip install playwright==<new-version>
```

3. Replace the browsers.

```bash
python -m playwright uninstall --all
```

```bash
python -m playwright install --with-deps chromium
```

Verify: both commands must show the new version. Then test a few websites.

```bash
python -m pip show playwright | grep Version
```

```bash
grep playwright requirements.txt
```

### After a package update

Use this only if the Playwright version changed in section 2 or 4.

1. Download the matching browser. If `playwright` is not in the PATH, use `python -m playwright`.

```bash
playwright install chromium
```

2. If Chromium does not start, install the system libraries (can need sudo).

```bash
playwright install-deps chromium
```

3. Check that the browser starts. The output must show `OK` and the browser version.

```bash
python - <<'PY'
import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox'])
        print('OK', b.version)
        await b.close()
asyncio.run(m())
PY
```

4. Check the dependencies and restart the application.

```bash
pip check
```
