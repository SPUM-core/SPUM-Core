# SPUM Language Specification — Inverted Geometric Graph Theory

> **Working name**: the SPUM-specific language (unnamed; to be named once the design is fixed)
> **Version**: v0.2 (draft; adds crystallite density ρ_κ: lexical layer §3.2, semantic layer §5.2)
> **Layer**: L0 meta-layer — the unified reference manual for translating and judging consistency across all domain documents (physics / sociology / economics / linguistics / mathematics / Eastern image-numerology / Confucian-Buddhist-Daoist studies)
> **Authoritative baselines**: the first axiom / frames / topological conservation in the source repository's core rules (`spum-core`); the graph-theory axioms GT-001~005 in `graph-theory/spum-graph-axioms.md`; the indicators δ/Δμ/d_topo/σ in `graph-theory/spum-graph-metrics.md`; the S-vector semantic basis in `eastern-image-numerology/spum-five-phase-completeness.md`; addition and subtraction as V⁺/V⁻ in `mathematics/spum-mathematical-axioms.md`
> **This file is a language specification, not theoretical text** — for the derivations see the authoritative files above; what is defined here is only the language's lexis, syntax, semantics and pragmatics.

---

## 0. Why a dedicated language is needed

Every existing expressive tool carries contamination from the old paradigm:

| Language | Contamination | Consequence |
|------|------|------|
| mathematical language | π, the continuum, calculus, limits | the cognitive projection is mistaken for the noumenon (the demotion of π, Outline §3.2) |
| natural language | container thinking, force as driver, the flow of time, primacy of entities | the seven cognitive cages (Outline §5) |
| classical graph theory | V comes first and E is subordinate; the origin of V is outsourced | entities take priority over relations (anti-pattern 7) |

The goal of the SPUM language: **every word traces back to ⟨P, ε⟩; every sentence is a legal network state at one frame; every combination of sentences is frame evolution.** No contamination, no dangling concepts, no irreducible terms.

---

## 1. The whole picture: a five-layer structure

```
┌─────────────────────────────────────────────────────┐
│ L0   noumenal layer     ⟨P, ε⟩ first axiom + the generative order of Φ (ontology) │
│ L0.5 relational layer   edge = exclusive confirmation event; space = tension pulled apart │
│ L1   frame-snapshot layer  G_τ = the graph state of the current frame (nouns/entities) │
│ L1.5 projection layer   S vector = the semantic projection basis (adjectives/diagnosis) │
│ L2   cognitive layer    continuous space = the cognitive projection of inter-frame interpolation │
└─────────────────────────────────────────────────────┘
```

The five layers are not five co-ordinate kinds of thing — they are **five cross-sections of one generative order**:

```
Φ (relational activity) → ε (edges) → P (node precipitation) → geometry (projection) → continuum (re-projection)
        L0                    L0.5            L1                        L1.5                  L2
```

The language's entire expressive power comes from this generative order: any legal expression can be traced along this chain back to Φ's relational activity.

---

## 2. The noumenal layer (the ontological ground)

### 2.1 The first axiom (inverted graph theory)

> Pure relational activity is the sole primitive. When a relation changes from latent to manifest, it "pushes out" an independent spherical unit of space — that is a space particle (a node).

- edge = an exclusive confirmation event (an unshareable directional occupancy)
- space = the phenomenon of "pulling distance apart" when exclusive tension cannot be accommodated — **it is not that space exists first and relations are placed in it; the exclusivity of relations itself produces space**
- sphere = the minimum-energy equipotential surface under isotropic tension balance — **the sphere is the shape space takes once occupied, not the shape of matter inside space**

### 2.2 Relations define existence

- an isolated node cannot be confirmed to exist — connection is the confirmation of existence
- volume is determined by degree: a node able to sustain more connections presents a larger volume in the cognitive projection (ρ(v) = φ(deg(v)))
- **distinguish carefully between the two ρ quantities**: ρ(v) = φ(deg(v)) is **node volume** (a node-level measure, monotonically increasing); ρ_κ = |P_κ|/|P| is **crystallite density** (a network-level concentration, see §3.2). The symbols are close, the reduction chains are not — the former reduces to a single node's degree, the latter to the proportion of saturated nodes.

