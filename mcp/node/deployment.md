# spum-node deployment runbook — repository split + HTTPS domain go-live

> Chinese original (authoritative, not mirrored here): Gitee `space-particle-universe-model/spum-node`.
> **Masked**: `<node-a-ip>` stands for the VPS public IP; the concrete value is in the source repository.

> Applies to: Tencent Cloud mainland VPS (current <node-a-ip>, internal beta shape `http://<node-a-ip>:8800/mcp`)
> Target shape: `https://mcp.spum.cn/mcp`, nginx + certbot TLS, backend on loopback and never exposed raw.
> Domain: **spum.cn** (registered 2026-10-25, the brand frontage); the MCP node uses the subdomain `mcp.spum.cn`.
> Hard constraint: port 80 on the VPS is already taken by nginx (Qingnang), so this plan reuses the existing nginx,
>         adds a 443 vhost for mcp.spum.cn, and signs the certificate in certbot webroot mode (HTTP-01 has zero obstacles).

## Domain plan (one ICP filing covers every subdomain)

```
spum.cn              frontage homepage (reserved, future SPUM theory portal)
├── mcp.spum.cn      MCP node (the target of this go-live)
├── docs.spum.cn     reserved: documentation/tutorial site
├── qingnang.spum.cn reserved: Qingnang
└── *.spum.cn        grows with the project
```

---

## Phase 1: repository switch (can be done now, no domain needed)

### 1. Install the new repository on the VPS

```bash
cd /opt
# Stop the old service (it runs from the old /opt/spum-core path and its unit is also called spum-node.service — back it up before overwriting)
sudo systemctl stop spum-node 2>/dev/null || true
sudo cp /etc/systemd/system/spum-node.service /etc/systemd/system/spum-node.service.old 2>/dev/null || true

git clone <Gitee repository URL> spum-node
cd spum-node
# Data is committed with the repo (bridge/exchange/inbox/); no spum-core installation needed
# allow_hosts is preconfigured for both the IP and the domain form; no edit needed
sudo cp deploy/spum-node.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now spum-node
journalctl -u spum-node -f        # once you see "listening on http://127.0.0.1:8800/mcp" it is up
```

### 2. Dependencies and acceptance

```bash
pip3 install mcp uvicorn          # runtime dependencies for serving (selftest needs none)
python3 -m spum_node.server selftest=1        # pure-stdlib self-test, T1-T6 all PASS
python3 scripts/smoke_mcp_stdio.py           # stdio smoke
python3 scripts/smoke_mcp_http.py            # HTTP smoke (starts 8807 locally for the test)
python3 scripts/mcp_client_e2e.py http://<node-a-ip>:8800/mcp   # public real-machine E2E
```

### 3. Rollback plan

Old and new units share the name `spum-node.service`, so switching back relies on the `.old` backup:

```bash
sudo systemctl disable --now spum-node
sudo cp /etc/systemd/system/spum-node.service.old /etc/systemd/system/spum-node.service
sudo systemctl daemon-reload
sudo systemctl enable --now spum-node     # the old /opt/spum-core path
```

Once the new repository has run stably for ≥ 3 days, delete the old `mcp_server.py` and `spum-node.service` under /opt/spum-core (already marked DEPRECATED on the parent side).

---

## Phase 2: ICP filing (start as soon as identity verification passes; about 1–2 weeks)

### 0. DNS preconfiguration (can be added right after verification; does not affect the filing)

Domain console → DNS records → add two A records (before filing, DNS resolution itself is not blocked — only 80/443 access is; adding them early is harmless):

| Host | Type | Value | Purpose |
|------|------|-------|---------|
| `@` | A | <node-a-ip> | frontage homepage (reserved) |
| `mcp` | A | <node-a-ip> | MCP node |

### 1. Submit the filing

- Tencent Cloud console → "ICP 备案" → subject: individual → site content described truthfully as "technical services / API endpoints"
- Server: select this VPS (the filing service code is free to request in the console, with a per-machine quota)
- The domain must first complete **identity verification** (the current state) before the filing can be submitted
- Review rhythm: Tencent Cloud initial review 1–2 days → bureau final review 5–20 days
- During the filing the node keeps serving on the raw IP port; the live service is unaffected

---

## Phase 3: nginx HTTPS go-live (can be completed the day the filing passes)

> ⚠️ Hard constraint: port 80 on the VPS is taken by nginx (Qingnang) — **do not reuse Qingnang; add a new
> 443 vhost for mcp.spum.cn inside the same nginx**. Qingnang's configuration is untouched, and the
> certificate uses certbot webroot mode (nginx already owns port 80 → HTTP-01 validation has zero obstacles).

### 1. Pre-checks (all required)

- [x] nginx installed (Qingnang uses it; skip)
- [x] certbot + python3-certbot-nginx installed (Qingnang should need them too): `sudo apt list --installed | grep certbot`
- [ ] Tencent Cloud security group allows 80 + 443 (TCP)
- [ ] DNS A record in effect: `dig +short mcp.spum.cn` returns <node-a-ip>
- [ ] ICP filing passed (an unfiled domain resolving to a mainland IP gets 80/443 blocked by Tencent Cloud)
- [ ] The webroot path Qingnang's certbot uses is known (e.g. `/var/www/html`)

### 2. systemd whitelist (preconfigured; just confirm)

