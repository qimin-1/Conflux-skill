# Deployment Status

> This file contains sensitive server information. Never upload to the server; never distribute with the project (`working-rules-skill` §10.1 / §10.3.1).
> Exclude via `.gitignore` and `.dockerignore`.

## Server Info
- Public IP / domain:
- SSH connection: port / username / key path (**never store passwords or secret keys**)
- Server OS and version: e.g., Ubuntu 22.04
- Other projects already deployed on this server: (list them to prevent port/service collisions)

## Project Deployment Info
- Deploy path: e.g., /var/www/myproject
- Web server: Nginx / Apache + config file path
- Project port:
- Process manager: pm2 / systemd / supervisor + service name
- Database: type, version, location (**no passwords**)

## Runtime Environment and Isolation
- Deployment type: bare / Docker container / virtualenv venv / conda
- Docker (if used): version, container name, image name, docker-compose path, volume mounts, port mappings, restart policy
- Virtualenv (if used): path, Python / Node version
- Dependency management: lockfile + manifest paths

## Upload Command History (Secret-Free Parameterized Templates Only)
```bash
scp -r <Desktop>/<project>/dist/* root@203.0.113.10:/var/www/myproject/dist/
# 203.0.113.10 is an RFC 5737 documentation IP — replace with confirmed non-secret destination;
# resolve authentication from approved secret store, never persist secrets here.
```

## Current Security State
- SSL certificate: installed? / domain / expiry / auto-renewal?
- Firewall: enabled? / verified SSH port + allowed ports
- SSH security: password login disabled? / root login disabled?
- Fail2ban: installed? running? whitelist verified?

## Change History
### [YYYY-MM-DD]
- What changed:
- Why:
- Commands executed:
- Post-change live verification result:
