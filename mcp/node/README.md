# spum-node — an MCP node for the SPUM ontology

> Chinese original (authoritative, not mirrored here): Gitee `space-particle-universe-model/spum-node`.

> Split from [spum-core](https://gitee.com/space-particle-universe-model/spum-core) as an independent service (2026-10-25; parent-separation rulings S1/S2/S3 all passed).
> It exposes the SPUM discrete-relational ontology as an MCP tool set that an LLM can discover, verify against, and call.

**Public nodes**: A primary `https://mcp.spum.cn/mcp` (nginx + certbot TLS) | B read-only cross-check (bare HTTP on a raw port, `SPUM_READONLY=1`, zero code fork — address in the source repository only)
**Open endpoints**: `/mcp-public` no key · `/health` liveness · `/w` open write · `/llms.txt` agent brief

---

## Fifteen tools (v2.3.0)

Twelve are anonymous and callable: `spum_get_axioms` · `spum_validate` · `spum_ontology_query` ·
`spum_p_frame_infer` · `spum_trajectory_query` · `spum_reduce` · `spum_restore` ·
`spum_trace` · `spum_get_skill` · `spum_dialog_frame` · `spum_isomorph_check` · `spum_health`.
The remaining three (`spum_propose_edge` / `spum_evolution_frame` / `spum_promote_proposals`) require a valid Bearer —
they write to the proposal pool or the parent outbox, and anonymous access would mean open anonymous writes.
Anonymous `tools/list` lists only those twelve (since v2.2.4) — everything you see, you can actually call.

| Tool | Function | Consistency anchor |
|------|----------|--------------------|
| `spum_dialog_frame` | **five-step frame evolution of a dialogue cluster** — existing anchors frozen as protected, only V⁺/drift leaves may be cut, under-connected material kept and flagged `under_connected`; returns components/invariants | dual hash |
| `spum_get_axioms` | axiom set query (base = A0-A5 / T0-T11, full = whole specification) | registry_version_hash |
| `spum_validate` | anti-pattern hints over eight patterns (words + patterns channels, citation and negation exemptions, compound-force-term boundaries, output capped at 100; not a ban list) | registry_version_hash |
| `spum_trace` | **logic trace**: claim → atoms → registry anchors → root axioms → typed derivation chain; `anchored` requires the chain to really reach R1–R9 | dual hash |
| `spum_ontology_query` | ontology triple query (node/search/edges_of/edge_type/stats); `stats.edge_count` is the live registry reading (631 after the 2026-11-26 sync) | registry_hash |
| `spum_p_frame_infer` | ⟨P, ε⟩ five-step frame inference (deterministic, exact Fraction arithmetic) | dual hash |
| `spum_trajectory_query` | reasoning-trajectory lineage across model instances (the memory organ current.snap) | registry_version_hash |
| `spum_reduce` | reduction (compression direction): concept → nearest registry node (exact/fuzzy/none + confidence) | registry_version_hash |
| `spum_isomorph_check` | **deterministic cross-domain isomorphism check (new in v2.1.0; three-valued verdict v2.2.4; discriminative hardening v2.3.0)**: two subgraphs + shared parent-N seeds + backtracking bijection + edge-label check → φ table / broken_edges / isomorphic. Three-valued `isomorphic: true/false/null` (null = undecidable or not found, no conclusion drawn), with `judgeable` / `judgeable_gate` / `broken_why_counts` / `sparse_warning` / `coverage` / `broken_count` (`broken_edges` detailed up to 50). **Three discriminative gates**: `E_a<3` → `insufficient_structure`, `E_a/V_a<0.1` → `sparse_structure`, and negation requires a real counterexample (`missing_edge`/`label_mismatch`), otherwise only `search_exhausted` is reported | dual hash |
| `spum_restore` | restoration (reconstruction direction): anchor → definition + ascent path; unregistered roots flagged `unregistered` | registry_version_hash |
| `spum_propose_edge` | **proposal layer (new in v2.2.0)**: free-inference entry for new edges — V⁺ into the evolution pool `bridge/evolution/proposals.jsonl`, registry untouched. Hard validation rejects bad endpoints/edge types; contradictions are not blocked but explicitly logged as tension pairs (contradiction is the engine of evolution). Idempotent deduplication; read-only nodes refuse | registry_version_hash |
| `spum_evolution_frame` | **evolution layer (new in v2.2.0)**: five-step frame governance over the superimposed "registry + proposal pool" graph. survivors may be promoted / pruned records retained (imperfection is the engine) / tensions ledger / σ·kbar·δ readings — the verifiable criterion of growing self-consistency: after repeated evolution δ falls and σ rises | registry_version_hash |
| `spum_promote_proposals` | **promotion layer (new in v2.2.0)**: frame-surviving proposal batches → outbox bridging to the parent repository for a ruling (payload + sidecar sha256, status=pending_mother). Promotion must pass the frame — free inference is not governance-free. Closes the loop once the parent merges the registry and syncs back | dual hash |
| `spum_get_skill` | the full reduce→restore skill text (injectable as a system prompt) | registry_version_hash |
| `spum_health` | **node self-check**: parse health, root-table consistency, registry self-consistency, hash semantics | dual hash |

Ontology discipline: ε is an edge set, not a scalar (inference rejects `epsilon: number`); the five phases are the water/wood/earth/metal/fire S-vector; unregistered semantics are never exposed.

**Consistency anchor semantics (v2.2.3)**: every tool returns `ok/tool/version/spum_hash/registry_version_hash/registry_hash/warnings/elapsed_ms/hash_scope/response_hash`.
`registry_version_hash` (alias `spum_hash`, kept for one version cycle) is the **library version fingerprint of the axioms and registry, not a response-content hash**;
`response_hash` is the first 16 hex digits of SHA-256 over "request parameters + deterministic response body", with `hash_scope=request+response@v2.2.3` — identical arguments agree, different arguments necessarily differ, so it works as an idempotency key.
`elapsed_ms` is runtime timing metadata, excluded from the hash; byte-for-byte identity of the raw response is not promised. An illegal argument no longer falls back silently — it always lands in `warnings`.

**Cross-version note**: before v2.2.3, `response_hash` covered the response body only, so "test" and "test2" produced the same value;
after the scope change, old hashes are not directly comparable — align `hash_scope` before reconciling across nodes (`scripts/hash_crosscheck.py`).

**Registry edge types** (7 kinds, visible via `spum_ontology_query(kind="edge_type")` or `kind="stats"`):

| Edge type | Meaning | Usage |
|-----------|---------|-------|
| `refines` | specialization/refinement (one is a concrete form of another) | the common link when reduction anchors at a root |
| `explains` | explains/reveals (A explains why B holds) | axiom → phenomenon direction |
| `derives_from` | derives from (A presupposes B) | the main edge type of `spum_restore` ascent paths |
| `requires` | depends on / requires (A holding forces B) | closure-constraint class |
| `drives` | dynamical drive (A triggers B's creation/evolution) | inter-frame propagation class |
| `extends` | extension/continuation (long-chain derivation) | sparse, cross-branch |
| `defines` | literature definition source (external text defines an internal concept) | the only external→internal direction |

The `spum_reduce` reduction protocol uses only the first five (refines/explains/derives_from/requires/drives) — the latter two are internal registry bridges that take no part in theoretical reduction.

**Dual anti-drift protocol** (v2.0): `spum_dialog_frame` handles new-node admission and exposes under-connection of existing anchors (judgement side) + `spum_reduce`/`spum_restore` handle compression–reconstruction (recovery side) — the first makes drifting propositions explicitly flagged or cut without retroactively destroying existing anchors, the second lets a concept compressed out of context be reborn from its anchor.

**Compatibility switch**: `SPUM_LEGACY_FRAME=1` restores the v0.4.3 "one layer deleted per frame" semantics (temporary switch, removed in v2.1); the default is v2.0 semantics. The `spum_hash` field is dual-written for one version cycle, then the alias is dropped.
**Security surface**: invalid Bearer → 401; anonymous (`/mcp` and `/mcp-public` share one policy) gets only the public tools — 10 in v2.2.3, 12 from v2.2.4 — with `tools/list` filtered by the same whitelist and any other method/tool → 403; any `Origin` header → 403 (DNS-rebinding protection); `SPUM_RATE_ENABLE=1` turns on the server-side token bucket (over-limit 429 + Retry-After, off by default); `/w` is capped at 32 KB with charset validation, its content is unauthenticated and plaintext-readable, and fetch responses carry `untrusted:true`.

## Quick start

```bash
pip install mcp uvicorn        # needed only to serve; selftest has zero dependencies

python -m spum_node.server selftest=1                       # pure-stdlib self-test (T1-T6)
python -m spum_node.server serve                            # stdio transport
python -m spum_node.server serve transport=streamable-http port=8800   # HTTP /mcp
```

Client wiring (Trae / Claude / any MCP client):

```json
{
  "mcpServers": {
    "spum-node": {
      "url": "https://mcp.spum.cn/mcp"
    }
  }
}
```

## Architecture: zero code coupling, data through the bridge

```
spum-core (parent · theoretical authority)
    │  bridge/exchange (sidecar sha256)
    ▼
bridge/exchange/inbox/          ← data committed with the repo; a deploy machine gets it by git pull
├── axioms/      axiom rules ×3      (spum_get_axioms / spum_hash)
├── registry/    ontology registry ×2 (spum_ontology_query / registry_hash)
├── protocol/    current.snap trajectory snapshot (spum_trajectory_query)
└── engine/      l0_discrete_reasoning frame engine (spum_p_frame_infer)
    ▼
spum_node/server.py（this node — imports nothing from spum-core）
```

- After a parent-theory update: `python scripts/sync_from_core.py` to sync + verify sidecars + git commit
- Full contract: [bridge-contract.md](bridge-contract.md); deployment and go-live: [deployment.md](deployment.md)

## Two-tier acceptance gate

| Layer | Tool | Dependency | Purpose |
|-------|------|-----------|---------|
| server self-test | `python -m spum_node.server selftest=1` | pure stdlib | CI regression |
| stdio smoke | `scripts/smoke_mcp_stdio.py` | mcp SDK | transport handshake |
| HTTP smoke | `scripts/smoke_mcp_http.py` | mcp + uvicorn | 421 whitelist regression |
| real-machine E2E | `scripts/mcp_client_e2e.py <url> [--header "K: V"]` | mcp SDK | **go-live gate** (full lifecycle) |

Any revision, machine change or redeployment counts as live only after E2E passes. Once W1 authentication is live, pass `--header "Authorization: Bearer sk-spum-<Key>"`; the script also supports unauthenticated endpoints (omit `--header`).

## Deployment (production shape)

```
client ──HTTPS 443──▶ nginx(certbot Let's Encrypt)──▶ 127.0.0.1:8800 (systemd, always on)
client ──HTTP 8800──▶ bare process (B read-only node, SPUM_READONLY=1)
```

Full steps: `.workflow/spum-node-ops.md` in the source repository (two-node operations manual: A/B parallel commands, `--deep` cross-verification, rate-limit configuration)

## License

Dual licensing, as in the parent: service code Apache 2.0; axioms and ontology data CC BY-SA 4.0; theoretical authority belongs to spum-core. See [LICENSE](../../LICENSE).