Behind the nginx reverse proxy the backend receives the **domain** rather than the IP in the Host header — the unit file's `allow_hosts=mcp.spum.cn,<node-a-ip>` already carries both forms, so the switch needs zero changes. If the unit was edited by hand, confirm the domain is included and then `sudo systemctl daemon-reload && sudo systemctl restart spum-node`.

### 3. W1 authentication + nginx vhost configuration

> Site plan §7.4: unauthenticated means guaranteed to be scanned, so **Bearer becomes mandatory from W1**. `deploy/nginx_mcp.conf`
> is preconfigured with Bearer regex authentication (nginx auth_request approach, equivalent to the Caddyfile's header_regexp):
> `/health` is key-free, `/mcp*` requires Bearer.

```bash
# 3a. Generate the first three keys (displayed only, never written to disk — copy and save them immediately)
python3 deploy/gen_keys.py 3
#   1. sk-spum-xxxxxxxxxxxxxxxx
#   2. sk-spum-yyyyyyyyyyyyyyyy
#   3. sk-spum-zzzzzzzzzzzzzzzz

# 3b. Install the nginx vhost (adjust the path to your nginx layout)
#     sites-enabled style:
sudo cp deploy/nginx_mcp.conf /etc/nginx/sites-available/mcp.spum.cn
sudo ln -sf /etc/nginx/sites-available/mcp.spum.cn \
            /etc/nginx/sites-enabled/mcp.spum.cn
#     or conf.d style:
# sudo cp deploy/nginx_mcp.conf /etc/nginx/conf.d/mcp.spum.cn.conf

# 3c. Replace the two /var/www/html occurrences in nginx_mcp.conf with the webroot path Qingnang's certbot uses
#     (grep for the "root" line and change the path)

# 3d. Syntax check + pre-enable (no certificate yet, so 443 will error; nginx -t only checks syntax, not certificates)
sudo nginx -t
# → "nginx: the configuration file /etc/nginx/nginx.conf syntax is ok"

# 3e. Request the Let's Encrypt certificate (the certbot nginx plugin rewrites ssl_certificate automatically)
sudo certbot --nginx -d mcp.spum.cn --agree-tos -m <your email> --redirect
#     or pure webroot mode (if Qingnang's certbot lacks the nginx plugin):
# sudo certbot certonly --webroot -w /var/www/html -d mcp.spum.cn --agree-tos -m <email>

# 3f. Take effect
sudo nginx -t && sudo systemctl reload nginx
#     automatic renewal: certbot ships a timer; confirm `sudo systemctl status certbot.timer` shows running
```

> The keys are naturally compatible with the `/_mcp_auth` location regex in `nginx_mcp.conf`,
> `^Bearer sk-spum-[A-Za-z0-9_-]{8,}$` — generated keys work with no nginx change.
> If a key leaks, rerun `gen_keys.py` for a new batch, replace the regex in nginx_mcp.conf and reload.
> The W1 stage is three keys, invitation-only, no rate limiting yet; before opening registration add
> nginx rate_limit or an application-layer token bucket per §7.4.

### 4. Real-machine HTTPS acceptance (the go-live gate)

```bash
# 4a. Health probe (should be 200 without a key)
curl -s -o /dev/null -w "%{http_code}" https://mcp.spum.cn/health    # → 200

# 4b. Authentication in effect (should be 401 without a key)
curl -i -s -X POST https://mcp.spum.cn/mcp -H "Content-Type: application/json" -d '{}'
# → HTTP/1.1 401 Unauthorized

# 4c. E2E with a key (full lifecycle PASS)
python3 scripts/mcp_client_e2e.py https://mcp.spum.cn/mcp \
  --header "Authorization: Bearer sk-spum-<key generated in 3a>"
# expected: server: spum-node v0.4.1 | tools: [...9...] | CLIENT E2E PASS
```

Certificate verification:

```bash
curl -vI https://mcp.spum.cn/ 2>&1 | grep -E "issuer|subject"
# issuer should be Let's Encrypt; the certbot timer renews roughly every 60 days
```

### 5. Wrap-up

- [ ] Point client configuration (Trae/Claude etc.) at `https://mcp.spum.cn/mcp` with the Authorization header set
- [ ] Update tutorial §7 with the actual nginx + certbot record
- [ ] Delete the old copy under /opt/spum-core (rollback window closed)
- [ ] Remove the old spum-node.service

---

## Troubleshooting

| Symptom | Root cause | Action |
|---------|-----------|--------|
| E2E 421 Misdirected Request | Host header not whitelisted | add the current Host to allow_hosts (both domain and IP forms) |
| E2E 401 Unauthorized | no key, or key does not match the regex | `--header "Authorization: Bearer sk-spum-<key>"`; the key needs ≥8 chars of [A-Za-z0-9_-] |
| /health also returns 401 | the nginx auth_request location is not isolated | confirm `location = /health` in nginx_mcp.conf **does not** go through auth_request; only `location /mcp` does |
| certbot issuance times out | 80/443 not allowed / DNS not in effect / unfiled | check the §3.1 pre-checks one by one; confirm the webroot path matches Qingnang's |
| nginx -t syntax error | typo in the sites-available/conf.d path / duplicate server_name | comment out the mcp.spum.cn block first, then add back piece by piece |
| tools/list empty although connected | client does not parse SSE frames | confirm json=1 (on by default) |
| selftest reports missing data | inbox not committed with the repo | `git pull`; locally run `scripts/sync_from_core.py` |
| inference results differ between two runs | should not happen (deterministic engine) | report to spum-core with the selftest output (conflict-report) |