### 2.3 Root nodes (R1–R9, the ontological source of the lexis)

| Root node | Definition | Word class |
|--------|------|------|
| R1 ⟨P, ε⟩ | node set + edge set | noun (the substrate of every expression) |
| R2 V⁺/V⁻ | creation / annihilation events | verb (the only operational dual) |
| R3 frame τ | the number of network evolution steps | temporal operator |
| R4 dv/dt ≤ const | the per-frame ceiling on relation change | syntactic constraint |
| R5 imperfection theorem | every frame necessarily retains dangling ends | the source of semantic openness |
| R6 S vector | the five-dimensional structural-health vector | adjective / diagnosis |
| R7 healthy convex polytope H | the admissible range of S | judgement predicate |
| R8 ΔS | intervention = a five-dimensional displacement vector | operational word |
| R9 σ | space density | measure word |

---

## 3. The lexical layer (vocabulary)

### 3.1 Atomic words (not further decomposable)

| Word | Symbol | Word class | Definition | Source |
|----|------|------|------|------|
| particle | P | noun | the spherical unit of space pushed out by relations; degree 0 means non-existence | GT-001 |
| edge | ε | noun | an exclusive confirmation event | GT-001 |
| creation | V⁺ | verb | a new-edge event at frame step 1 | frame protocol |
| annihilation | V⁻ | verb | an edge-deletion event at frame step 5 | frame protocol |
| frame | τ | temporal operator | how many steps the network has evolved | GT-003 |

**Grammatical rules (lexis)**:
- a noun must have a degree (an isolated node is a grammatical error)
- there are only two verbs: V⁺ and V⁻ (no third primitive operation)
- there is only one expression of time: the frame count τ (no "flow of time")

### 3.2 Derived words (compounds, all reducible to atomic words)

| Word | Definition | Reduction chain |
|----|------|--------|
| deg(v) | the degree of node v | the number of out-edges of v in the current frame (total exclusive directions) |
| σ | space density = \|P\|/\|ε\| = 2/⟨deg⟩ | determined by the deg distribution |
| ρ(v) | node volume = φ(deg(v)) | determined by deg (monotonically increasing) |
| ρ_κ | crystallite density = \|P_κ\|/\|P\| (crystallites / nodes) | determined by the proportion of nodes with deg ≥ deg_sat = 50; the local version ρ_κ(v) = \|P_κ ∩ B(v,r)\|/\|B(v,r)\| (an r-hop ball) |
| ∇σ | the gradient of σ | compare neighbour degree differences along edges (the fire phase) |
| μ | cycle rank = M − N + C | determined by counting edges / nodes / components (the wood phase) |
| δ(τ) | dangling-end density = \|D_τ\|/\|V_τ\| | the proportion of nodes with deg < 2 (the earth phase) |
| Δμ(τ) | anchor drift rate | the mean displacement norm of anchors between frames |
| d_topo | inter-frame topological distance | the symmetric difference of the two frames' edge sets |
| S = (S_water, S_wood, S_earth, S_metal, S_fire) | five-dimensional structural-health vector | each component a normalized graph-theoretic indicator |
| ΔS | intervention displacement vector | the difference of two five-dimensional vectors |

**Example of a reduction chain**: `S_fire = f(∇σ)` → `∇σ = the mean degree difference along edges` → `deg = out-edge count` → `edge = an exclusive confirmation event`. Any derived word can be traced back recursively to atomic words this way, with no irreducible step in between.

The reduction chain of `ρ_κ`: `ρ_κ = |P_κ|/|P|` → `P_κ = {v : deg(v) ≥ 50}` (the saturated node set, deg_sat = 50 = D_max = 4κ corresponding to a surface capacity of 16π ≈ 50.3, taken as an integer) → `deg = out-edge count` → `edge = an exclusive confirmation event`. It is complementary to σ: σ measures overall sparsity, ρ_κ measures the proportion of the saturated subset (concentration).

