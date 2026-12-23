# Upgrade Playwright

The Python package and the browser must match. Always update both.

1. Keep the old list.

```bash
cp requirements.txt requirements-backup.txt
```

2. Set the new version in `requirements.in`, or take the latest.

```bash
uv pip compile requirements.in -o requirements.txt --upgrade-package playwright
```

```bash
uv pip sync requirements.txt
```

3. Download the matching browser.

```bash
python -m playwright install chromium
```

On a new Linux server, or if Chromium does not start, install the system libraries too (needs sudo).

```bash
python -m playwright install --with-deps chromium
```

4. Check that the browser starts. Save as `check_browser.py`.

```python
import asyncio

from playwright.async_api import async_playwright


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        print("OK", browser.version)
        await browser.close()


asyncio.run(main())
```

```bash
python check_browser.py
```

5. Restart the application and test a few real pages.

## Notes

- `python -m playwright uninstall --all` removes browsers of **all** Playwright installs on that user. Use it only to free disk space.
- Run the browser as a normal user, not root. `--no-sandbox` removes a protection; avoid it for pages you do not trust.

## Rollback

```bash
cp requirements-backup.txt requirements.txt
```

```bash
uv pip sync requirements.txt
```

```bash
python -m playwright install chromium
```
