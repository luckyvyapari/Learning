# Upgrade Python on a server

Do not replace the old environment. Build a new one beside it and switch a link.

```text
~/venvs/<app>-<old-version>
~/venvs/<app>-<new-version>
~/venvs/<app>-current  ->  one of the two
```

## Steps

1. Update pyenv (git install) and install Python.

```bash
git -C ~/.pyenv pull
```

```bash
pyenv install <new-version>
```

2. Create the new environment.

```bash
~/.pyenv/versions/<new-version>/bin/python -m venv ~/venvs/<app>-<new-version>
```

3. Install the packages.

```bash
~/venvs/<app>-<new-version>/bin/python -m pip install -r <project-folder>/requirements.txt
```

4. Test with the new environment.

```bash
~/venvs/<app>-<new-version>/bin/python -m pip check
```

If the app uses Playwright, install its browser too (guide 04).

5. Switch the link and restart.

```bash
ln -sfn ~/venvs/<app>-<new-version> ~/venvs/<app>-current
```

```bash
sudo systemctl restart <app>
```

## Verify

```bash
~/venvs/<app>-current/bin/python --version
```

```bash
curl -I http://127.0.0.1:8000
```

## Rollback

```bash
ln -sfn ~/venvs/<app>-<old-version> ~/venvs/<app>-current
```

```bash
sudo systemctl restart <app>
```

Delete the old environment only after some days without problems.
