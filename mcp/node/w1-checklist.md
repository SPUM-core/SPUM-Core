# W1 go-live checklist — mcp.spum.cn domain + authentication + E2E

> Chinese original (authoritative, not mirrored here): Gitee `space-particle-universe-model/spum-node`.
> **Masked**: host IPs appear as `<node-a-ip>` in this public copy; the concrete value is in the source repository.

> **Nature**: every software artifact already exists locally (nginx_mcp.conf / service / key script / E2E script);
> this checklist is the handover document for **the author to execute in order on the VPS and the cloud console**.
> **Hard constraint**: port 80 on the VPS is taken by nginx (Qingnang) — **do not reuse Qingnang; add a vhost inside the same nginx**,
>          signing with certbot webroot mode (HTTP-01 has zero obstacles). Qingnang's configuration is untouched.
> **Local verification boundary**: this box has no nginx, no mcp SDK and no SSH channel, so
> `nginx -t`, certbot, real-machine E2E and VPS operations were not executed here — they are delivered as a checklist to be ticked off item by item.
>
> Server: `<node-a-ip>` (Tencent Cloud Shanghai) | target endpoint: `https://mcp.spum.cn/mcp`
> Version at the time of writing: spum-node **v0.4.1 / 9 tools** (production then still ran v0.3.0 / 5 tools, upgraded in the same pass)
> *Historical record: the node has since advanced to v2.3.0 / 15 tools. This checklist is kept verbatim as the W1 execution record; for current values see `/health` and `tools/list`.*

---

## A. Cloud console (Tencent Cloud)

- [ ] **A1 DNS**: in DNSPod add an A record `mcp` → `<node-a-ip>`, TTL 600
  - verify: `dig +short mcp.spum.cn` returns that IP (checkable locally; continue only after DNS is in effect)
- [ ] **A2 Security group**: open TCP **80** (required for the ACME HTTP-01 challenge) + **443**; keep 22
  - 80 closed = Caddy's certificate signing hangs silently (the pit recorded in tutorial 01 §7)
- [ ] **A3 Confirm filing status**: spum.cn's ICP filing is valid (闽ICP备2026046150号-1); subdomains need no separate filing

## B. VPS — code and service upgrade

- [ ] **B1 Pull v0.4.1**: `cd /opt/spum-node && git pull` (confirm `SERVER_VERSION=0.4.1`, 9 tools)
  - if production still runs the old repository path `/opt/spum-core`, do the repository switch from phase 1 of `deploy/README.md`
- [ ] **B2 Dependencies**: `pip3 install -U mcp uvicorn` (needed for E2E and serve)
- [ ] **B3 Server self-test**: `python3 -m spum_node.server selftest=1` → 53/53 PASS
- [ ] **B4 systemd unit**: confirm `/etc/systemd/system/spum-node.service` has
  `allow_hosts` containing `mcp.spum.cn,<node-a-ip>`, module name `spum_node.server`, directory `/opt/spum-node`
  ```bash
  sudo cp deploy/spum-node.service /etc/systemd/system/
  sudo systemctl daemon-reload && sudo systemctl restart spum-node
  journalctl -u spum-node -f    # "listening on http://127.0.0.1:8800/mcp" means it is up
  ```

## C. VPS — nginx vhost + certbot certificate

- [ ] **C1 Preconditions**: Qingnang's nginx is running (`systemctl status nginx` active), certbot installed
  (`sudo apt list --installed | grep certbot`); the webroot path Qingnang's certbot uses is known (e.g. `/var/www/html`)
- [ ] **C2 Generate keys**: `python3 deploy/gen_keys.py 3` → **copy and save immediately**, 3 keys,
  assigned as: author's own / planet beta testers / E2E script. Never written to disk, never committed to git
- [ ] **C3 Install the nginx vhost**:
  ```bash
  # sites-enabled style (Ubuntu/Debian default):
  sudo cp deploy/nginx_mcp.conf /etc/nginx/sites-available/mcp.spum.cn
  sudo ln -sf /etc/nginx/sites-available/mcp.spum.cn /etc/nginx/sites-enabled/mcp.spum.cn
  # replace the two /var/www/html occurrences in nginx_mcp.conf with the webroot path confirmed in C1
  sudo nginx -t     # → syntax is ok
  ```
- [ ] **C4 Sign the certificate** (certbot rewrites ssl_certificate and adds the 80→443 redirect):
  ```bash
  sudo certbot --nginx -d mcp.spum.cn --agree-tos -m <your email> --redirect
  # or pure webroot: sudo certbot certonly --webroot -w <webroot path> -d mcp.spum.cn
  ```
- [ ] **C5 Take effect**: `sudo nginx -t && sudo systemctl reload nginx`
  - renewal: `sudo systemctl status certbot.timer` → active (automatic, no manual step)

## D. Acceptance gate (W1 is complete only when all three pass)

- [ ] **D1 Health probe**: `curl -s -o /dev/null -w "%{http_code}" https://mcp.spum.cn/health` → `200`
- [ ] **D2 Authentication in effect**: keyless `/mcp` POST → `401`
  ```bash
  curl -i -s https://mcp.spum.cn/mcp -X POST -H "Content-Type: application/json" -d '{}'
  ```
- [ ] **D3 Official SDK E2E**: full lifecycle with a key → `CLIENT E2E PASS`
  ```bash
  python3 scripts/mcp_client_e2e.py https://mcp.spum.cn/mcp \
    --header "Authorization: Bearer sk-spum-<key from C2>"
  ```
  expected: `server: spum-node v0.4.1` / `tools: [...9...]` / `CLIENT E2E PASS`
- [ ] **D4 Inspector manual review** (optional): `npx @modelcontextprotocol/inspector`
  → Streamable HTTP + URL + Authorization Header; seeing 9 tools means it works

## E. Wrap-up

- [ ] **E1 Evidence ledger**: append a "W1 MCP domain acceptance PASS" entry to `SPUM-PROJECT/00_项目总控/证据台账.md`
  (date, endpoint, version, D1-D3 output summary)
- [ ] **E2 Client switch**: change Trae / Claude and other client configs to `https://mcp.spum.cn/mcp` + Bearer key
- [ ] **E3 Rollback window**: delete the old `/opt/spum-core` copy and the old service only after ≥3 days of stable operation (not urgent)
- [ ] **E4 Public security filing**: W1 is an API endpoint only and still falls under the deferral case; file within 30 days of the W1.5 homepage going live
  (see `SPUM-PROJECT/05_法务与合规/站点备案/公安联网备案规划.md`)

---

## Failure rollback

- nginx vhost misbehaving: `sudo rm /etc/nginx/sites-enabled/mcp.spum.cn && sudo nginx -t && sudo systemctl reload nginx`
  → Qingnang is entirely unaffected; spum-node falls back to direct IP:8800 (provided the B4 unit still listens on loopback and the security group allows it)
- Service will not start: read `journalctl -u spum-node -n 50`; the usual cause is a wrong module or directory name
  (must be `spum_node.server` / `/opt/spum-node`)
- Key leaked: rerun `gen_keys.py` for a new batch, replace the regex in the `/_mcp_auth` location of nginx_mcp.conf, then
  `sudo nginx -t && sudo systemctl reload nginx`; the old key dies immediately
- certbot hangs while signing (Qingnang's webroot disturbed): confirm Qingnang is fine with `nginx -t && systemctl reload nginx`, then run
  `certbot certonly --webroot -w <correct path> -d mcp.spum.cn` separately to re-sign
