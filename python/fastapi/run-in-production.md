# Run FastAPI on a server

```text
internet -> Nginx (HTTPS, port 443) -> Uvicorn (127.0.0.1:8000) -> FastAPI
```

Use `systemd`, not `nohup`. It restarts the app after a crash or a reboot and keeps the logs.

## Service file

`/etc/systemd/system/<app>.service`

```ini
[Unit]
Description=<app> API
After=network.target

[Service]
User=<user>
WorkingDirectory=<project-folder>
ExecStart=/home/<user>/venvs/<app>-current/bin/uvicorn api:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

`api:app` means the object `app` in `api.py`. The app can read secrets from `<project-folder>/.env`; limit who can read that file.

```bash
sudo systemctl daemon-reload
```

```bash
sudo systemctl enable --now <app>
```

## Daily commands

```bash
systemctl status <app>
```

```bash
journalctl -u <app> -n 100 --no-pager
```

```bash
sudo systemctl restart <app>
```

## Checklist

- [ ] Uvicorn listens on `127.0.0.1` only
- [ ] A health endpoint answers
- [ ] Token or login on private endpoints
- [ ] Time limits on slow work
- [ ] Secrets in environment, not in code
