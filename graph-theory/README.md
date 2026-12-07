# SPUM × Graph Theory — the shared substrate of every applied module

> **Position**: the L0.5 tool layer — the graph-theoretic projection of the SPUM ontology (L0), i.e. a geometry of relational tension, and the formal substrate shared by all applied modules.
>
> **Epistemic honesty**: L0.5 is not "cognition-free". It is the *smallest operable unit of cognition* — difference (N002), boundary (N003) and node (N004) are already cognitive acts, products or abstractions; L0.5 presses them down to a hard core that cannot be reduced further.
>
> **Relation to classical graph theory**: not a branch, a rebuild — an independent graph theory under a different ontological premise. v2.0 removes the "spheres touching" metaphor and replaces it with "the tension field of relations generates space".

---

## File map

| File | Nodes | Content |
|------|-------|---------|
| `spum-graph-axioms.md` | GT-001~004 | the five axioms, v2.0 tension-field formulation in full + 12 systematic demarcations + paradigm-shift table |
| `spum-graph-metrics.md` | GT-005~008 | computable metrics: δ (unbalanced-tension ratio), Δμ, d_topo, σ (sphere compression) |
| `spum-graph-mappings.md` | GT-009~012 | L2 classical concept → SPUM graph theory dictionary (15 entries) |
| `spum-graph-applications.md` | GT-013~016 | bridges to four domains: sociology / economics / linguistics / physics |
| `spum-graph-code-bridge.md` | GT-017~020 | documented interface of the graph library (source repository only) + tension-field evolution loop example |
| `spum-graph-five-phases-bridge.md` | GT-021~026 | **five-phase bridge**: computable definitions of the five structural phases (water chain / wood ring / earth pool / metal shears / fire ladder) + the S_five-phase ↔ S_graph unified mapping |
| `spum-geometric-graph-theory.md` | GT-027~032 | **geometric graph layer**: spherical geometry projection — postulates G1~G5 (spheres exist / cannot interpenetrate / tangency is an edge / gap direction / angular degrees of freedom) + theorems T1~T5 + bond-angle derivation (methane 109.47° and water 104.5° decided by one equation, numerically verified) |
| `spum-counting-relations.md` | C1~C9 | **auditable counting layer**: the genesis-of-geometry derivation in executable audit form — the quadruple "object → counting operation → value → constraint"; 12/42/50/60° all carry a verification path, so LLM output shifts from statistical echo to auditable derivation |
| `spum-graph-nodes.md` | GT-027~032 | node registry: full geometric-layer definitions |
| `README.md` | — | this file |
| `skill.md` | — | AI research-paradigm loading entry (v2.0 tension-field restatement) |

---

## The 32 nodes at a glance

