# Disk space

```bash
df -h /
```

Find the largest folders.

```bash
sudo du -xh / --max-depth=1 2>/dev/null | sort -h | tail -n 10
```

Free space.

```bash
sudo apt clean
```

```bash
sudo apt autoremove
```

```bash
sudo journalctl --vacuum-time=7d
```

Read the `autoremove` list before you say yes. Delete old backups and log files only after you check what they are.

Verify with `df -h /`.