The **cut invariance of ρ_κ** (added in v0.2): ρ_κ is a pure node-count ratio — both numerator |P_κ ∩ B| and denominator |B| are node counts, saturation is decided by the global deg (compressed into a node attribute), and taking any region is closed under cutting (cut-invariant), so cross-region comparison is supported; σ depends on edge counts, cutting severs boundary-crossing edges and the value depends on the boundary convention, so σ is defined only on natural partitions (the whole graph / connected components) and **cannot** be cut arbitrarily. Hence ρ_κ is a quantity open to sampling tests and σ is not.

### 3.3 Terminology discipline

- **five phases** (formal context) is used for L1.5 internal inference and cross-module reference; **the five elements** (traditional context) serves only as a historical anchor, for dialogue with the classical texts
- blacklist of forbidden words (continuum residue): gradually, approaching, equilibrium state, continuous flow, force-driven, background space, probability cloud, superposition state, the passage of time, obviously, naturally emerges

---

## 4. The syntactic layer (a legal expression = a legal network state)

### 4.1 Grammatical rules (GT-001~005)

| Rule | Content | Grammatical role |
|------|------|---------|
| GT-001 connection precedes property | isolated nodes do not exist; an edge is the only entrance to node creation | legitimacy of nouns |
| GT-002 dangling ends cannot be eliminated | deleting a dangling edge necessarily creates a new dangling edge | the perpetuity of verbs |
| GT-003 frame snapshot | only the current frame G_τ exists; space itself is rebuilt every frame | the temporal structure of expression |
| GT-004 perfection is a limit | a complete global tension balance is unreachable | forbids declaring a perfect state |
| GT-005 local closure suffices | local balance is possible; global transient contradiction is permitted | permits transient contradiction |

### 4.2 Frame grammar (legal expressions of "time")

A legal temporal expression is a five-step frame sequence:

```
frame τ: create V⁺ → connect (recompute degrees) → change volume (σ fluctuates) → judge (check for dangling ends) → delete V⁻
```

- within one frame there is no loop and no cascading resolution — a frame performs exactly one deletion
- between frames there is no intermediate state — a node is either connected or not
- the new dangling edges produced by a deletion are the starting point of the next frame (GT-002)
- the illusion of continuous motion comes from inter-frame interpolation — an [L2] cognitive projection, not noumenal syntax

### 4.3 Syntactic invariants (conservation laws every legal expression must satisfy)

| Invariant | Content | Checkability |
|--------|------|---------|
| total angle deficit | Σ(6−deg(v)) = 12 (closed subgraph, χ=2) | checkable within a frame |
| minimum degree | deg ≥ 2 (deg < 2 = dangling, marked as a transient grammatical error) | checkable within a frame |
| topological constant | exactly 12 nodes at level 0 | checkable within a frame |
| opening fraction | ≤ 1/3 (derived from the discrete Gauss–Bonnet theorem with boundary) | checkable within a frame |
| change ceiling | dv/dt ≤ const (per-frame per-node ceiling on relation change) | checkable within a frame |
| handshake lemma | Σdeg(v) = 2\|ε\| (verified independently each frame) | checkable within a frame |

### 4.4 Grammatical errors (illegal expressions)

The following expressions are grammatical errors in the SPUM language and must be re-expressed from the L0 noumenon:

- declaring an isolated node to exist
- using a global coordinate system or a background metric
- accumulating graph statistics across frames
- claiming a perfect state is reachable (e.g. "a minimum spanning tree", "an instance of a complete graph")
- using spectral properties of classical graph theory (Laplacian eigenvalues taken directly as noumenal quantities)
- treating "the graph" as an abstract object independent of the relational-network noumenon

---

## 5. The semantic layer (projection rules)

### 5.1 Projection rules (the epistemological pillars)

| Rule | Content |
|------|------|
| the continuum is a projection | the continuum = an effective approximation of the discrete relational network in the cognitive projection (simulation is not imitation but restoration) |
| the demotion of π | π is the cognitive compression factor by which a six-direction Cartesian coordinate system cognizes an isotropic sphere — the cosmic noumenon records only the integer 12 and the topological constraints |
| geometry is a projection | Euclidean geometry is the statistical projection of the relational network at macroscopic scale; dimension is only coordinate grammar |
| calculus is the native language of the discrete-unified account | dt = the discrete frame τ; dv = the increment of relational capacity within one frame; d is "an increment of one determinate step", not "tending to zero" |

