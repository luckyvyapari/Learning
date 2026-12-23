# SSL certificate (certbot)

```bash
sudo certbot certificates
```

The expiry date must be in the future. Check that renewal is automatic.

```bash
systemctl is-enabled certbot.timer
```

```bash
systemctl is-active certbot.timer
```

```bash
sudo certbot renew --dry-run
```

If the timer is off:

```bash
sudo systemctl enable --now certbot.timer
```

Usual causes of a failed dry run: port 80 closed, Nginx configuration error, DNS problem.

```bash
sudo nginx -t
```

A snap install of certbot uses `snap.certbot.renew.timer` in place of `certbot.timer`.
