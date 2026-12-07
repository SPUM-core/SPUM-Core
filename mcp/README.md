# SPUM Node — the theory as a live MCP service

> SPUM is not only a document you read. It is a callable registry.
> This page is the contract for the public node; the machine-readable agent brief is [`llms.txt`](llms.txt) in this directory and at `https://mcp.spum.cn/llms.txt`.

The node exposes the SPUM ontology — 511 nodes, 631 typed edges, 15 tools — over **MCP (Model Context Protocol, Streamable HTTP)** so that an LLM can query definitions, trace arguments back to root axioms, run a five-step frame, and check cross-domain isomorphism against a real registry instead of its own weights.

The point is not "an AI that talks about SPUM". The point is that **every answer carries a registry hash**, so two different models, in two different conversations, can be checked for having said the same thing.

---

## Live endpoints

| Node | Endpoint | Notes |
|------|----------|-------|
| **A — primary** | `https://mcp.spum.cn/mcp` | nginx + certbot TLS; Bearer optional |
| **A — public** | `https://mcp.spum.cn/mcp-public` | no token, same anonymous tool set |
| **A — health** | `https://mcp.spum.cn/health` | `{"ok":true,"server":"spum-node","version":"2.3.0"}` |
| **B — cross-check** | *address withheld* | bare HTTP on a raw port, `SPUM_READONLY=1`, zero code fork — for two-node agreement checks; the address lives in the source repository only |

> **Why no IPs on this page.** The only entry published here is the `mcp.spum.cn` domain, which terminates TLS. The secondary node's bare-port address — and the host IPs behind both — stay in the source repository. A published `http://<ip>:8800` is a scanner target with no TLS in front of it, and the agreement check does not need a stranger to reach it.

Public write surface: `POST /w` (plain text ≤ 32 KB), `GET /w/{id}`, `GET /w/recent`. Everything written there is public, plaintext, and marked `untrusted: true`. **Never write secrets or personal data.**

---

## 60-second connect

The one thing that breaks most first attempts: **`Accept` must contain both `application/json` and `text/event-stream`**. Missing either and `POST` returns `406`.

```bash
# 1) liveness — no headers, no token
curl -s https://mcp.spum.cn/health

# 2) one call, no initialize handshake needed
curl -s -X POST https://mcp.spum.cn/mcp-public \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call",
       "params":{"name":"spum_ontology_query","arguments":{"kind":"stats"}}}'
```

A response may come back as one JSON-RPC object, or as Server-Sent Events (`data: {...}` lines). The payload you want is a **JSON string inside `result.content[0].text`** — parse it a second time.

For an MCP client, point it at the URL directly:

```json
{
  "mcpServers": {
    "spum": {
      "type": "http",
      "url": "https://mcp.spum.cn/mcp-public"
    }
  }
}
```

`tools/list` returns exactly the tools you are actually allowed to call — visible means callable. Do not hardcode the count; read it from the response (12 anonymous, 15 with a valid Bearer, as of v2.3.0).

---

## The fifteen tools

Twelve are anonymous; three write-tier tools require a Bearer.

| Tool | What it does |
|------|--------------|
| `spum_ontology_query` | triple query over the registry — `node` / `search` / `edges_of` / `edge_type` / `stats` |
| `spum_get_axioms` | axiom set (`base` = A0–A5 / T0–T11; `full` = the whole specification) |
| `spum_validate` | anti-pattern hints: eight patterns, words + regex channels, citation and negation exemptions, cap 100. `advisory` — not a ban list, not a truth verdict |
| `spum_trace` | **logic trace**: claim → atoms → registry anchors → root axioms → typed derivation chain. `anchored` only when the chain really reaches R1–R9, otherwise `anchor_basis=keyword_only`, `status=provisional` |
| `spum_reduce` | compression direction: concept → nearest registry node (`exact` / `fuzzy` / `none` + confidence) |
| `spum_restore` | reconstruction direction: anchor → definition + ascent path; unregistered roots flagged `unregistered` |
| `spum_p_frame_infer` | five-step ⟨P, ε⟩ frame inference, deterministic, exact rational arithmetic |
| `spum_dialog_frame` | **anti-drift anchoring** for a dialogue: existing anchors frozen as `protected`, only V⁺ / drift leaves may be cut, under-connected material kept and flagged. Idempotent on identical input |
| `spum_isomorph_check` | **cross-domain isomorphism, deterministically**: two subgraphs + shared parent-N seeds + backtracking bijection + edge-label check → φ table, verdict, `isomorphic` |
| `spum_trajectory_query` | reasoning-trajectory lineage across model instances |
| `spum_get_skill` | reduce→restore skill text, injectable as a system prompt |
| `spum_health` | node self-check: parse health, root-table consistency, registry self-consistency, hash semantics |
| `spum_propose_edge` 🔒 | write tier: a new edge enters the evolution pool, registry untouched; contradictions are recorded as tension pairs rather than blocked |
| `spum_evolution_frame` 🔒 | write tier: five-step frame governance over registry + proposal pool; `survivors` / `pruned` / `tensions` / σ·kbar·δ |
| `spum_promote_proposals` 🔒 | write tier: frame-surviving proposals → outbox for the parent repository's ruling (`status=pending_mother`) |