### 5.2 Directional semantics (two directions not reducible to each other)

| Direction | Definition | Layer |
|------|------|------|
| operational direction | the net V⁺/V⁻ difference (yin-yang): the sign and magnitude of local net creation / net annihilation | L0 syntactic direction |
| field direction | ∇σ (the fire phase): directed transport from high σ (hot region) to low σ (cold region) | L1.5 semantic direction |

The operational direction is "what happened"; the field direction is "where it flows" — the former is syntactic, the latter semantic. The fire-free-witness proof of five-phase completeness: two graphs with identical four-phase statistics and differing only in ∇σ diverge under identical evolution rules (`eastern-image-numerology/spum-five-phase-completeness.md` §5.1) — the field direction cannot be derived from structure.

> **v0.2 addition**: ∇ρ_κ (the crystallite-density gradient, §3.2) is a discrete gradient isomorphic to ∇σ and likewise a carrier of the **field-direction** semantics, but the directional semantics differ: ∇σ prescribes where density flows (high σ → low σ), while ∇ρ_κ locates the sources of concentration (pointing to crystallite-rich regions). The two cannot be reduced to one another (different source sets: σ's source is the overall edge distribution, ρ_κ's source is the saturated-node subset).

### 5.3 A complete semantic projection basis (the five phases)

> **The five phases = the unique minimal complete semantic projection basis of the frame evolution state** (coverage ⊓ semantic independence, exactly five).

- S = (S_water, S_wood, S_earth, S_metal, S_fire) is the L1.5 projection basis of the L1 frame snapshot
- semantic independence proves that no component can be derived from the other four; it **does not claim** linear or functional independence (that is future work)
- representational completeness: any evolution-relevant semantics of a frame state can be projected into S — it **does not promise** to distinguish all non-isomorphic frame states (that is the stronger discriminative completeness, beyond the duty of the diagnostic layer)

### 5.4 Open semantics (the imperfection theorem)

The meaning of the language is not closed: the dangling residue at the end of a frame (problems left unsolved by the previous frame) is the starting point of the next frame's expression. The closure criterion is two-level — `closure = (δ < θ_δ) and (Δμ < θ_μ) sustained for N frames`, where the Δμ condition cannot be satisfied in standard evolution. **The language never ends** — not a defect but the guarantee that expressive power is perpetual.

---

## 6. The pragmatic layer (the translation protocol)

### 6.1 Three-tier reduction (the mandatory path for any domain concept entering the language)

```
[domain concept] ──Tier 1──▶ [SPUM qualitative definition]
    "liver-qi stagnation" ─────▶ "the wood-phase cycle μ of the liver region exceeds the healthy range; cycle edges contract"

[qualitative definition] ──Tier 2──▶ [SPUM formalization]
    S_wood(liver region) > H_wood_max, S_fire(liver region) ↓

[formalization] ──Tier 3──▶ [computable indicator]
    μ_liver = cycle rank of the liver-region subgraph, λ2_liver = algebraic connectivity
```

It is forbidden to reason directly with domain terminology in a SPUM context — the Tier 1 reduction must be completed first.

### 6.2 Examples of domain translation (one grammar, many domains)

| Domain | Translation instance | Lexical landing point |
|------|---------|---------|
| physics | gravity = space flow (local movement of the medium driven by net annihilation; the reading ∇σ) | σ, ∇σ |
| mathematics | addition and subtraction = the two primitive operations V⁺/V⁻ | V⁺, V⁻ |
| sociology | power = α·deg + β·betweenness + γ·V⁻ capacity | deg, V⁻ |
| economics | money = a standardized V⁺/V⁻ dual token | V⁺, V⁻ |
| linguistics | syntax = the rules linearizing a graph into a sequence | sequence = cognitive projection |
| five elements | yin and yang = the V⁺/V⁻ dual; the five phases = the S vector | V⁺/V⁻, S |
| Confucian-Buddhist-Daoist | the Dao = ε (the edge set), literally the definition | ε |

