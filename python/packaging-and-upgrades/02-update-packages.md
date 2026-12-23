# Update packages safely

## Keep two files

| File | Holds | Who edits it |
|---|---|---|
| `requirements.in` | Only the packages you use, such as `fastapi` | You |
| `requirements.txt` | Exact versions of everything | The tool |

## Update to the latest versions

1. Back up the list.

```bash
cp requirements.txt requirements-backup.txt
```

2. Make a new list with the latest versions.

```bash
uv pip compile requirements.in -o requirements.txt --upgrade
```

3. Read what changed. A new major version can break your code.

```bash
diff requirements-backup.txt requirements.txt
```

4. Install exactly that list (this also removes packages not in it).

```bash
uv pip sync requirements.txt
```

5. Test.

```bash
uv pip check
```

```bash
python -m pytest
```

Then restart the application and try a real request.

## Update one package only

```bash
uv pip compile requirements.in -o requirements.txt --upgrade-package <package>
```

## Security check

```bash
uvx pip-audit -r requirements.txt --no-deps --disable-pip
```

## Without uv

```bash
python -m pip list --outdated
```

```bash
python -m pip install --upgrade <package>
```

```bash
python -m pip freeze > requirements.txt
```

Update a few packages at a time. Updating everything at once makes the broken one hard to find.

## Rollback

Put the old list back, then sync.

```bash
cp requirements-backup.txt requirements.txt
```

```bash
uv pip sync requirements.txt
```
