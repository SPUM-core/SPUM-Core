# spum-node bridge contract

> Chinese original (authoritative, not mirrored here): Gitee `space-particle-universe-model/spum-node`.

> Split from spum-core on 2026-10-25 (parent-separation rulings: S1 clear module boundary ✅ / S2 independently runnable ✅ / S3 defined output ✅ — five-tool service + two-tier acceptance gate + deployment package).
> Contract schema: spum-bridge/2.0 (same precedent as qingmeng / qingnang).

## 1. Parent–child relation

```
spum-core (parent · source of truth)
├── qingmeng-engine (Qingmeng engine)
├── qingnang (Qingnang life steward)
└── spum-node (this repository · MCP node service) ← separated 2026-10-25
```

## 2. Constraints the parent places on this repository (AGENT.md separation rules)

| Constraint | How this repository complies |
|-----------|------------------------------|
| **zero code coupling** | this repository imports no spum-core package; every piece of core content is consumed as a snapshot through `bridge/exchange/inbox/` |
| **a single axiom authority** | the authoritative source of axioms, registry and trajectory snapshot is spum-core; the inbox is read-only, editing snapshots directly is forbidden |
| **updates flow down automatically** | after the core side updates rules / registry / protocol / the l0 engine, run `scripts/sync_from_core.py` to re-sync and commit |
| **feedback must be reported up** | theoretical conflicts, new findings and insights met during operation → `bridge/exchange/outbox/` (conflict/discovery/insight-report + sidecar); the parent rules, then sends back down |
| **rulings are binding** | the parent's three-state rulings (adopt / reject / pending verification) bind this repository |

## 3. Import manifest (authority source → this repository's inbox)

| artifact | parent path | inbox layout | consumer |
|----------|-------------|--------------|----------|
| mcp-axioms | `.trae/rules/spum-{core,evolution,anti-pattern}.md` | `axioms/` | spum_get_axioms + spum_hash |
| mcp-registry | `network/{module_nodes,edges}.txt` | `registry/` | spum_ontology_query + registry_hash |
| mcp-trajectory-snap | `core/network/protocol/merged/current.snap` (the sole authoritative path since the 2026-11-22 relocation) | `protocol/current.snap` | spum_trajectory_query |
| mcp-l0-engine | **⏸ moved out** (2026-11-22 → the standalone repo `OpenSPUM/openSPUM/src/l0/l0_discrete_reasoning.py`); no longer synced by this bridge, the old inbox copy is retained | `engine/` | spum_p_frame_infer |

## 4. Sync protocol

```bash
python scripts/sync_from_core.py                 # default: resolve the parent from bridge/manifest.json peers[].root
python scripts/sync_from_core.py --core-root X   # or specify explicitly
```

- Two-sided haul: core `bridge/exchange/outbox/spum-node/` → this repository's `bridge/exchange/inbox/`
- Every artifact carries a sidecar (`<name>.manifest.json`: artifact/producer/generated_at/sha256)
- sha256 is verified before entering the inbox; a mismatch is refused
- inbox content **is committed to git** — a deploy machine (VPS) gets the latest data with `git pull`, and needs no spum-core installation

## 5. Hash-consistency gate

Every tool response carries:

- `spum_hash` — sha256 of the three files under `axioms/` (line endings normalized CRLF→LF)
- `registry_hash` — sha256 of the two files under `registry/`
- `version` — this repository's SERVER_VERSION

Compare `spum_hash` before mixing responses from multiple nodes; a mismatch means the axiom set has drifted, and mixed serving is forbidden.
