# Two-node deployment runbook — node B (Volcengine) + hash cross-check

> Chinese original (authoritative, not mirrored here): Gitee `space-particle-universe-model/spum-node`.
> **Masked**: `<node-a-ip>` stands for the primary host's public IP; the concrete value is in the source repository.

> Position: deployment material for the tutorial "Two-node hash cross-check: consistency design for an MCP semantic network".
> Node A (Tencent Cloud <node-a-ip>, mcp.spum.cn) is already in production; this document covers node B from scratch.

## 0. Two-node topology

```
                    spum-core (parent, sole theoretical authority)
                         │ git push (inbox data ships with the repo)
            ┌────────────┴────────────┐
            ▼                         ▼
   node A · Tencent Cloud · Guangzhou      node B · Volcengine · mainland
   /opt/spum-node                          /opt/spum-node
   <node-a-ip>                          <node2-ip>
   mcp.spum.cn (primary ICP entry)         node2.spum.cn (needs a Volcengine access filing)
   Caddy HTTPS · systemd                   internal beta bare port → Caddy after the access filing
            │                         │
            └────────┬────────────────┘
                     ▼
        scripts/hash_crosscheck.py (spum_hash / registry_hash cross-check gate)
```

Same code (Gitee) + same inbox data → `spum_hash` must agree → responses may be mixed across nodes.
**Let one machine touch its local data without syncing and the cross-check immediately FAILs — that is exactly the discrimination the tutorial demonstrates.**

---

## 1. Three things in the Volcengine console (web UI, 10 minutes)

1. **Get the public IP**: cloud server instance list → copy the "public IP" (written `<node2-ip>` below)
2. **Reset the password**: instance more actions → reset password → set the root password → restart the instance as prompted
3. **Open the security group**: instance → security group → add inbound rules: TCP **8800** (beta cross-check period) + TCP **22** (SSH, usually already open)

> The "built-in server page" you already have open is Volcengine's web terminal (Workbench); you can type commands there directly, equivalent to a local SSH session.

---

## 2. Deployment sequence in the web terminal (paste block by block)

### 0. Identify the distribution first (decides apt vs dnf)

```bash
cat /etc/os-release | head -2
```

### 1. Install the environment

**Ubuntu / Debian (most Volcengine default images):**

```bash
apt update && apt install -y git python3 python3-pip
pip3 install mcp uvicorn
```

**CentOS / OpenCloudOS / Rocky:**

```bash
dnf install -y git python3 python3-pip && pip3 install mcp uvicorn
```

### 2. Clone + self-test (data ships with the repo, no spum-core needed)

```bash
cd /opt && git clone https://gitee.com/space-particle-universe-model/spum-node.git
cd spum-node
python3 -m spum_node.server selftest=1        # expected: T1-T6 all PASS
```

### 3. systemd persistence (beta shape: listen on the public interface directly, for cross-checking)

```bash
# Derive a public-interface variant from the primary node's unit: host to 0.0.0.0, allow_hosts plus this machine's public IP
sudo sed "s/host=127.0.0.1/host=0.0.0.0/; s/allow_hosts=mcp.spum.cn,<node-a-ip>/allow_hosts=mcp.spum.cn,<node-a-ip>,<node2-ip>/" \
  deploy/spum-node.service | sudo tee /etc/systemd/system/spum-node.service
sudo systemctl daemon-reload
sudo systemctl enable --now spum-node
journalctl -u spum-node -n 5 --no-pager       # "listening on http://0.0.0.0:8800/mcp" means it is up
```

> ⚠ Replace `<node2-ip>` with the public IP from step 1 before pasting (both occurrences).
> ⚠ A missing local IP in the Host whitelist gets you 421 from DNS-rebinding protection — the primary node already hit this; do not repeat it.

### 4. Security-group verification + real-machine E2E (run on your local Windows box)

```powershell
cd <path-to-spum-node>
python scripts/mcp_client_e2e.py http://<node2-ip>:8800/mcp
# CLIENT E2E PASS = node B is live
```

### 5. Two-node hash cross-check (core material for tutorial two, runnable right now)

```powershell
# Replace <node2-ip> in DEFAULT_NODES of scripts/hash_crosscheck.py with the real IP, then:
python scripts/hash_crosscheck.py --deep
# expected: spum_hash / registry_hash / frame-inference fingerprint all PASS — responses may be mixed
```

---

## 3. Access filing + HTTPS (do this after the cross-check passes; it does not block the tutorial)

1. **Access filing**: Volcengine console → ICP filing → **access filing** (adding a provider; spum.cn already has a primary filing, so this is access-only, about 1–2 days) — note the primary filing is at Tencent Cloud, and an access filing does **not** cancel the original access
2. **DNS**: after the filing passes, add one A record in the domain's DNS console: host `node2` → `<node2-ip>`
3. **Caddy HTTPS**: same flow as the primary node (install Caddy → change `mcp.spum.cn` to `node2.spum.cn` in the Caddyfile → sed host back to 127.0.0.1 → open 80/443 in the security group → `hash_crosscheck.py https://node2.spum.cn/mcp --deep`)

---

## 4. Data-sync discipline (the only rule for long-term two-node operation)

```
spum-core updates rules/registry/protocol
  → run spum-node/scripts/sync_from_core.py locally
  → git commit + push (Gitee)
  → each VPS runs git pull && sudo systemctl restart spum-node
  → hash_crosscheck.py --deep re-verification PASS
```

Change one machine without pushing, or push and pull on only one, and the cross-check FAILs immediately — that is not a fault, it is the gate working.

## 5. Troubleshooting

| Symptom | Root cause | Action |
|---------|-----------|--------|
| node B responds to local curl but not from your machine | 8800 not opened in the security group | add the rule in the Volcengine console |
| E2E 421 | allow_hosts missing node B's IP | rerun the sed in §2.3, confirm `<node2-ip>` was replaced |
| cross-check spum_hash FAIL | one inbox drifted (hand-edited / missed pull) | `git status` + `git pull` on both machines; hand-editing the inbox is forbidden |
| frame fingerprint FAIL but hash PASS | engine versions differ | compare `git log -1` on both; the lagging one pulls |
| selftest reports axioms not found | incomplete clone or a stale repo cache | `rm -rf /opt/spum-node && git clone` and start over |