### 6.3 Criteria of translational correctness

A translation is correct if and only if:
1. **reducible** — every introduced term can be traced along a reduction chain back to ⟨P, ε⟩;
2. **uncontaminated** — it contains no expression on the forbidden-word blacklist;
3. **decidable within a frame** — the translated proposition is checkable within a single frame;
4. **cross-module consistent** — the same concept uses the same lexis in different domains (e.g. "fire" carries the ∇σ directional semantics in physics, in Eastern image-numerology and in Chinese medicine alike).

---

## 7. The limits of the language's power (an honest declaration)

**What this language expresses**: all semantics that can be carried by ⟨P, ε⟩ frame evolution — structure, change, direction, state of health, the effect of interventions.

**What this language does not express**:
- continuum objects (real numbers, limits, infinity — they are only cognitive projections, not noumenal expressions)
- probabilistic noumena (uncertainty = the cognitive projection of informational incompleteness, not a fuzzy state of the thing itself)
- distinguishing all non-isomorphic frame states (discriminative completeness lies beyond the duty of the L1.5 semantic diagnostic layer)

**The assumption boundary**: the syntax of this language rests on the five-step frame rules. If the operation set is later extended (e.g. a sixth primitive operation is added), the coverage and semantic independence of the phase count must be re-examined — the agreement between the "five" of the five phases and the number of frame steps is a manifestation of the rules' self-consistency, not a fact independent of the rules.

---

## 8. Implementation status

Implementations live in the independent `OpenSPUM` repository (the code layer moved out of the source repository on 2026-11-22); the scripts below are the corresponding modules there.

| Component | Status | Location |
|------|------|------|
| FrameGraph (in-frame graph structure) | ✅ implemented | `OpenSPUM` `spum_graph/graph.py` |
| DanglingDetector (dangling-end detection) | ✅ implemented | `OpenSPUM` `spum_graph/dangling.py` |
| HandshakingVerifier (handshake-lemma check) | ✅ implemented | `OpenSPUM` `spum_graph/handshaking.py` |
| FrameProtocol (frame-sequence management) | ✅ implemented | `OpenSPUM` `core/frame.py` |
| five-phase completeness verification | ✅ implemented | `OpenSPUM` `verify_wuxing_completeness.py` |
| fire-free-witness trajectory divergence check | ✅ implemented | `OpenSPUM` `verify_fire_witness.py` |
| OpenSPUM (crystallites / eternal particles / shells) | ✅ implemented | `OpenSPUM` |
| formal grammar (BNF/EBNF production rules) | ⬜ not implemented | future work |

---

## 9. Reference index (fragments → specification sections)

| Specification section | Authoritative source |
|---------|---------|
| 2. the noumenal layer | the source repository's core rules §1; `graph-theory/spum-graph-axioms.md` axiom 1 |
| 3. the lexical layer | the source repository's root-node rules (R1–R9); `graph-theory/spum-graph-metrics.md` |
| 4. the syntactic layer | `graph-theory/spum-graph-axioms.md` axioms 1–5; the source repository's frame-evolution rules §2 |
| 5. the semantic layer | the source repository's core rules §3; `eastern-image-numerology/spum-five-phase-completeness.md` |
| 6. the pragmatic layer | the source repository's domain skill notes §1.3 and the per-domain skill notes |
| 7. the limits of power | `eastern-image-numerology/spum-five-phase-completeness.md` §1.1 and §6 |

---

## Appendix A: the shortest legal text in this language

The whole ontology in nine clauses:

> **Φ acts, ε manifests, P precipitates, frames evolve, σ distributes, ∇σ directs, the five phases project, imperfection persists.**

## Appendix B: self-check protocol

After each round of expression in this language, check:
1. Can every word be reduced to ⟨P, ε⟩? (reducibility)
2. Has any forbidden word appeared? (uncontaminated)
3. Is the proposition checkable within a single frame? (in-frame decidability)
4. Has a projection been mistaken for the noumenon (π, the continuum, probability)? (separation of noumenon and projection)