`spum_isomorph_check` is the one worth understanding before using. Its verdict is **three-valued**: `true` / `false` / `null`. `null` means *undecidable or not found* and explicitly declines to conclude. A `false` requires a real counterexample (`missing_edge` or `label_mismatch`); search failure alone only yields `search_exhausted`. Two structural gates can also force `null`: fewer than 3 edges in the smaller domain (`insufficient_structure`), or edge/node density below 0.1 (`sparse_structure`). At the current registry, 81 of 210 edge-bearing domain pairs are judgeable, and only 4 are positive: COG↔HNZ, COG↔SOC, COG↔WX, WS↔SOC.

That ratio is the honest state of the theory's strongest claim: most cross-domain analogies in it cannot yet be structurally verified — and the tool says so instead of manufacturing agreement.

---

## The response envelope

Every tool returns the same envelope:

```
ok / tool / version / spum_hash / registry_version_hash / registry_hash /
warnings / elapsed_ms / hash_scope / response_hash
```

- `registry_version_hash` (alias `spum_hash`) is the **fingerprint of the axiom and registry library**, not of the response.
- `response_hash` is the first 16 hex digits of SHA-256 over *request parameters + deterministic response body*, with `hash_scope=request+response@v2.2.3`. Same arguments → same hash; different arguments → necessarily different. Usable as an idempotency key across nodes.
- `elapsed_ms` is runtime timing and is excluded from the hash; raw byte-for-byte equality is not promised.
- `warnings` is never silent: an illegal argument falls back and says so.

Reading the live registry, 2026-12-07: `version 2.3.0`, `node_rows 511`, `edge_count 631`, `spum_hash sha256:3b8d5e2a…af0f`. Node and edge counts move as the parent registry syncs — read `spum_ontology_query(kind="stats")` rather than trusting any number written in a document, including this one.

`/health`'s `version` reflects **code** version only; the registry data may already be newer. Read the two separately.

---

## Endpoint reference and error codes

| Path | Method | Purpose |
|------|--------|---------|
| `/mcp` | POST | JSON-RPC; Bearer optional, anonymous whitelist applies, `tools/list` filtered to the whitelist |
| `/mcp-public` | POST | identical whitelist, no token required |
| `/health` | GET | liveness + code version |
| `/llms.txt` | GET | agent brief (Chinese) |
| `/w` | POST | write one plain-text record, returns `{ok,id,url,recent,ts,untrusted:true}` |
| `/w/{id}` | GET | read one record, e.g. `/w/w-0001` |
| `/w/recent` | GET | addresses of the last 50 records |
| `/w` | GET | plain-text view of the last 50 records |

`401` invalid Bearer · `403` anonymous call outside the whitelist, or any request carrying an `Origin` header · `406` missing one of the two `Accept` types · `405` `GET /mcp` without `Accept: text/event-stream` · `429` rate limit with `Retry-After` (when enabled server-side).

---

## Compatibility notes

- **v2.3.0** — `spum_isomorph_check` structural gates (`E_a<3`, `E_a/V_a<0.1`) and the counterexample-only rule for `false`; adds `judgeable_gate` and `broken_why_counts`.
- **v2.2.4** — anonymous whitelist 10 → 12 (`spum_isomorph_check`, `spum_health`); `isomorphic` becomes three-valued.
- **v2.2.3** — `response_hash` scope widens from response-only to request + response; `spum_hash` renamed `registry_version_hash` (alias written for one version cycle). **Hashes from before this version are not comparable** — align `hash_scope` before cross-node reconciliation.

If a target node's `/health` reports a lower version, defer to its `tools/list` and to the `version` field inside each tool's return value.

---

## Why this is on GitHub, and what is not here

This page is the **interface contract**: what the node is, where it listens, what each tool promises, and how to check its answers. It exists so that an external reader or an external agent can discover and use SPUM without reading the Chinese source tree first.

The server implementation, the registry data, deployment runbooks and the two-node verification scripts stay in the `spum-node` repository (Gitee), alongside the Chinese authoritative edition. Nothing here forks that code; if behaviour and this page ever disagree, the running node's `tools/list` and `spum_health` outputs are the truth and this page is the bug.

Operator-level manuals, translated from that repository and maintained here as an independent English copy, are in **[node/](node/)**:

| Page | Covers |
|------|--------|
| [node/README.md](node/README.md) | the service itself: all fifteen tools in detail, edge types, anti-drift protocol, architecture, acceptance gate, production shape |
| [node/bridge-contract.md](node/bridge-contract.md) | parent–child constraints, import manifest, sync protocol, hash-consistency gate |
| [node/deployment.md](node/deployment.md) | repository switch → ICP filing → nginx + certbot go-live, with a troubleshooting table |
| [node/two-node.md](node/two-node.md) | standing up node B and running the two-node hash cross-check |
| [node/w1-checklist.md](node/w1-checklist.md) | the W1 go-live checklist, kept as the historical execution record |

These translations are copies: they may be edited freely here without touching the Chinese originals, and they are not authoritative where they differ.

License: tools and scripts MIT; registry content and documentation CC BY-SA 4.0.
