# SPUM — Space Particle Universe Model

> **Relation is the only primitive. The space particle is relation made incarnate. The universe is its ongoing epic of concentration. No entities — only structure. No laws — only geometry.**

This is the English-language portal of SPUM. The Chinese authoritative edition, including the full research apparatus, lives in the source repository (Gitee, see the bottom of this page).

> **Don't only read it — query it.** The ontology runs as a live MCP service: 511 nodes, 631 typed edges, 15 tools, and every answer carries a registry hash so it can be re-checked. Endpoint: `https://mcp.spum.cn/mcp-public` · contract: **[mcp/](mcp/)**

---

## The picture you are already standing in

Pause for a moment. As you read this line, your mind is running a way of seeing the world that **you never learned, yet have used since birth**:

> The world is a **space**.
> Inside it there are many **independent things** — matter, particles, objects.
> They move and interact within that space.
> And **you** stand outside it, watching.

This is not one person's opinion. It is the factory setting of almost every mind, installed before anyone told it otherwise. It is so strong that you have never noticed it was a setting.

**The whole work of this project is to remove that space.**

Not to substitute a fancier phrasing, not rhetorical packaging — but to push "relation precedes entity" all the way down:

| What you assume | What is actually the case |
|---|---|
| There is a space, and things are inside it | **There is no space.** The relation network *is* space |
| Things come first, connections are added later | **Relation defines existence.** No relation, no node; no node, no "thing" to speak of |
| Space is a three-dimensional container | Three dimensions are only the **least-effort coordinate grammar for describing a spherical particle network**, not the number of container layers |
| Time flows like a river | Time is a **frame count**. One frame = create → connect → resize → judge → delete, with no intermediate state between frames |
| Gravity is a force | Gravity is a **space flow driven by net annihilation**; the σ gradient is merely its reading on the external network |
| Photons fly through space | Light is a **moving topological defect**; the speed of light c = 4κ/τ is the upper bound on rope-wave speed and does not constrain space flow itself |
| Matter is a "point with mass" | Matter is a **rest state of interlocking gaps** — a structure whose net gap vector sums to zero |
| The observer is a spectator standing outside | **There are no spectators.** An observer is a self-referential subnetwork inside the relation; observation is a perturbation |

---

## Three minutes: see it for yourself

If you would rather not start with theory, start here. A lump of water, and nothing else.

👉 **[Water and the Star: one lump of water is everything](physics/teaching/water-and-the-star.md)**

It proves nothing. It does one thing only: it escorts that "space" out of your head.

Afterwards you should be able to answer these yourself:

- What lies outside the universe? — **There is no outside.** Not emptiness: non-existence.
- Does the universe have an origin? — **No.** That is like asking about the origin of the first ocean wave.
- Will there be heat death? — **Structurally impossible.** Close packing cannot reach global equilibrium; that is a topological contradiction.
- Why can light travel forever? — **Self-sustaining.** Gaps absorb flow, annihilation happens inside, output is expelled behind; net displacement stays constant.
- Why is the speed of light constant? — It depends only on the **upper bound of the refill rate**, not on structure.

---

## The picture runs on its own

This is not a metaphor game, and not a philosophical stance. **It is an executable rule set.**

```
Rules (frames)  →  run the evolution  →  observe emergence
```

The first generation of physics "solved equations"; the second "found formulas"; the third goes **define rules → run evolution → watch emergence**. The universe is not a mathematical problem awaiting a closed-form answer; it is a program executing frame by frame. Regularity is not a formula written at the beginning — it is structure that grows inside the process.

**Code is not a demonstration of the theory; code is the theory.** A Lagrangian that cannot be executed can only be interpreted; a sequence of frame rules can be run and can predict the next frame.

The executable layer is maintained in a separate repository, `OpenSPUM` (frame engine, verification pipeline, 211 passing unit tests of 213), currently hosted on Gitee alongside the Chinese edition.

---

## Where this picture holds

| Domain | Reading | Status |
|:--:|------|:--:|
| Cosmology | positive z–σ correlation + unified morphology–redshift | **10/10 clusters** ✅ |
| Rotation curves | subgraph co-motion replaces dark matter | **SPARC 175** ✅ |
| Topological cognition | dangling-end gradient ×2.5 / anchor drift Δμ | **N015/N016** 🧪 |
| Formalization | ⟨P, ε⟩ → ℝ³ endogenous embedding | [geometry/](geometry/) 🔶 |
| Code | frame evolution + verification pipeline + tests | **211/213 tests** ✅ |
| Cross-domain | physics / sociology / economics / language / mathematics / geometry / Eastern image-numerology / philosophy / computer science / logic / control / biology | **13 domain subnetworks** ✅ |

**The hardest claim to verify** comes from the *imperfection theorem*: deleting a dangling edge necessarily creates a new dangling edge, so **perfect closure is unreachable in standard evolution**. Under a DeepCNN at 97.1% accuracy, anchor drift Δμ bottoms out at 6.16 — 0 of 18 runs pass the closure threshold.

This is not a metaphor but a falsifiable quantitative prediction — and it runs against the intuition that "optimize hard enough and it converges."

---

## Check it without trusting me

Reading a paper about a graph and inspecting the graph are different acts. The whole ontology is served live, so the second one is available to you:

| Node | Endpoint |
|------|----------|
| primary (TLS) | `https://mcp.spum.cn/mcp` — anonymous, 12 tools |
| public (no token) | `https://mcp.spum.cn/mcp-public` |
| read-only cross-check | a second node runs the same code for agreement checks; its address is deliberately not published here |
| liveness | `https://mcp.spum.cn/health` |

