# Updates, kernel and reboot

## Update packages

```bash
sudo apt update
```

```bash
apt list --upgradable
```

```bash
sudo apt upgrade
```

## Is a reboot needed?

```bash
cat /var/run/reboot-required
```

If the file does not exist, no reboot is needed. Otherwise, at a quiet time:

```bash
sudo reboot
```

After the reboot, check the app and the kernel.

```bash
systemctl status <app>
```

```bash
uname -r
```

If the kernel is still old:

```bash
sudo apt install --install-recommends linux-generic
```

## OS upgrade

```bash
lsb_release -a
```

Upgrade only when support is ending. Take a snapshot first and keep a second SSH session open.

```bash
sudo do-release-upgrade
```
