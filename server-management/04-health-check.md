# Weekly health check

| Check | Command | Good result |
|---|---|---|
| App runs | `systemctl status <app>` | active (running) |
| App answers | `curl -I https://<domain>` | an HTTP status |
| Errors | `journalctl -u <app> -p err --since "7 days ago"` | nothing new |
| Disk | `df -h /` | below 80% |
| Memory | `free -h` | free memory available |
| Updates | `apt list --upgradable` | short or empty |
| Reboot | `ls /var/run/reboot-required` | no such file |
| Packages | `uvx pip-audit -r requirements.txt --no-deps --disable-pip` | no known vulnerabilities |
| Certificate | `sudo certbot certificates` | more than 30 days left |