| Node | Name | File | One line (v2.0 tension field) |
|------|------|------|-------------------------------|
| GT-001 | Connection precedes attribute | axioms | An edge = an exclusivity confirmation → occupies a direction → props space open. No edge = no tension field = nothing |
| GT-002 | Dangling ends cannot be eliminated | axioms | One-sided tension unbalanced → sphere vents → deleting an edge must break a balance → an expansion wave propagates |
| GT-003 | Frame snapshot | axioms | Space rebuilds each frame: edge set → tension field → sphere shape → space emerges |
| GT-004 | The perfect limit is unreachable | axioms | Simultaneous global balance = fluctuation lock-up — the graph-theoretic second law of thermodynamics |
| GT-005 | Dangling-end density δ | metric | Proportion of unbalanced one-sided tension = sphere anisotropy rate — the evolution fuel level |
| GT-006 | Anchor drift rate Δμ | metric | Tension-field redistribution drags the cognitive taxonomy — the second closure criterion |
| GT-007 | Inter-frame topological distance d_topo | metric | Symmetric difference of edge sets = how much the tension field redistributed between two frames |
| GT-008 | Graph-theoretic σ | metric | σ = 2/⟨deg⟩ — global mean of how strongly spheres are compressed by exclusivity |
| GT-009 | Classical node → SPUM | mapping | Isolated node = no tension field → eliminated; node = the set of directional exclusivity tension vectors |
| GT-010 | Classical isomorphism → SPUM | mapping | Isomorphism = adjacency + frame history — the tension-field evolution path cannot be quotiented away |
| GT-011 | Directed/weighted → SPUM | mapping | 2→1 merge: directed = the ∇σ direction; weighted = the σ difference |
| GT-012 | Classical spectrum → Δμ spectrum | mapping | Laplacian → eigen-decomposition of the anchor-drift matrix — the global-graph assumption fails |
| GT-013 | Sociology → graph theory | application | δ_social, G_deg, BC_norm = social semantics of tension-field metrics |
| GT-014 | Economics → graph theory | application | V⁻ cascade = tension-field collapse; d_topo_econ = economic tension redistribution |
| GT-015 | Linguistics → graph theory | application | I_σ isomorphism degree = tension match; δ_ling = ratio of unfixed anchors |
| GT-016 | Physics → graph theory | application | gravity = space flow (reading ∇σ = sphere compression gradient); 12 = the upper bound on directions |
| GT-017 | FrameGraph | code bridge | axioms 1–5 in Python — add_edge is the single entry point for an exclusivity-confirmation event |
| GT-018 | DanglingDetector | code bridge | [L1] anchor-space δ detection — distance difference < ε means cognitive tension unbalanced |
| GT-019 | HandshakingVerifier | code bridge | Σdeg = 2\|E\| + χ = 2 — consistency between exclusivity directions and confirmation events |
| GT-020 | SPUM evolution loop | code bridge | tension redistribution drives → five-step frame → imperfection persists |
| GT-021 | Water phase (chain transport) | five-phase bridge | maximal branch-free paths with deg ≤ 2 — L, E_glob, edge betweenness; anomaly: water breaks |
| GT-022 | Wood phase (ring skeleton) | five-phase bridge | closed cycles μ = M−N+C — μ, C_Δ, λ₂; anomalies: wood rigidity / wood deficiency |
| GT-023 | Earth phase (loose reserve) | five-phase bridge | the set of low-degree nodes — δ (as GT-005), F; anomaly: earth deficiency |
| GT-024 | Metal phase (pruning, disassembly) | five-phase bridge | bridge edges / low-cycle edges — bridge count, cut sets, f_gold; anomalies: metal excess / metal weakness |
| GT-025 | Fire phase (density gradient) | five-phase bridge | σ gradient ≠ 0 — ⟨∇k⟩, Φ; anomalies: fire decay / fire excess |
| GT-026 | Five-phase coupling ↔ S_graph | five-phase bridge | the two operation directions (assemble / disassemble) + coupling chains A1–A7 + the two health vectors unified |
| GT-027 | Geometric quantum (wobble angle Δθ) | geometric graph | the icosahedron's intrinsic wobble angle 28.7185° — topological legality and angular freedom cannot be derived from one another (T1) |
| GT-028 | Spheres exist (G1) | geometric graph | a node is a sphere, radius r ∝ deg — volume is a projection of relation count, not a preset capacity |
| GT-029 | No interpenetration (G2) | geometric graph | spheres touch or separate, never overlap — the sole source of all angular constraint |
| GT-030 | Tangency is confirmation (G3) | geometric graph | centre distance = r₁+r₂ ⇔ a confirming edge — a graph edge *is* geometric contact |
| GT-031 | Gap direction (G4) | geometric graph | the gap-direction vector n̂ of a virtual face — decides VSPT / charge / bond axis; a proton is 10-in-2-out |
| GT-032 | Angular freedom (G5) | geometric graph | topological legality ⇒ angle uniquely fixed by impenetrability — topology gives the feasible region, geometry gives the unique solution |

### Counting layer at a glance (C1~C10, `spum-counting-relations.md`)