```bash
curl -s -X POST https://mcp.spum.cn/mcp-public \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call",
       "params":{"name":"spum_ontology_query","arguments":{"kind":"stats"}}}'
```

Three things you can do to it that you cannot do to a PDF:

- **Ask for a definition and get a hash with it.** `spum_ontology_query` and `spum_reduce` return `spum_hash` and `response_hash`; the same question, asked twice, in two different models, can be compared for having produced the same reading.
- **Make it trace your argument back to the axioms.** `spum_trace` returns `anchored` only if the chain genuinely reaches R1–R9; otherwise it says `keyword_only` / `provisional`. It is built to admit when there is no basis.
- **Make it judge its own cross-domain claims.** `spum_isomorph_check` returns `true`, `false` or **`null`** — and `false` only with a real counterexample. At the current registry only 4 domain pairs out of 210 are positively established (COG↔HNZ, COG↔SOC, COG↔WX, WS↔SOC), which is a fair statement of where the theory actually stands.

The interface contract — all 15 tools, envelope and hash semantics, error codes, version differences — is in **[mcp/README.md](mcp/README.md)**; the machine-readable agent brief is **[mcp/llms.txt](mcp/llms.txt)**.

---

## A harder line

This section is for those still asking whether any of this counts as science.

SPUM stands in **epistemology**, not physics. What it offers is not "new equations of the universe" but **a grammar for comparing paradigms**:

- **Paradigm quintuple**: a paradigm = a global projection coordinate system on a cognitive subnetwork (relation partition / dimension selection / temporal-causal mounting / admissible questions / admissible evidence encoding)
- **Double projection theorem**: cognition's projection onto the noumenal cannot be eliminated — the one-dimensional temporal ordering of the thinking layer is a universal law; the three dimensions of the perceptual layer are the Pareto optimum for the current medium
- **Incommensurability theorem**: two paradigms have no third-party neutral coordinate system in which they can be translated losslessly
- **Relational closure Φ = (C_self-consistency · S_stability) / R_redundancy**: a purely structural quantity that replaces the circular argument over "whose paradigm is better"

So when you ask, "Where is the evidence?" or "Can it derive the field equations?" —

> **What is missing is not evidence. It is a ruler for energy.**

SPUM does produce L1-level equations (sphere, dimension, π, capacity 16π, gravity r⁻²); it simply refuses to treat them as noumenal. It also makes predictions the old ruler recognizes: finite electron size 4κ (~70 GeV), charge discretization, elastic deformation of photons.

See **[SPUM_Epistemic_Projection.md](SPUM_Epistemic_Projection.md)** for the full treatment.

---

## How to read this repository

**Who are you?** Pick one path.

### Human readers

```
physics/teaching/water-and-the-star.md   ← start here; see the picture
    ↓
SPUM_System_Outline.md                          ← the single authoritative outline, seven-layer derivation
    ↓ (to go deeper into a field)
SPUM2611.md / SPUM2610.md                 ← full formalizations, kept for scholarly provenance
    ↓ (a subdomain you care about)
physics/  eastern-image-numerology/  philosophy/  graph-theory/  geometry/  sociology/  economics/  linguistics/  computer-science/  ...
```

Quick main line: outline §1 axioms → §2 meta-components → §3 frame evolution → §4 emergence → §5 the cosmological picture. **`SPUM_System_Outline.md` v5.2 (2026-11-13) is the single authoritative statement**; `SPUM2610.md` (2026-04) and `SPUM2611.md` (2026-08-09) are superseded but preserved for provenance.

### Repository layout

```
.
├── SPUM_System_Outline.md        # authoritative outline v5.2 (seven-layer derivation)
├── SPUM_Epistemic_Projection.md      # epistemology & meta-epistemology (paradigm quintuple, Φ)
├── SPUM2611.md             # evolution / eternal-particle formalization (A0-A5, T0-T11)
├── SPUM2610.md             # full derivation of core axioms (§1-§9)
├── SPUM_2027_Whitepaper.md      # 2027 white paper
├── SPUM_Language_Spec.md        # language specification of the inverted geometric graph theory
├── physics/                 # 9 subdomains + teaching/ (teaching layer)
├── eastern-image-numerology/               # five-phase axiom source layer + classical reductions
├── philosophy/                   # 14 classics
├── graph-theory/  geometry/           # graph theory (L0.5) / geometry (L1-L2 projection)
├── sociology/  economics/  linguistics/  mathematics/
├── computer-science/  logic/  cybernetics/  biology/
├── faq/                    # frequently asked questions
├── mcp/                    # live MCP service: interface contract + agent brief (llms.txt)
├── participate/                    # participation & feedback
├── SPUM_Participation_Guide.md         # participation guide
└── LICENSE
```

---

## Frequently asked questions

See [faq/](faq/). The most common objections — "this is just relationalism", "where are the equations", "why no dark matter" — are addressed there.

**Want to contribute?** The ladder is reader → verifier → co-builder. Issues and pull requests are welcome; see [SPUM_Participation_Guide.md](SPUM_Participation_Guide.md).

---

## License

- **Theory and documents**: `CC BY-SA 4.0`
- **Tools and scripts**: `MIT`

---

## Chinese source edition

The Chinese edition, with the full research apparatus (AI protocol layer, module maps, audit records, knowledge graph), is maintained at:

https://gitee.com/space-particle-universe-model/spum-core

This repository is the outward-facing English edition: it carries the theory and the live service contract, not the internal tooling.