| Node | Name | One line |
|------|------|----------|
| C1 | Closed-skeleton conservation | Σ(6−deg)=12 — a counting constraint of any closed triangulated subgraph (Euler counting tautology) |
| C2 | Uniform saturation solution | N = 12/(6−C) — common degree C fixes the node count: C=5 → N=12 |
| C3 | Icosahedral graph count | V=12, E=30, F=20 — pure combinatorial counting; the graph is not the polyhedron (L3 break) |
| C4 | Centre real faces | = V = 12 — contact sites of exclusive occupation |
| C5 | Edge virtual faces | = E = 30 — edge gaps that can host a small sphere (42-construction: r_e = 0.187) |
| C6 | Face virtual faces | = F = 20 — unoccupied face centres, where truncation occurs |
| C7 | Combinatorial capacity | C_max = E+F = 50 (candidate theorem, T1 pending proof; 16π ≈ 50.27, a 0.5% gap) |
| C8 | Layered truncation | 42 ≤ C_max < 62 — 12 and 42 are two rungs of one truncation chain |
| C9 | Subtended-angle criterion | 60° = interior angle of equilateral K₃ — the kissing-number ceiling of 12 in an equal-size world |
| C10 | Position vs face site | positions 62 = V+E+F, face sites 50 = E+F, difference 12 = V — T3 becomes the **transport theorem** (why a graph unit can serve as a capacity site; the core of the L2→L3 break) |

---

## The R1–R9 reduction map

| Reduction | Classical term | SPUM graph-theoretic counterpart (v2.0 tension field) |
|-----------|----------------|--------------------------------------------------------|
| R1 | graph | the tension-field geometry snapshot of the current frame — no "global graph" exists (GT-003) |
| R2 | vertex | the set of directional exclusivity tension vectors — add_edge is the only creation entry (GT-001) |
| R3 | edge | an exclusivity-confirmation event — establishes a non-shareable directional occupation between two nodes (GT-001) |
| R4 | leaf | one-sided tension unbalanced → sphere vents → onset of anisotropy — cannot be eliminated (GT-002) |
| R5 | connected | tension balanced locally within a frame — the tension field across frames has already changed (GT-003) |
| R6 | isomorphism | adjacency + frame history — the evolution path cannot be quotiented away (GT-010) |
| R7 | spectrum | the Δμ spectrum (eigen-decomposition of the anchor-drift matrix) — not Laplacian eigenvalues (GT-012) |
| R8 | complete graph | an unreachable ideal — simultaneous global balance would violate the second law (GT-004) |
| R9 | evolution | self-driven tension redistribution — five-step frames → imperfection persists (GT-020) |

---

## Dependencies on other modules

```
               ⟨P, ε⟩  (L0 noumenon)
                    |
              SPUM graph theory (L0.5)
              ┌────────┼────────┬────────┬────────┐
              ↓        ↓        ↓        ↓        ↓
          sociology economics linguistics physics five-phase
            7 files   7 files    7 files   (existing) eastern-image-numerology/
            22 nodes  22 nodes   22 nodes             4 subnetworks, L1.5
```

`deg`, `σ`, `δ`, `V⁺`, `V⁻` are defined once, here, for every applied module. The five phases (GT-021~026) are a diagnostic layer over these metrics under structural-phase semantics — the metric substrate for L1.5 subnetworks such as eastern image-numerology and Chinese medicine (see `spum-graph-five-phases-bridge.md`).

---

## Milestones

| Milestone | Content | Status |
|-----------|---------|--------|
| **v1.0** | 5 core files + skill + README (20 nodes) | ✅ 2026-06-16 |
| v2.2 | **geometric graph layer**: GT-027~032 registered (spherical projection layer — postulates G1~G5 + theorems T1~T5 + the decisive methane 109.47° derivation), 26 nodes | ✅ 2026-08-10 |
| v2.3 | **auditable counting layer**: C1~C9 registered (the "object → counting operation → value → constraint" quadruple; 12/42/50/60° all carry verification paths), including candidate theorem C_max = E+F = 50 and pending items T1~T4 | ✅ 2026-08-30 |
| v1.1 | full documentation of the graph operations library (exhaustive API docs for the code layer) | 📋 |
| v1.2 | cross-module metric normalization — a single S_graph scoring function | 📋 |
| v2.0 | a complete "SPUM translation" of a classical graph-theory textbook, theorem by theorem | 📋 |
