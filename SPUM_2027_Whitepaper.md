# The SPUM Space-Particle Universe Model · 2027 Whitepaper

> **In one sentence**: there is no space, only a relational network; the universe is not expanding, it is concentrating.
>
> **Version**: 2027 annual edition　|　**Baseline date**: 2026-11-20　|　**Code baseline**: the `OpenSPUM` engine (v0.2), maintained in a separate repository
> **Genre**: isomorphic with `SPUM2610.md`, `SPUM2611.md` and `SPUM_System_Outline.md` (v5.2, 2026-11-13); where conventions conflict, the Outline v5.2 prevails
> **Reading entry point**: if you do not want to read theory first, read *Water and the Star: One Mass of Water Is Everything* (`physics/teaching/water-and-the-star.md`)

---

## Abstract

SPUM (Space-Particle Universe Model) replaces three default settings of contemporary cosmology — **space is a container, matter is an entity, force is a cause** — with a single axiom of six words: **relations define existence**, i.e. to exist is to be confirmed by relations. The noumenon of the universe is a binary, undirected relational network ⟨P, ε⟩; space, geometry, mass, gravity and redshift are all results read locally out of this network, not inputs.

Four groups of stateable results follow: **geometry is counted out** — 2 → 6 → 12 comes from one face partition, and 12 / 42 / 50 are three numbers of different origin and different layer, with no metric and no π introduced anywhere along the way; **structure is saturated out** — space particles push out volume and saturate into crystallites (D_max = 4κ), with the 12-crystallite closed shell, the 13+ gap structure and the material particle forming three scales that must not be mislabelled; **evolution skips frames** — a frame has five steps, with no intermediate state between frames, and local closure is reachable while a global "no dangling ends and at rest" is not; **the universe is concentrating** — gravity is a space flow driven by net annihilation, and redshift is a hop-count potential difference ΔN = ∫σ dr on the photon data chain.

On the engineering side the `OpenSPUM` engine implements these rules layer by layer over L0–L4 with a unified entry point performing structural self-checks; on the empirical side there are the SPARC 175-galaxy rotation curves at **94.3% valid** (AIC/BIC better than NFW, with no dark-matter term introduced) and an intra-cluster z–σ positive correlation over 2090 galaxies in 10 SDSS clusters at **10/10**; on the theoretical side **three projection definitions remain unfinished** (⏸️).

Every claim in this document carries a **three-state grade**: verified / to be verified / to be completed. Anything unfinished is marked as such; any number that can be counted must show its counting chain, and any number that cannot must be explicitly marked as a projection. **"Missing" does not mean "contradictory"** — only a proof that an observation is completely unreachable under L0 operations (violating edge conservation or the five-step frame rules) counts as a falsification.

**Keywords**: relational ontology | discrete spacetime | topological counting | graph-theoretic physics | net annihilation | emergence | evidence grading

---

## Structure of this document

Four parts: **axioms** (§2) give the single root and five structural axioms; **structure** (§3–§5) walks from counting to space, particles, crystallites and frames; **readings** (§6–§7) translate structure into observables and falsifiable predictions; **engineering and evidence** (§8–§12) give the implementation, conditions for reproduction, three-state grading, boundary declarations, the roadmap and how to take part.

Five appendices: terms and notation (A), proof sketches of the key theorems (B), a ledger of birth certificates for the numbers (C), derivation chain → section cross-reference (D), ten common objections (E); references at the end.

---

## 1. The problem: three default settings

Almost everyone is raised inside one worldview and has never felt it to be a "setting": the world is a space, the space holds a lot of mutually independent things, those things move and interact in space, and "you" stand outside the space watching it all.

SPUM's entire work is to remove that space.

| Default setting | What SPUM actually claims |
|---|---|
| There is a space, and things are inside it | **There is no space.** The relational network itself is space |
| Things are innate; connections are added later | **Relations define existence.** Without relations there are no nodes, and without nodes "things" cannot even be discussed |
| Space is a three-dimensional container | Three dimensions are **the most economical coordinate grammar for describing a network of spherical particles**, not the number of container layers |
| Time flows like a river | Time is **frame counting**. A frame = create → connect → change volume → judge → delete, with no intermediate state between frames |
| Gravity is a force | Gravity is **a space flow driven by net annihilation**; the σ gradient is its reading on the external network |
| Photons fly through space | Light is **a moving topological defect**; the speed of light is the ceiling on rope-wave rate and does not constrain space flow itself |
| Matter is "a point with mass" | Matter is **the rest state of interlocking gaps** — a structure whose net gap vector is zero |
| The observer is a spectator standing outside | **There are no spectators.** An observer = a self-referential subnetwork inside the relations; observation = one perturbation |

The methodological position of this model is **third-generation physics**: the first generation "solves equations", the second "finds formulas", the third goes **set rules → run evolution → watch emergence**. The universe is not a mathematical problem awaiting an analytic solution but a program running frame by frame; regularities are not formulas written at the start but structures that grow inside the process.

Hence the project's engineering creed: **code is not a demonstration of the theory, code is the theory itself** — a Lagrangian that cannot be executed can only be interpreted, whereas a string of frame rules can be run directly and predict the next frame's state.

The creed cuts both ways. Numbers produced by the code also interrogate the theory: structural self-checks cannot prove the noumenon true, only external readings can; conversely, external readings cannot absolve the implementation of its responsibilities. Part four (§8) therefore lists the actual pass rates, the dependency conditions and the real verdicts of the scoring gate in full, including the items that fail.

---

## 2. The axiom system

Once space is removed, what remains is not "void" but **relation**. This chapter does one thing only: rewrite the word "existence" from entity grammar into relation grammar.

### 2.1 The single root axiom

> **Axiom A0 (relations define existence)**: a thing exists if and only if it takes part in relations. Existence = confirmed by relations = exclusively occupying a position in the network: degree 0 means non-existence, degree ≥ 1 means minimal existence.

A0 carries a two-tier structure of criteria: `deg(v) ≥ 1` is the **threshold of confirmed existence** (even if that relation is a transient such as a dangling edge); the minimal **sustained** degree of a self-consistent closed network is 2 — a node of degree 1 is deleted under the pruning rule at the end of a frame and belongs to the class "confirmed but not yet stable" — transient existence (Corollary T1a).

Three conclusions follow directly from A0:

- **relations take priority over entities**: it is not that particles come first and relations after, but that relations manifest and push out space. An isolated node cannot be confirmed to exist.
- **surface ontology**: outside the network there is no existence, inside the network there is no interior, outside relations there is no remainder. The universe has only a surface (relations) and no interior (non-relations). "Volume" is a geometric representation the observer constructs backwards to minimize descriptive complexity.
- **everything that exists is the universe**: the universe is not a container holding existence; the universe is the sum of existence itself — exactly all the nodes and edges of the relational network.

### 2.2 Structural axioms and the ordering assumption

Five structural axioms are introduced explicitly once, and no foreign input is added thereafter:

| Axiom | Content |
|---|---|
| **A1 relational binarity** | ε : P×P → {0,1}, undirected. A relation is either tangent (1) or not tangent (0); there is no third case |
| **A2 exclusive occupancy** | relations carry occupancy, and occupancy cannot be satisfied simultaneously. The minimal scale occupied by a single relation is κ, and the exclusive area κ² is indivisible; a node of degree 0 cannot exist |
| **A3 closure conservation** | for any **completely triangulated** closed subgraph S (χ(S)=2), Σ_{v∈S}(6 − deg_S(v)) = 6χ(S) = 12 |
| **A4 VSPT rules** | besides realized edges there is a **virtual-face particle tree** formed by unrealized connections: growth anchoring k ≥ 3, branch locking at 120°, density envelope (self-inhibiting recursion). The growability of a VSPT is the topological origin of charge |
| **A5 VCAP rules** | **cooperative annihilation** of adjacent virtual faces is current; dual excitation is electromagnetic radiation; topological stress is transmitted in chains along **→_σ** |

| Ordering assumption | Content |
|---|---|
| **A6 edge-gap priority** | face sites and edge sites cannot be occupied simultaneously (mutual-exclusion condition C10); relational capacity fills edge sites first by the "fullest-fill principle", and face sites after. **The necessity of 42 comes from this**, not directly from A1–A5 |

Three status tags that must be read in the same frame as the axioms:

- **A4's density-envelope rule is currently a proposal pending merge** (a v1.1 proposal frame in the source repository). It claims that the node count first rises and then falls with radius, peaking at level 4, and on that basis falsifies a single power law ρ ∝ r⁻³ (CPU measured 4.19, GPU 1.87). Until the proposal is merged it does not count as a verified item.
- **A5's notation layering**: **→_σ** is the L0 native direction signal (the direction of the local exclusive-density difference); **∇σ** is the L1 macroscopic reading. The two must never be written interchangeably.
- **A6's position**: it is an ordering assumption, not an axiom (the Outline v5.2 places it the same way). But on the counting chain of 42, A6 bears as much weight as A1–A5 — **whoever cites 42 must cite A6 along with it**.

### 2.3 Difference: A0's first manifestation

The relational network needs no starting point — its existence depends on no event. But it needs a first stroke: **difference**.

**Difference follows directly from A0**: existence must be discriminable. The very discrimination "related / not related" is the minimal difference. If all things were without difference, everything would be identical, "existence" could not be distinguished from "nothingness", and the universe could not even begin to speak of "existing".

**Difference can only split in two.** One distinction yields only the two ends "this" and "that". If a third item has no difference from the first two, it does not exist; if it does have a difference, then it is "**the difference from the first two**" and belongs to a second cut, not the first. So "many" is never split out in one go but is **the recursion of two** — a third item is always "a binary of binaries". A1's binarity thereby receives its ontological bearer: a relation is either tangent (1) or not tangent (0), with no third case.

Once difference appears it must be bounded — a difference not enclosed by a boundary collapses back into no difference. A boundary is the minimal carrier of difference; under discrete logic the minimal indivisible unit of a boundary is a **node**. Hence the necessary progression:

```
difference → boundary → node → association → closure
```

An isolated node cannot be confirmed to exist (A0), so nodes must associate; if the association were open there would always be an undefined "outside", so the association must close. Setting out from the first stroke of difference, the universe walks to a closed relational network — that is ⟨P, ε⟩.

> **A necessary clarification**: "the first stroke" is narrative rhetoric, not a temporal origin. The relational network is always present; difference is only a local distinction read within the network — as seawater is always there and a wave is only one way it organizes itself, one cannot ask "what the seawater was doing before the wave appeared".

### 2.4 The structure of the derivation

The only derivation root of the whole text is A0; the structural axioms A1–A5 are introduced once, in 2.2; A6 is an ordering assumption. Everything else is a step-by-step corollary — including "the ceiling on the per-frame rate of change" (formerly the meta-constraint M0), which is a necessary corollary of A0's discreteness (Theorem T0), **not an input**. Rigour of derivation means that every step states which input carries it.

```
A0 relations define existence
 ├─ T0 single-frame boundedness — A0 discreteness + A2 exclusive occupancy: global comparability of frames
 ├─ 2.3 difference — relational binarity is the minimal difference; difference can only split in two (narrative unfolding of A1)
 ├─ 3 the genesis of geometry — counting → closure → geometry (T1b: 2→6→12)
 ├─ 3.2–3.3 the emergence of geometry — 12 / 30 / 20, the regular icosahedron, the demotion of π
 ├─ 4 structure — space particles (the incarnation of relations) → crystallites (the saturated ultimate form)
 ├─ 5 dynamics — the rhythm of frames (five irreducible steps) → the imperfection theorem
 ├─ 6 cosmological readings — the net direction is concentration; redshift = hop-count potential difference
 └─ 7 predictions — every reading must carry its own "what result would make it wrong"
```

---

## 3. The genesis of geometry: from counting to space

> **Space and geometry are not inputs of the derivation but its output.**

### 3.1 The birth of number: 2 → 6 → 12

**Theorem T1b (face partition)**: any relation pool cut by one face is necessarily divided into two halves; the saturated count of a half-pool is always 6, and the two halves compose 12.

The proof has only three sentences: ① one distinction yields only two ends — landing on an edge, this says **an edge has only two sides and belongs to exactly 2 faces** (two-sidedness); ② a half-pool being "saturated" = none of the C(n,2) relation sites of n nodes is vacant, i.e. the half-pool is a complete graph Kₙ — a vacant relation site is the seam through which a face could cut in further; ③ two-sidedness gives n − 2 = 2, hence n = 4, the half-pool K₄ has C(4,2) = 6 relations, and the two halves sum to **6 + 6 = 12**.

`2 → 6 → 12` uses throughout only "partition events" and "saturated counting" — **no metric, no radius, no π, and not even the Euler identity**. 12 is not a constant being cited but the output of a repeatable counting operation.

By the counting protocol used throughout the project (the RULE-COUNT quadruple: object → counting operation → value → constraint), every numerical statement must show how it is counted; a number for which no counting operation can be given must be marked "to be verified" and must not be output. Appendix C is the ledger of birth certificates for all the key numbers in this document.

### 3.2 The four numbers must not be mixed

The same central sphere, asked "how many can it connect to at most" — this is a malformed question and the sphere-radius rule must first be fixed. Change the rule and the answer changes:

| Reading | Value | Counting operation | Layer | Status |
|---|---|---|---|---|
| **combinatorial 12** | 12 | face partition: 6 + 6 of the half-pool K₄; equivalently the most saturated solution of Σ(6−deg)=12 (n=12, d=5) | **L0 noumenal layer** | verified (derivation + implementation self-check) |
| **kissing number 12** | 12 | one **equal-sized** sphere at each of the twelve vertices, tangency verified one by one; the "at most" in that sentence is carried by an external theorem (Schütte–van der Waerden, 1953) | **L1 geometric projection** | **co-occurs** with combinatorial 12, not mutually derivable (the projection operator NT-T6 is not in place) |
| **full-contact count 42** | 42 | 12 vertex sites + 30 edge sites = 42, fixed by the fullest-fill principle under A6 face/edge mutual exclusion | **L1 projection (combinatorial truncation)** | verified (implementation self-check + out-of-bounds register) |
| **capacity 50** | 50 | 30 edge sites + 20 face sites = E + F | **L1 combinatorial capacity (Definition C7)** | verified (definition + self-check) |
| (position count 62) | 62 | 12 + 30 + 20, all positions | L1 | registered, not cited as a reading |

Three boundaries that must be stated:

1. **12 has two routes and three sources, co-occurring rather than mutually derivable.** Combinatorial 12 is forced by closure conservation (L0), and inside L0 there are two derivations that cite each other nowhere — face partition (T1b) and the purely combinatorial route (T2 / Euler relation); kissing 12 is the geometric capacity of equal spheres in three dimensions (L1), with another heuristic route (16π → k₀ = 12) also landing in L1. The three routes converge, but **the layers differ**. The projection operator "combinatorial 12 → geometric 12" is **not yet in place** (registered as NT-T6, open). Hence "the true origin of three-dimensional space and the regular icosahedron" must be read as "this combinatorial reading **co-occurs** with three-dimensional close packing / the kissing number in the macroscopic projection", not as a derivation inside L0 — the definition of the kissing number is "at most 12 equal spheres", and "at most" presupposes a sphere-radius rule.
2. **42 is the truncation, 50 the capacity, 62 the positions.** 42 ≤ 50 < 62: evolution actually reaches 42; 50 is the combinatorial capacity it can never reach; 62 is the arithmetic sum of all positions. The three are not approximations of one another but three different counting paths.
3. **16π ≈ 50.27 belongs to the L1 projection, not L0 counting.** Its L0 combinatorial shadow is `50 = E + F`. By the negative-plate protocol: numbers that can be counted must display their counting chain, and numbers that cannot must be explicitly marked "this is an L1 projection".

Geometric feasibility also has an out-of-bounds register: icosa12 is legal at 60° (minimum subtended angle ≈ 63.43°), cubic14 is **illegal** at 60° (minimum subtended angle ≈ 54.74°) and becomes legal only if the threshold is relaxed to 54°; icosa13 is illegal at 60°. Registering an out-of-bounds case is not a patch but a positive statement of the boundary.

> **Where angles belong**: an angle is not an L0 native quantity; what corresponds to it in L0 is **vertex valence** (60° ↔ six-valent, 120° ↔ three faces sharing an edge). Hence the whole "minimum subtended angle" test belongs to the **L1 projection layer**, and its 60°/54° thresholds are working assumptions of the projection layer, not axioms. Any conclusion citing a subtended angle must carry this sentence — otherwise "an L0 without metrics" would be punctured by its own angle table.

### 3.3 The necessity of the regular icosahedron

**Theorem T2 (the topological constant)**: a closed subgraph S satisfies Σ_{v∈S}(6 − deg_S(v)) = 12; its most saturated (maximal-degree) symmetric solution is 12 nodes of degree 5.

The proof is number theory: let all nodes have equal degree d and let there be n nodes; then n(6 − d) = 12. There are three integer solutions — n = 4, d = 3 (regular tetrahedron); n = 6, d = 4 (regular octahedron); n = 12, d = 5 (regular icosahedron). In a closed configuration d = 6 gives Σ(6 − d) = 0, violating closure conservation, hence **d ≤ 5**. Close packing demands the maximal degree, so the unique choice is **n = 12, d = 5**, with each node contributing an angle deficit 6 − 5 = 1 and 12 × 1 = 12.

Two more numbers are thereby locked: 12 × 5 = 60 = 2|ε| ⟹ **|ε| = 30**; the Euler relation gives **|F| = 20** (T3).

The icosahedron is not a shape that gets "chosen". Once the degree budget of 60 is locked by the two constraints "closure + maximal degree", it is the only arrangement left. The universe's first "atom" is the remainder of an integer division.

### 3.4 The demotion of π

π is not an intrinsic constant of the universe but the **cognitive compression factor** necessarily introduced when humans cognize an isotropic sphere through six-direction Cartesian coordinates. The cosmic noumenon records only the integer 12 and the topological constraints.

π appears nowhere in the counting chain, only in projected quantities (spheres, volumes, tolerances, regular embeddings, spherical triangulations). This is not evasion but **subtraction**: mark the projection explicitly, and the remainder left outside the projection is L0. On the purely combinatorial path π does not appear at all.

---

## 4. Structure: from bubbles to crystallites

### 4.1 Space particles: the incarnation of relations

A node is not a point but a **bubble**.

The number of relations a node carries (its degree) determines the volume it pushes out: the higher the degree, the larger the bubble. **Inside the volume is chaos** — no difference, no structure, no relations, existing only as the boundary of relations; **outside the volume is the relational network** — the only real noumenon of the universe. So "volume" is not an intrinsic property but the backward projection of degree on the observer side (L1); degree is the true body (L0).

Three readings follow:

- **unique identity**: every bubble receives a globally unique identifier at birth — the physical origin of the mathematical natural numbers.
- **existence is spherical**: the bubble's form in the projection is a sphere — the most economical expression of the minimal space atom under three-dimensional grammar.
- **volume is not conserved; edge count is**: bubbles can swell and shrink, but the total edge count |ε| is the only global anchor (a theoretical extrapolation; local topological conservation is a testable fact).

### 4.2 Crystallites: the ultimate form of saturation

A bubble keeps absorbing relations — one, two, a dozen — until it hits the hard topological ceiling **D_max = 4κ** (κ the minimal difference scale, self-calibrated by the relational network; radius 2κ, derived jointly from A2 + T0). It can then admit not one more connection — this is a **crystallite**: the saturated ultimate form, purely real, closed, with no real/virtual dichotomy, irreducible.

The degree ceiling of a crystallite is given by mutual-exclusion truncation: capacity 50, actual 42 (see §3.2). Once saturated, the only combinatorics left is arrangement and gaps, with no further growth in degree — **combinatorial rigidity**.

The crystallite is the universe's only brick. Every structure is stacked from it, in three scales:

| Structure | Composition | Property | Correspondence |
|---|---|---|---|
| **crystallite** | a single saturated space particle | D = 4κ, deg ≤ 42, purely real and closed | the absolute basic unit of existence |
| **12-crystallite closed shell** (eternal particle, closed type) | 12 crystallites close-packed in a regular icosahedron | the first gap-free structure; **zero relation-flow exchange** with the outside, only native gravity remains | dark-matter candidate |
| **13+ crystallite** (eternal particle, gap type) | the closed shell is broken and the gap cannot heal | the gap has an intrinsic direction and is driven by the relation flow to change position ceaselessly; c = 4κ/τ is the rope-wave rate ceiling | light |
| **material particle** | 12 **eternal particles** (not 12 independent crystallites) locked in icosahedral symmetry | a neutron has all openings facing inward with an equivalent outward opening of 0; a proton keeps 2 outward openings (outward opening fraction 4.17%, `SPUM2610.md` §5) | proton / neutron |

### 4.3 Three scales that must not be mislabelled

Four entries in the table, three scales: **crystallite** (single body, 4κ) / **eternal particle** (a topologically locked combination of several crystallites — both the 12 closed shell and the 13+ gap structure belong here) / **material particle** (the locking of 12 eternal particles).

Mislabelling makes the number "12" refer to three things at once — the most common misreading in this field, and the reason this document must carry a comparison table of its own. The test is simple: **before saying "12", ask which scale's 12 it is**. The crystallite's 12 is a vertex count, the closed shell's 12 is a membership count, the material particle's 12 is an eternal-particle count; three 12s of equal value, different layer, and non-interchangeable as evidence.

---

## 5. Dynamics: frames and the imperfection theorem

### 5.1 The five-step frame

The universe does not flow, it **skips frames**. A complete frame is a five-step sequence:

1. **create** — new edges are created, necessarily dual to annihilation somewhere;
2. **connect** — the new edges are established and degrees recomputed;
3. **change volume** — the change in degree changes the equivalent volume, and σ fluctuates locally;
4. **judge** — check all degrees for dangling edges (deg < 2);
5. **delete** — delete all dangling edges; if some node's degree drops to 0, delete that node at the same time.

Within a frame there is no loop and no cascade — a frame performs exactly one deletion. The dangling edges newly produced by the deletion are the starting point of the next frame. Conservation of the total edge count is the only global anchor (a theoretical extrapolation; local topological conservation is a testable fact): the essence of evolution is not creation and destruction but **the redistribution of relational capacity**.

**Why five steps, not four or six?** Because each step carries something no other step can carry:

- remove **create**: the network has no new edges, the degree ledger is unchanged, the frame degenerates into the identity map — evolution does not exist;
- remove **connect**: new edges do not enter the ledger, the judge reads an old account — the objects deleted are misaligned;
- remove **change volume**: the change in degree does not land on σ, local density is not updated, and the creation conditions of the next frame are distorted (this step is the entrance of the L1 projection; L0 records only "equivalent volume");
- remove **judge**: the deletion has no basis and pruning degenerates into randomness;
- remove **delete**: dangling edges accumulate, the network loses self-consistency and A0's existence threshold fails.

**The order is not interchangeable either**: creation must be entered into the dual ledger first, degrees can only be recomputed after connection, volume can only be discussed after the degree changes, the judgement can only be made once volume and degree are both in the ledger, and deletion can only follow the judgement. Reverse the order = judge with a ledger that has not been written. So the five steps are not an aesthetic choice of flowchart but **the only linearization of the ledger's dependency chain**.

### 5.2 The imperfection theorem

**Graph-theoretic version**: in any persistently evolving discrete relational network, no **global state** satisfies both "no dangling ends (all node degrees ≥ 2)" and "global rest (all degrees unchanged between frames)".

This sentence must carry its strength: **local closure is reachable, global closure is not**. There are real instances of local closure — the 12-crystallite closed shell, and the handshake-consistent 42 cluster (43-sphere construction, Σdeg = 204 = 2 × 102, minimum degree ≥ 3, no dangling ends). But "every locality is closed" does not mean "globally no dangling ends and at rest".

**Geometric version**: in a sphere-packing configuration, **isotropy and homogeneity can never be satisfied simultaneously** — force density homogeneity and isotropy breaks at boundaries and defects; force isotropy and density must vary with position. The rigid tangency relations of discrete spheres (A2) allow no continuous-medium-style perfect compromise.

**Sketch of proof** (three mechanisms, each corresponding to one side):

1. **creation side**: filling one gap necessarily produces more new gaps — gaps are the precondition of creation, and creation produces new preconditions;
2. **closure side**: inside a closed subgraph creation is suppressed and annihilation free — closure ≠ rest;
3. **deletion side**: deleting a dangling edge necessarily regenerates dangling ends elsewhere (delete an edge and its far end becomes a new dangling end) — the residue of the old frame is the starting point of the new frame.

At the cognitive projection layer there is a fourth seal: **anchors never lock** — in experiment N016, with a DeepCNN at 97.1% accuracy, the anchor-drift rate Δμ still bottoms out at 6.16, with **0 of 18** checks passing the closure threshold.

**Why is the 12-crystallite closed shell not "globally perfect"?** Because it is only locally closed: its outer boundary is not a geometric shell but an interface maintained by the σ field (the outer rim's σ rises → the connection judgement distance shortens → connections on the far side cannot form). It is still in the frames and net annihilation continues. **"Closure" is the zero point of relation flow, not the endpoint of evolution.**

Conclusion: the universe is an evolution engine that **never stops**. The residue of the old frame is the motive power of the new frame; imperfection is not a defect but the only way evolution can continue. Heat death is structurally impossible — a close packing cannot be globally balanced; this is a topological contradiction, not a question of time scale.


---

## 6. Cosmological readings: concentration, not expansion

> **Slogan versus rigorous statement**: the slogan is "the universe is concentrating". The rigorous statement is — **the universe is a multidirectional topological reorganisation, and concentration is its net direction**.
>
> What the virtual-face cooperative dynamics of A4/A5 gives is a **dissipation–creation cycle** — electromagnetic radiation carries local structure away while driving new associations. So locally there is always reverse reorganisation; the universe is not a one-way contraction but "an eternal contest between concentration and diffusion, locking and opening, annihilation and creation" (Outline v5.2 §5.1).
>
> "Concentration" is a global statistical reading, **not the direction of every step**. Read the slogan as a step-by-step assertion and the model turns into a one-way compressor — that is not SPUM.

### 6.1 Redshift is a hop-count difference

Redshift is not the result of "space being stretched" but **a cumulative reading along the photon data chain**. The reading is defined as a hop-count potential difference:

$$\Delta N=\int \sigma\,dr,\qquad z \;=\; k\cdot\bigl[\Delta N(r_s)-\Delta N(r_o)\bigr]$$

Two channels: **gravitational redshift = potential difference** (different potentials at the two ends within the same frame); **cosmological redshift = accumulation along the light path** (summed segment by segment along the path). Redshift is not an intrinsic property but a **reading** — the same photon data chain is read once at each of the source and the observer, and the difference is z.

Two things are still missing on the quantitative side: ① the frame-dynamical form of σ(l) along the light path has not been rigorously derived from frame dynamics; ② the normalization constant k has not been determined (z is dimensionless and ΔN is an integer count, so this k is not decoration). The two are merged into the pending item "Conflict One" (§9.3). **Keeping only a `∝` and dodging k is hiding the quantitative gap inside a symbol** — hence this document writes k explicitly and marks it "to be determined".

**A third undeclared assumption (COG-H01, 2026-12-04)**: a linear \(z \propto d\) also requires the σ deviation along the light path \(\delta(l)=\sigma(l)-\sigma_0\) to be approximately constant — only \(\delta=\delta_0\) gives \(Z\propto d\); whereas the natural expectation of multicentre contraction (more concentrated sources far away, so \(\delta\) grows with distance) gives \(Z \propto d^2\). The original text's step from "the average σ is higher far away → the Hubble relation is linear" is missing this intermediate step, so the linear form is marked as a **hypothesis to be derived**, while the conclusion that the apparent recession increases monotonically stands.

### 6.2 Gravity is a space flow driven by net annihilation

Gravity is not a force but **a space flow driven by net annihilation**; the σ gradient is its reading on the external network. More precisely: **gravity = withdrawal of relations** — net annihilation withdraws relations from nearby, local σ rises, which is equivalent to space flowing towards the source.

**Notation layering**: L0 records **→_σ** (the direction of the local exclusive-density difference, the native signal); **∇σ** is the L1 macroscopic reading. The two must never be written interchangeably (which is why §2.2 axiom A5 uses →_σ).

The authoritative form of the long-range reading is **a ∝ r⁻²**. Any long-range reading of the form r⁻³ is inconsistent with this document's convention and does not constitute a prediction of SPUM.

### 6.3 Rotation curves: subgraph co-motion in place of dark matter

On the SPARC 175-galaxy sample, the subgraph co-motion model gives rotation-curve readings **without a dark-matter halo**: **94.3% of the sample valid**, with AIC/BIC better than the NFW profile.

This is the hardest reading this model has produced on an external sample so far — its significance is not "fits well" but that **the same set of graph rules gives a reading of the same order of magnitude without introducing a dark-matter term**.

> **Convention register**: "valid" = the fraction of the sample passing the convergence / residual criteria preset by that experiment (the criteria are defined inside the experiment report; this document does not fill them in on its behalf). **No reduction of degrees of freedom**: the model adds no fitting parameters — this is the most essential difference between it and "adding a layer of dark matter".

### 6.4 Intra-cluster structure and morphological correlation

On 2090 galaxies in 10 SDSS clusters:

- **intra-cluster z–σ positive correlation, 10/10 supported** (mean ρ = 0.30);
- **morphology–redshift correlation, 10/10 supported** (at the same density, early-type galaxies are redder than late-type);
- the line-ratio variation with σ (P1) is detected in simulation at ρ = +0.094, p = 0.036.

The three readings use different projection faces of the same set of graph rules, **and in every case the criterion was given first and the data looked at afterwards** — the order counts in evidence grading (see §7.2).

### 6.5 An independent experimental branch: the thermodiffusive torque

This branch **does not depend on the theorem chain of this document** and must be considered separately: Peltier chips embedded face-to-face in a mica balance, a temperature difference driving a transfer of spatial quantity that produces an anomalous torque, **repeated over 4 experimental days**, with the competitive-force model f₀ = 0.997 Hz and R_type ≈ 2.5 consistent across conditions.

> Two symbols as yet have no definition in the main text: f₀ is the characteristic frequency of the competitive-force model and R_type the cross-condition type ratio; **their definitions are to be found in the experiment's own paper**. This document registers them in the "definitions to be supplied" group of Appendix A — citing a symbol one has not defined is the easiest place for a whitepaper to lose its footing.

---

## 7. Testable predictions

### 7.1 The prediction list

The testable items scattered through the sections are collected into one table. **Each must answer the sentence "what result would make it wrong"** — an item that cannot supply that sentence is not a prediction but only a description.

| No. | Prediction | Criterion | Current reading | Falsification condition |
|---|---|---|---|---|
| P0 | intra-cluster z–σ positive correlation | the higher σ, the greater the galaxy redshift | 2090 galaxies in 10 SDSS clusters, 10/10, ρ = 0.30 | a sample of the same size shows 10/10 of the opposite sign |
| P1 | morphology–redshift correlation | at equal density, early types are redder | 10/10 supported | a systematic opposite sign in density-matched samples |
| P2 | spectral-line wavelength dependence | line ratios vary with σ, with discernible wavelength dependence | simulation ρ = +0.126 (p = 0.005); real n = 13, neither Hα/Hβ significant (p > 0.25) | opposite sign on a large high-resolution sample |
| P3 | intra-cluster σ gradient × rotation curves | the rotation-curve tail rises with intra-cluster σ | not run | not run is not falsified; registered as to be verified |
| P4 | rotation curves without dark matter | graph rules give readings of the observed order | SPARC 175, 94.3% valid, AIC/BIC better than NFW | AIC/BIC significantly better once a dark-matter term is added |
| P5 | the topological origin of charge | VSPT growability → charge quantization | qualitative (A4) | a charge mechanism found that is independent of topology |
| P6 | finite electron size 4κ | scattering deviation at the 4κ scale | not measured | a point-particle limit measured down to ≪ 4κ |
| P7 | proton/electron mass ratio 1836.15 | γ derived forward from topology, not fitted backwards from experiment | γ ≈ 153 back-inferred | a forward derivation giving a value incompatible with 1836.15 |
| P8 | thermodiffusive torque | f₀, R_type stable across conditions | 4 experimental days repeated, f₀ = 0.997 Hz, R_type ≈ 2.5 | independent reproduction fails |

### 7.2 The order of criteria

Criterion before data is the watershed between a prediction and a fit. For the same reading, if the criterion was fixed only after the data had been seen, it does not enter this table — it may exist as an exploratory record, but it may not be cited as evidence.

This order is checkable within the document: the criteria for P0 and P1 were written before the observing pipeline; P2 registers both the simulation (significant) and the real sample (not significant), **refusing to hide the real sample just because the simulation looks good**; P3 simply writes "not run". The credibility of the three-state grading is built on exactly this unglamorous honesty.

---

## 8. Engineering implementation: an executable picture

SPUM's "empirical layer" is the `OpenSPUM` engine — the topological axioms (the ⟨P, ε⟩ relational network plus the five-step frame rules) implemented layer by layer as executable code, reconstructing the emergence of the physical world over L0→L4.

> **Scope note**: the implementation, its tools and its experiment directories live in the separate `OpenSPUM` code repository. This document is the theory part; repository-internal paths quoted below are recorded for traceability and are not shipped here.

### 8.1 Layers

| Layer | Position | Corresponding readings |
|---|---|---|
| **L0** | topological counting layer | Σ(6−deg)=12 frame by frame, crystallite close packing, dangling-edge evolution |
| **L1** | dynamical layer | frame evolution, creation and annihilation, net-annihilation effect (gravity), three-tier contact readings 12/42/50 |
| **L2** | five-form recognition layer | topological phases such as chain transmission, closed loops, density gradients |
| **L3** | engineering visualisation layer | spectral fingerprints, quantified cosmological predictions |
| **L4** | evolution layer | long-time-scale evolution, net-annihilation portraits |

> **Notation discipline**: L0–L4 are **model-internal layers** and must not be mixed with external frameworks. Whenever classical physics or ΛCDM is meant, the term used is "external convention", never "L2 convention".

### 8.2 The unified entry point

```bash
# must be run from the repository root (the engine locates itself by relative paths)
python engine/openSPUM/openspum.py list        # list all runnable items
python engine/openSPUM/openspum.py all         # one shot: four invariants + unit tests + full-layer selftest + scoring
python engine/openSPUM/openspum.py arbitrate   # the ontological competition adjudication rig (see §11.2)
```

The entry point forces UTF-8 output at the environment layer, and the `--json` report is machine-readable (for CI gates and artifact archiving); all three pipeline configurations have been closed into the unified entry point.

### 8.3 Measured readings and conditions for reproduction

**Item structure**: 27 items = 24 selftests (L0 13 / L1 6 / L2 1 / L3 1 / L4 2 / core 1) + four invariants + unit tests + scoring.

**Measured** (re-measured 2026-11-22; original record 2026-11-20, Windows / Python 3.13.18):

| Environment | Result | Note |
|---|---|---|
| dependencies complete (pytest + numpy) | **27/27 pass** | baseline reading (reproduced identically 2026-11-22) |
| bare environment (no third-party libraries) | 21/27 pass, 6 fail | see the table below (2026-11-20 record) |

Unit-test count: **211** (the unittest discovery count of `unit:engine-tests`, re-measured 2026-11-22; the 2026-11-20 record was 213 — the difference comes from additions and removals in the test set itself, so the date must be quoted).

The 6 failures in the bare environment (2026-11-20 record) — **5 are missing dependencies, 1 is a scoring verdict (unrelated to dependencies), and not one is a theory or implementation failure**:

| Failing item | Reason |
|---|---|
| `unit:engine-tests` | pytest missing (unittest discovers 213 tests, 2 collection errors) |
| `selftest:l0/l0_gpu.py` | numpy missing |
| `selftest:l0/l0_locality.py` | numpy reached indirectly through l0_gpu |
| `selftest:l0/l0_project.py` | numpy missing |
| `selftest:l0/l0_topology.py` | numpy missing |
| `score:SPUM_System_Outline.md` | the old scoring verdict in the bare environment (see the scorer version note in 8.4; it has turned PASS with dependencies complete) |

**Dependency convention**: zero new dependencies on the main path; unit tests need pytest, and the four L0 selftests need numpy. Before reproducing, run:

```bash
pip install pytest numpy      # needed only by the test chain
```

The entry point currently has no dependency-skip switch. This means that "clone and reproduce" does not hold in a bare environment — the conditions under which it does hold are written out in the two lines above. This is a registered engineering gap (§11.1 item 2).

### 8.4 The scoring gate

The scorer's verdict on the two main documents (**re-measured 2026-11-22**; the first 2026-11-20 record was ROLLBACK, which turned PASS after the scorer upgrade):

| Document | Four-dimensional readings | LE | Verdict | Warnings |
|---|---|---|---|---|
| `SPUM_System_Outline.md` | A80 / B95 / C80 / D85 | 1 | **PASS** | N022 (SPUM graph theory) not covered |
| `knowledge.md` (source repository only) | A90 / B90 / C100 / D85 | 0 | **PASS** | — |

The rules are in `engine/tools/score_calculator.py` (scorer v5.0): any dimension < 50 → ROLLBACK; **LE ≥ 2 → ROLLBACK**; all four dimensions ≥ 70 with LE ≤ 1 → PASS. Both documents now pass the gate.

> **Scorer version note**: the verdict rule cited in the first edition of this document (2026-11-20) came from `engine/core/src/core/review.py` (a four-dimensional review gate), under which both main documents were judged ROLLBACK. The scorer was later upgraded to `engine/tools/score_calculator.py` (v5.0, N001–N022 vocabulary alignment + L0.5 dependency detection), which is what the unified entry point `openspum.py score` calls, and the re-measurement turned PASS. `review.py` is retained as the protocol-layer four-dimensional review interface; the two judge on different dimensions, and **the version must be stated when citing**.

What the scorer measures is **the documents' coverage of the knowledge network and their "ladder dependency"**, not whether the theory is true. A PASS does not mean the theory has been proven either — it means "the document has wired the knowledge network up and brought hierarchical dependency below the threshold". A gate is a gate: **pass is pass and fail is fail**, and this document registers it honestly rather than moving it into a footnote.

### 8.5 System status (as of the baseline date)

| Line | Status |
|---|---|
| **theory** | the axiom system is closed: A0 is the only root, A1–A5 introduced explicitly once, and the seven-layer derivation chain of `SPUM_System_Outline.md` v5.2 is the sole authority; the former global synchrony constraint M0 has been assigned to A0's discreteness corollary as Theorem T0 |
| **empirics** | three external readings landed: intra-cluster z–σ positive correlation over 2090 galaxies in 10 SDSS clusters at 10/10; SPARC 175-galaxy rotation curves at 94.3% valid (AIC/BIC better than NFW); the independent thermodiffusive-torque branch repeated over 4 experimental days. In addition there are the N015/N016 anchor-drift readings (Δμ minimum 6.16) |
| **engineering** | **211** unit tests in `engine/` (unittest discovery count of `unit:engine-tests`, re-measured 2026-11-22); full self-check through the unified entry point **27/27 pass** (dependencies complete) / 21/27 (bare environment); CI is a real gate (paths, PYTHONPATH, the scorer exemption system and the Merkle hash verification chain all fixed); the anti-pattern scorer is wired into the gate and both main documents **pass** (v5.0 scorer) |
| **ecosystem** | cross-domain reduction subnet of 13 fields, registry of **500 unique nodes / 580 edges** (22 + 478; PROG 57 / SOC 53 / GEO 38); the spum-node MCP inference node online publicly (10 tools, reduce／restore skill loop closed); the teaching layer *Water and the Star* in illustrated form; the three-tier participation ladder with the Gitee dual channel |

---

## 9. Evidence status and limitations

### 9.1 Verified (three columns)

"Verified" is hard only when three columns each stand on their own: **derivation check** (is there a proof), **implementation check** (does the code run green), **external-data check** (is there outside data backing it).

| Item | Layer | Derivation check | Implementation check | External-data check |
|---|---|---|---|---|
| closure conservation Σ(6−deg)=12 | L0 | T1b, T2 proved (pure integers, no π) | frame-by-frame self-check all green | not applicable (the noumenal layer has no external counterpart) |
| three-tier contact readings 12 / 42 / 50 | L0 / L1 | T1b+T2 ／ T5+A6+C10 ／ definition C7 | three configurations self-check green, out-of-bounds register complete | kissing number 12 backed by an external theorem (1953); 42 is an internal truncation reading |
| imperfection theorem (graph + geometric versions) | L0 | proved (three mechanisms), locally reachable / globally unreachable | evolution selftest passes | not applicable |
| single-frame boundedness T0 | L0 | derived from A0's discreteness + A2 (a corollary, not an assumption) | self-check passes | not applicable |
| subgraph co-motion rotation curves | L2 / L3 | the model supplies it | pipeline runs | SPARC 175, 94.3% valid, AIC/BIC better than NFW |
| intra-cluster z–σ positive correlation | L3 | — | pipeline runs | 2090 galaxies in 10 SDSS clusters, 10/10 (ρ = 0.30) |
| morphology–redshift correlation | L3 | — | pipeline runs | 10/10 supported |
| thermodiffusive torque (independent branch) | experiment | independent of this document's theorem chain | apparatus reproducible | 4 experimental days repeated, f₀ = 0.997 Hz, R_type ≈ 2.5 |
| engine structural self-check | engineering | — | 27/27 (dependencies complete) ／ 21/27 (bare) | not applicable |

### 9.2 To be verified

| Item | Current reading | What is missing |
|---|---|---|
| P2 spectral-line wavelength dependence | in simulation, SII correlates with σ significantly (ρ = +0.126, p = 0.005); on the real sample at n = 13 neither Hα nor Hβ reaches significance (p > 0.25) | high-resolution spectra + a larger real sample |
| P3 intra-cluster σ gradient × rotation curves | not run | SPARC × SDSS cross matching |
| proton/electron mass ratio R ≈ 1836.15 | γ ≈ 153 back-inferred from the measured value | a rigorous topological computation of γ (forward derivation not yet achieved) |
| A4 density-envelope rule | simulation confirms the peak at level 4; a single power law ρ ∝ r⁻³ is falsified | proposal pending merge (v1.1) |
| discriminatory power of the expansion mechanism | **L4 single-centre layer observationally degenerate**: rho_bg is identically −1.0000 (a bookkeeping identity with zero discriminating power), rho_core is a rule reading | **observer-viewpoint face sampling** (CTL-004 / COG-008), or a proof that this layer is inseparable |

### 9.3 To be completed (⏸️, not falsified)

| No. | Problem | Correct diagnosis |
|---|---|---|
| Conflict One | quantification of redshift and global σ evolution | the convention is unified as the hop-count potential difference ΔN = ∫σ dr; **the frame-dynamical form of σ(l) along the light path is pending**, and **the normalization constant k is to be determined** |
| Conflict Two | the induction of the force law | **the inducing coordinate function is to be defined** (the Finsler-metric proposal, "embedded metric = Finsler metric", has not been adopted) |
| Conflict Three | multicentre contraction → apparent Hubble flow | **the observer anchoring bias is to be derived** (the horizon-projection formula for when the observer itself drifts in the σ field) |

The current state of the SPUM cosmological framework is **"⏸️ projection definitions pending"**, not "❌ mathematically inconsistent". Any review that judges "the L0 noumenon is inconsistent" using an external convention (classical physics / ΛCDM) must first restate the problem in L0's graph-theoretic language and prove that it violates the five-step frame rules or edge conservation; otherwise it is treated as a category error.

### 9.4 Registered negative results

A negative result is also a reading, and harder to fake than a positive one.

- **Drift control experiments (EXP-001/002/004, 540 turns of long dialogue)**: the protocol layer (vocabulary / closed-loop verification) is markedly effective for small models; **injecting axiom text gives no specific gain**; 7B-class models cannot carry a worldview, and deep fine-tuning collapses capability through the clash of two worldviews. The generalisation boundary drawn from this: the skill audience is positioned at agent workflows, while worldview-level qualitative change is expected above 70B (to be verified).
- **Control audit of expansion mechanisms**: the L4 single-centre-layer readings are co-predicted by both candidates, with `rho_bg` identically −1.0000 (a bookkeeping identity), so this layer has no discriminating power and is judged observationally degenerate (see §11.2 for details).
- **A4 density envelope**: a single power law ρ ∝ r⁻³ is rejected by measurement on both the CPU and GPU routes (4.19 / 1.87); the proposal that the peak sits at level 4 is still awaiting merge.


---

## 10. Declaration of boundaries

To prevent internal consistency from being misread as an external verdict, the following boundaries are cited together with this document:

1. **We do not claim that the three conflicts are resolved.** All three are ⏸️ projection definitions pending; the normalization constant k of Conflict One is likewise undetermined.
2. **We do not claim that the expansion mechanism has been adjudicated.** That contest is judged observationally degenerate at the L4 single-centre layer, and **no verdict of victory is given at that layer** — not "not yet adjudicated" but "not adjudicable at this layer".
3. **We do not claim jurisdiction over the external cosmic noumenon.** A reading inside the engine not supporting some noumenal statement does not mean the statement is falsified; L4 failing to read a projection ≠ the projection not existing.
4. **We promise no publication and no passing of peer review.** This document states the model's present state and annual goals, not commitments about results.
5. **Numerical conventions are layered.** Numbers that can be counted must display their counting chain; numbers that cannot (π, 16π ≈ 50.27, coordinates, tolerances, regular embeddings, minimum subtended angles) must be explicitly marked as L1 projections.
6. **Unfinished ≠ falsified.** Missing projection operators are marked ⏸️; only a proof that an observation is completely unreachable under L0 operations permits a ❌.
7. **We do not claim the scoring gate is passed** in any unconditional sense. **Re-measured 2026-11-22: both main documents are judged PASS under the v5.0 scorer** (§8.4); but the scorer measures document coverage and hierarchical dependency, not whether the theory is true — passing the gate does not mean the theory has been externally validated. Nor does this document claim that the ROLLBACK verdicts under the old scorer (`review.py`) have lapsed; the two judge on different dimensions and must be cited by version.
8. **We do not claim 27/27 in a bare environment.** 27/27 presupposes complete dependencies; details in §8.3.
9. **We do not claim that 42 follows directly from A1–A5.** 42 requires A6 (the ordering assumption) + C10 (face／edge mutual exclusion), and A6 is not at the axiom layer.
10. **We do not claim that the numbers here will never expire.** All engineering numbers in this document (registry size, test counts, scoring readings) drift as the repository evolves; the birth-certificate ledger (Appendix C) records a **snapshot at the baseline date**, not a constant. Cite with the date or recompute for yourself.

---

## 11. Roadmap

All items below are engineering and adjudication goals, each with a **criterion** and a **deliverable form**, containing no "will be published / will pass review" commitments.

### 11.1 Annual actions

**1. Close the loop on projection definitions: push at least one ⏸️ to computability**
Among Conflict One (frame dynamics + normalization constant k), Conflict Two (inducing coordinates) and Conflict Three (anchoring bias), choose one, supply the projection operator and run out a quantitative reading. Criterion: that item moves from ⏸️ to "projection operator supplied + at least one quantitative reading comparable with external data"; if not closed, it stays ⏸️ with a statement of where it is stuck. Deliverable: one directory under `engine/experiments/` = script + report + three-state conclusion.

**2. From "the implementation did not crash" to "axioms → code faithfulness"**
Push self-check coverage from "structural self-consistency" to "every key number carries a birth certificate": every number entering the main text must trace back to a repeatable counting operation (the quadruple), otherwise it is marked "to be verified" (ledger in Appendix C). Criterion: 100% of key numbers traceable or marked; the entry point's JSON report wired into the CI gate and covering all layers; the gate report must **distinguish "missing dependency" from "implementation failure"** and add a dependency-skip switch (`--exclude-deps`). Deliverable: gate artifact + number ledger.

**3. Wire the empirical layer into the unified entry point**
Bring existing `engine/experiments/` outputs (the nuclear-physics p0_gate report, the cosmological P0/P1/P2 pipelines, thermodynamic experimental-day data, five-form coupling) into the unified entry point and gate, so that "did it run, is it green" can be watched by a machine. Criterion: each experiment = script + `report.json` + one CI gate + a three-state conclusion. This discipline applies as internal convention to the experiment layer and does not become the sole project-wide metric. Deliverable: new entry-point jobs + gate configuration.

**4. Turn the scoring gate to PASS (achieved; moving on to "clear the warnings")**
- **Re-measured 2026-11-22: both main documents are judged PASS under the v5.0 scorer** (Outline A80/B95/C80/D85, LE=1; knowledge A90/B90/C100/D85, LE=0; §8.4). Of the original goal "judged PASS or WARN with warnings cleared", **PASS has been achieved, warnings remain** — `SPUM_System_Outline.md` still carries 1 warning (N022 / SPUM graph theory not covered).
- Remaining work: add the mapping from `SPUM_System_Outline.md` to N022 (SPUM graph theory) and clear the warning. Criterion: the Outline's warnings drop to zero, and the scorer version and judging convention are stated explicitly in the documents (to prevent another version ambiguity like the note in §8.4). Deliverable: gate report + changed scoring configuration + the N022 mapping section in the Outline.

**5. The Qingmeng engine: from "injecting SPUM" to "an LLM that runs on relations defining existence"**
The path is not more injection but a change of mechanism: let the relational network become the model's own data structure and reasoning scaffold. By the ruling of ITER-024, a worldview is an emergence after closure — the corpus and the reasoning mechanism must form a walkable closed network, not a heap of definitions. Three layers of internalisation:

1. **data layer**: training corpora are no longer dominated by definitional text but generated from the ⟨P,ε⟩ registry (500 nodes / 580 edges) as **walkable trajectory corpora** — each sample is a derivation path along edges (anchor → unfold → backtrack). What the model learns is how the network walks, not recitation of nodes.
2. **reasoning layer**: place the verified discrete reasoning kernel (`l0_discrete_reasoning` v1.3: five rules + V⁻ dangling-end deletion + bridge dominance) as a structural constraint above the LLM's generation layer — generate candidates → verify on the graph → prune dangling ends. "Concepts the model utters" must be anchorable on the graph; generation that cannot be anchored is pruned as a dangling end.
3. **scale expectation**: the qualitative change from closed-loop emergence is expected at the 70B level; at 7B–32B what is being done is **mechanism validation** (discriminating the internalisation path against the injection path), not a sprint for qualitative change.

Criterion: design an "internalisation vs injection" discriminating experiment (same model scale, same task, two paths compared) and run out reproducible readings. If the internalisation path shows a significant gain over the injection baseline on anchor retention / reasoning consistency at the same scale, mechanism validation passes; if there is no difference, register a negative result and locate the reason (insufficient data layer / reasoning-layer constraint never triggered / scale too small). Deliverable: experiment directory (script + report.json + three-state conclusion), with readings written back into §9.

### 11.2 Ontological competition: discriminability

Expansion mechanism A (multicentre contraction) and B (matter discreteness) undergo a discriminating-power test at the L4 evolution layer (four combinations of vminus dense/dangling × cap12/cap64). Results:

- `rho_bg` across all four combinations is **identically −1.0000** — a **bookkeeping identity**, zero discriminating power, not mechanistic evidence;
- `rho_core` varies with the rules — a **rule reading**, not a mechanism reading;
- **both A and B predict "net annihilation in the core + net creation in the background"** — that reading is co-predicted by both candidates.

Hence the readings at this layer have no discriminating power and are judged **observationally degenerate at the L4 single-centre layer**, with no verdict of victory. A's differentiating claim (expansion = horizon projection) lies on the observer-viewpoint face (CTL-004 / COG-008), which this layer **does not sample** — an absent reading does not mean the claim fails.

The annual goal has two routes: let the rig sample observer drift and strive for a reading **both candidates do not co-predict**; or explicitly register "this layer is inseparable" and give the boundary definition of "which layer could possibly separate them" — **admitting that it cannot be measured is also a conclusion**.

Criterion: one of three states — **discriminating power > 0 with a winner** / **the layer is inseparable (with a layered boundary definition)** / **to be verified (with the blocking point)**. All three count as acceptable; only "claiming a winner from a co-predicted reading" is unacceptable. Deliverable: adjudication artifact + discriminating-power audit report + updated conflict-report status, with the hash chain intact.

**Three-layer qualification of the rig** (all three required for citation): ① it judges only the engine's internal consistency, not the external universe's expansion noumenon; ② it judges only the L4 single-centre layer, which has already been found observationally degenerate; ③ zero discriminating power ≠ evidence. Citation discipline: **no single-sided hit rate may be cited on its own**; it must always be cited together with "L4 single-centre layer observationally degenerate".

### 11.3 Mid-term goals (2027–2028)

| Direction | Goal | Criterion |
|---|---|---|
| theory | all three ⏸️ projection definitions closed, or a precise statement of where they block | at least one advanced each year; anything not closed must state where it is stuck and what it needs |
| cosmology | expansion mechanism: produce a reading with discriminating power > 0, or register "the layer is inseparable" | one of three states: a winner ／ inseparable (with boundary) ／ to be verified (with the blocking point) |
| engineering | 100% of the experiment layer wired into the gate; scoring-gate warnings cleared (**PASS achieved 2026-11-22**) | each experiment = script + report.json + CI gate + three-state; the Outline's N022 coverage completed and warnings at zero |
| LLM | the Qingmeng internalisation-vs-injection discriminating experiment completed | same-scale comparative readings on disk; mechanism validation passes or a negative result registered |
| ecosystem | the participation system completes its first cycle | first validators promoted; at least one external counterexample enters the hold-for-ruling register with a three-state conclusion |
| infrastructure | multi-point deployment of MCP nodes | at least 2 public nodes, with spum_hash consistency checks routine |
| entry | the spum.cn website online | positioned as an entry mirror (the source of truth always being this repository), including the participation chain |

### 11.4 Long-term vision (2028+)

The following is **this repository's own list of obligations**, not a prophecy about the outside world:

1. **The evidence grade shrinks year by year**: every migration ⏸️ → ✅ is driven by a reproducible experiment; the whitepaper is published annually, so readings are directly comparable year on year — the evidence-grade table is this project's progress bar.
2. **Make objections cheap**: "set rules → run evolution → watch emergence" must become a public method any objector can execute alone: clone the repository and all readings reproduce, any counterexample has a formal channel into the adjudication process, and adjudication conclusions are published in three states. **Testing SPUM does not require believing SPUM, only running it** — provided the dependencies are complete (§8.3); compressing "install the dependencies" into one command is itself one of the engineering goals.
3. **Differentiating predictions await external test**: the rotation-curve reading without dark matter, the topological origin of charge, the finite electron size 4κ — the final adjudication lies with the observing community. This repository's obligation is to make "testable" real (operators executable, readings reproducible, predictions falsifiable), not to prejudge the results.
4. **The cross-domain reduction network keeps growing**: beyond the 13-field subnet, every new edge must pass anchor validation (tracing back to the axiom layer) before it can be admitted — the network's growth is guaranteed in quality by protocol, not in size by volume of noise.
5. **Exporting the paradigm's methodology**: the complete third-generation-physics workflow (rule set → frame engine → emergent readings → three-state evidence grading → adjudication process) is settled into a reusable research paradigm, for any team that wants to study other discrete systems with an isomorphic method.
6. **A relation-first language model**: the long-range extension of the Qingmeng internalisation route — when a language model's corpus, reasoning and correction mechanisms all take the ⟨P,ε⟩ relational network as scaffold, is "running on relations defining existence" identifiable at the behavioural level (anchor stability, anti-pattern immunity, derivation closure rate)? Scale and architecture are not presupposed; the criteria are registered first.

---

## 12. How to take part

### 12.1 The minimal reproduction path

```bash
cd spum-core                                  # repository root
pip install pytest numpy                      # needed only by the test chain; zero new dependencies on the main path
python engine/openSPUM/openspum.py all         # full self-check (four invariants + unit tests + full-layer selftest + scoring)
python engine/openSPUM/openspum.py readout     # three-tier contact readings: icosa12 → 12/42/50
python engine/openSPUM/openspum.py arbitrate   # the ontological competition adjudication rig (see §11.2)
python engine/tools/repro_core_invariants.py   # reproduction of the four invariants
```

### 12.2 Submitting conflicts and findings

The repository maintains a "hold-for-ruling register" (source repository only) for formal submissions of theoretical conflicts, new findings and new insights. Filing has three states: **adopted** (updating the axiom-layer conclusion) / **rejected** (leaving things as they are with a reason that can be written back) / **to be verified** (entered on the experiment list). Each submission carries a sidecar manifest of the same name (artifact / producer / generated_at / sha256), keeping the hash chain intact. The adjudication rig produces only adjudication materials and recommendations; **final adoption or rejection is decided and written back by the human core**.

### 12.3 Current items held for ruling

| No. | Type | Severity | Subject | Status |
|---|---|---|---|---|
| conflict-report-20261118-001 | theoretical conflict | major | expansion mechanism: multicentre contraction (COSM-002/006) vs the matter-discreteness mechanism | **to be verified · L4 single-centre layer observationally degenerate** (adjudication material feedback-verdict-20261118-001) |

---

## Appendix A　Terms and notation

> Inclusion principle: include whatever appears in the main text; give a definition where one can be given; mark "to be supplied" explicitly where one cannot — never pretend something has been defined.

### A.1 Noumenon and counting

| Notation / term | Definition | Source |
|---|---|---|
| **⟨P, ε⟩** | the relational network: node set P + edge set ε (undirected, binary, unweighted) | A1 |
| **A0 relations define existence** | existence = confirmed by relations = exclusive occupancy of one network position (deg ≥ 1) | §2.1 |
| **κ** | the minimal difference scale, the native unit of every spatial scale; a contact point exclusively occupies area κ² | A2 |
| **D_max = 4κ** | the critical diameter of a crystallite (radius 2κ), derived jointly from A2 and T0 | Theorem T8 |
| **combinatorial 12** | the most saturated symmetric solution of closure conservation (n=12, d=5), purely combinatorial counting | T1b / T2 |
| **kissing 12** | the geometric capacity of equal spheres in three dimensions (an L1 projection reading) | external theorem (1953) + NT-T6 |
| **truncated 42** | 12 vertex sites + 30 edge sites, filled to the maximum under A6 face/edge mutual exclusion | T5 + A6 + C10 |
| **capacity 50** | 30 edge sites + 20 face sites = E + F (a combinatorial capacity definition) | C7 |
| **positions 62** | 12 + 30 + 20, the arithmetic sum of all positions (not cited as a reading) | `SPUM2611.md` §8 |
| **RULE-COUNT quadruple** | object → counting operation → value → constraint; a number without a counting operation is marked "to be verified" | §3.1 |

### A.2 Dynamics

| Notation / term | Definition | Source |
|---|---|---|
| **τ** | frame length (the time tick of one frame) | five-step frame |
| **five-step frame** | create → connect → change volume → judge → delete; one deletion per frame, no cascades | §5.1 |
| **dangling edge** | an edge whose endpoint's degree will drop below 2 at the end of the frame; deleted only once per frame | §5.1 |
| **VSPT** | virtual-face particle tree: the structure formed by unrealized connections, with growth anchoring k≥3, branch locking at 120°, and a self-inhibiting density envelope | A4 |
| **VCAP** | cooperative annihilation of adjacent virtual faces: current; dual excitation: electromagnetic radiation | A5 |
| **→_σ** | the L0 native direction signal: the direction of the local exclusive-density difference | A5 |
| **∇σ** | an **L1 macroscopic reading** (not an L0 quantity and not to be written interchangeably with →_σ) | §6.2 |
| **σ = \|P\|/\|ε\|** | spatial density: node count／edge count; ⟨deg⟩ = 2/σ | Outline §1 |
| **net annihilation** | annihilation events minus creation events per frame; gravity is the space flow driven by net annihilation | §6.2 |
| **c = 4κ/τ** | the ceiling on rope-wave propagation rate (does not constrain space flow itself) | `SPUM2611.md` §8 |

### A.3 Structure

| Term | Definition |
|---|---|
| **crystallite** | a saturated space particle: D = 4κ, deg ≤ 42, purely real and closed |
| **crystallite knot** | a combination and close packing of several crystallites, whose properties are fixed by the count, the adjacency pattern and the gap vector |
| **eternal particle** | a topologically locked structure of several crystallites (the 12-crystallite closed shell ／ the 13+ gap structure) |
| **material particle** | the icosahedral locking of 12 eternal particles (a proton keeps 2 outward openings, an outward opening fraction of 4.17%) |
| **closed shell (12 crystallites)** | the first gap-free structure, with zero relation-flow exchange with the outside and only native gravity remaining → dark-matter candidate |

### A.4 Readings and experiments

| Notation | Definition | Status |
|---|---|---|
| **ΔN = ∫σ dr** | hop-count potential difference: the hop-count integral a photon accumulates along its path | convention unified |
| **k** | the redshift normalization constant (z = k·ΔN difference) | **to be determined** (Conflict One) |
| **Δμ** | anchor drift rate | value 6.16 (N016 minimum), criteria in GT-006 |
| **γ** | internal coupling enhancement factor (the coupling term of T11 rest mass) | back-inferred from 1836.15 as ≈ 153; forward derivation not achieved |
| **f₀** | characteristic frequency of the competitive-force model (0.997 Hz) | **definition to be supplied** (experiment's own paper) |
| **R_type** | cross-condition type ratio (≈ 2.5) | **definition to be supplied** (experiment's own paper) |
| **LE** | ladder-dependency degree (a scorer metric; ≥ 2 means ROLLBACK) | `score_calculator.py` |

### A.5 Layers and states

| Notation | Definition |
|---|---|
| **L0** | topological counting layer (pure integers, no metric／π／angles) |
| **L1** | dynamical layer; also used to mark "projection readings" (volume, sphere, subtended angle) |
| **L2** | **five-form recognition layer** (topological phase recognition; not to be mixed with the "classical physics／ΛCDM convention") |
| **L3** | engineering visualisation layer (spectral fingerprints, quantified predictions) |
| **L4** | evolution layer (long time scales, net-annihilation portraits) |
| **✅ / to be verified / ⏸️** | the three states: verified / to be verified / to be completed (⏸️ is not ❌) |

---

## Appendix B　Sketches of the key proofs

> Only sketches, not the full text — the full text is in `SPUM2611.md` and the branch documents. The purpose of a sketch is to let a reviewer see at a glance whether this step has been proved or not.

### B.1　T0 single-frame boundedness (a corollary, not an input)

**Premises**: A0 (discrete: to exist is to be countable, and countable is finite) + A2 (exclusive occupancy, minimal scale κ).
**Conclusion**: the number of edges that can change within one frame has an upper bound C, and C is independent of the total node count N.
**Sketch**: discrete → countable → the actions completed within one frame are finite; any relation change must land on an exclusive site of ≥ κ², so the number of changes a single frame can process is capped by "exclusive area". **The independence of C from N is carried by A2**, not assumed.
**Boundary**: this is an **upper bound**, not a specific value; the specific value must be measured in the engine.

### B.2　T1b face partition (2 → 6 → 12)

**Premises**: one distinction yields only two ends (difference can only split in two) + an edge belongs to exactly two faces (two-sidedness) + a saturated half-pool is a complete graph.
**Conclusion**: 2 → 6 → 12, with no metric, radius, π or Euler identity anywhere along the way.
**Sketch**: two-sidedness ⟹ n − 2 = 2 ⟹ n = 4; half-pool K₄ ⟹ C(4,2) = 6; the two halves sum to 12.
**Boundary**: what it gives is **where 12 comes from**, not "12 is a constant of the universe" — the latter is T2's job.

### B.3　T2 / T3 the topological constant and the combinatorial signature

**Premises**: A3 closure conservation (complete triangulation, χ = 2) + uniform saturation.
**Conclusion**: Σ(6 − deg) = 12; the most saturated symmetric solution n = 12, d = 5; and hence |ε| = 30, |F| = 20.
**Sketch**: with uniform degree d and node count n ⟹ n(6 − d) = 12 ⟹ three integer solutions (4,3) (6,4) (12,5); d = 6 makes Σ = 0, violating conservation, so d ≤ 5; close packing demands the maximal degree ⟹ uniquely (12,5). 12×5 = 60 = 2|ε| ⟹ |ε| = 30; the Euler relation ⟹ |F| = 20.
**Boundary**: all three solutions are closed, **only one is saturated**. "12 is forced" means "forced under the close-packing requirement", not "closure conservation can only give 12".

### B.4　T5 / C8 the truncation of 42

**Premises**: T2/T3 (12 vertices + 30 edges + 20 faces) + A6 (edge-gap priority) + C10 (face sites and edge sites are mutually exclusive).
**Conclusion**: 42 ≤ 50 < 62; 42 is the reading evolution actually reaches, 50 is the capacity, 62 is the position count.
**Sketch**: 12 + 30 = 42 (vertex sites and edge sites can be occupied simultaneously); 30 + 20 = 50 (the capacity upper bound); 12 + 30 + 20 = 62 (all positions). Mutual exclusion raises "edge sites first" from an ordering preference to a necessity.
**Boundary**: **the necessity of 42 depends on A6** — A6 is not an axiom. This sentence must appear in the same frame as 42.

### B.5　The imperfection theorem (two versions)

**Premises**: the five-step frame (at least one creation and one deletion per frame) + A2 (exclusive occupancy) + packing rigidity.
**Conclusion**: a global "no dangling ends and at rest" is unreachable; local closure is reachable (the 12 closed shell, the 42 cluster).
**Sketch**: three mechanisms — creation side (filling a gap necessarily produces more gaps), closure side (internal creation suppressed while annihilation is free), deletion side (deleting an edge creates a new dangling end at its far end).
**Boundary**: **local reachability is half of the theorem**; omit it and "the 12 closed shell is perfect" becomes a counterexample.

---

## Appendix C　Ledger of birth certificates for the numbers

> Every number that enters the main text is given here along with "how it is counted, which layer it belongs to, and what state it is in now".

| Number | Value | Counting operation | Layer | Status |
|---|---|---|---|---|
| 2 | 2 | one distinction yields only two ends | L0 | ✅ |
| 6 | 6 | saturated half-pool = K₄, C(4,2) = 6 | L0 | ✅ |
| 12 (combinatorial) | 12 | 6 + 6; equivalently the most saturated solution of n(6−d)=12 | L0 | ✅ |
| 30 | 30 | 12×5 = 60 = 2\|ε\| | L0 | ✅ |
| 20 | 20 | the Euler relation gives it from 12/30 (χ = 2) | L0 | ✅ |
| 12 (kissing) | 12 | an equal sphere at each of the twelve vertices, tangency verified one by one | L1 projection | ✅ co-occurring (NT-T6 open) |
| 42 | 42 | 12 vertex sites + 30 edge sites, taken to the maximum under A6 mutual exclusion | L1 truncation | ✅ |
| 50 | 50 | 30 edge sites + 20 face sites = E + F | L1 capacity | ✅ (definition) |
| 62 | 62 | 12 + 30 + 20 | L1 | registered |
| 16π | ≈ 50.27 | the sphere-surface-area formula (continuous geometry) | **L1 projection** | uncountable, must be marked |
| 4κ | 4κ | critical diameter derived from A2 + T0 | mixed | ✅ (derivation) |
| 4.17% | 4.17% | a proton's 2 outward openings ／ total openings | L1 projection | ✅ (`SPUM2610.md` §5) |
| 1836.15 | 1836.15 | **an externally measured constant** (not a count of this project) | external | to be verified (forward derivation of γ not achieved) |
| 153 | ≈153 | γ back-inferred from 1836.15 | back-inference | to be verified |
| 6.16 | 6.16 | the N016 measured minimum Δμ | experiment | ✅ (0/18 pass the threshold) |
| 0.30 | 0.30 | the mean z–σ correlation coefficient over 10 SDSS clusters | external data | ✅ (10/10) |
| 94.3% | 94.3% | the fraction of the SPARC 175 galaxies passing the criteria | external data | ✅ |
| 27 | 27 | 24 selftests + four invariants + unit tests + scoring | engineering | ✅ (dependencies complete) |
| 21 | 21 | items passing in the bare environment | engineering | registered (§8.3) |
| 211 | 211 | unittest discovery count of `unit:engine-tests` (re-measured 2026-11-22; the 2026-11-20 record was 213) | engineering | ✅ |
| 500 / 580 | 500 / 580 | registry unique nodes ／ valid edges (22 + 478) | engineering | ✅ (re-measured 2026-11-22; the 2026-11-20 record was 480 = 22 + 458) |

---

## Appendix D　Derivation chain → section cross-reference

| Derivation stage | Content | Location in this document |
|---|---|---|
| A0 | relations define existence (the only root) | §2.1 |
| T0 | single-frame boundedness (a corollary, not an input) | §9.1, Appendix B.1 |
| difference | relational binarity is the minimal difference; splitting in two | §2.3 |
| genesis of geometry | 2 → 6 → 12 (T1b, face partition) | §3.1 |
| counting layers | combinatorial 12 / kissing 12 / truncated 42 / capacity 50 (positions 62) | §3.2 |
| geometric emergence | T2/T3: 12 / 30 / 20, the regular icosahedron as the unique saturated solution | §3.3 |
| the demotion of π | π belongs only to projections and never enters the counting chain | §3.4 |
| space particles | volume = projection of degree; unique identity; existence is spherical | §4.1 |
| crystallites | D_max = 4κ; saturation; combinatorial rigidity | §4.2 |
| scale resolution | crystallite / eternal particle / material particle | §4.3 |
| frames | the five-step frame and its irreducibility | §5.1 |
| imperfection | locally reachable, globally unreachable (dual mechanisms) | §5.2 |
| concentration | multidirectional topological reorganisation, net direction concentration | §6 |
| redshift | hop-count potential difference ΔN = ∫σ dr | §6.1 |
| electromagnetic／mass branch | A4/A5 → VSPT/VCAP; T10/T11 | §2.2, §4.1, §6.2 |
| engineering | L0–L4 implementation, self-check, scoring gate | §8 |
| evidence | three columns verified / to be verified / to be completed / negative | §9 |

---

## Appendix E　Ten common objections

**Q1　Is 42 proved or counted out?**
Counted out, and forced under two constraints (A6 mutual exclusion + the 30 edge sites of T2/T3). But it depends on an **ordering assumption** — so the correct statement is "42 needs A6", not "42 follows from A1–A5". Remove A6 and 42 falls back to a "preference".

**Q2　Is 12 the kissing number or not?**
Both and neither. The combinatorial 12 of L0 and the kissing 12 of L1 are **the same integer with two sources**, and the projection operator "combinatorial 12 → geometric 12" is not yet in place (NT-T6). So one may only say **co-occurrence**, not derivation. Any statement treating 12 as "the origin of three-dimensional space" is out of bounds.

**Q3　No dark matter — on what grounds do the rotation curves stand?**
On the grounds that the same set of graph rules gives readings of the same order of magnitude without a dark-matter term: SPARC 175 galaxies, 94.3% valid, AIC/BIC better than NFW. Its strength lies in "**not one extra free parameter**", not in "fitting prettily".

**Q4　Are the dimensions of the redshift formula consistent?**
Not unless there is a k. z is dimensionless and ΔN is an integer count, so it is written `z = k·(ΔN_s − ΔN_o)` with k marked to be determined. **Keeping only a `∝` and dodging k is hiding the quantitative gap inside a symbol** — that is not this project's discipline.

**Q5　Isn't this just fitting?**
The discriminator is order: **criterion first, data afterwards** counts as a prediction; data first, criterion adjusted afterwards counts as a fit. Every row of §7.1 states "what result would make it wrong" — what cannot supply that sentence is not called a prediction here.

**Q6　What does it mean that the scoring gate has not been passed?**
It means the document engineering fell short: LE over the limit, N022 not covered. The scorer measures knowledge-network coverage and hierarchical dependency, not whether the theory is true, so ROLLBACK does not mean the theory is refuted. But it is genuinely a gate — hence it is written in §8.4 and boundary declaration 7, not hidden in a footnote.

**Q7　Isn't 27/27 the system proving itself?**
Structural self-check proves "the implementation is self-consistent with the axioms and has not crashed"; it cannot prove "the noumenon is true". The real tests are the external readings (§6.3–6.4) and the falsifiable predictions (§7.1). The two levels cannot substitute for each other — which is why §9.1 splits into three columns.

**Q8　Is the imperfection theorem a tautology?**
No. A tautology would be "because every frame creates, rest is impossible". The substance of the theorem is the cut between **locally reachable ／ globally unreachable**: the 12 closed shell and the 42 cluster really have no dangling ends, and their existence proves precisely that the theorem is not saying "there is no perfection" but "perfection cannot be global".

**Q9　What is its relation to ΛCDM?**
Not a replacement of equations but a replacement of the noumenon. ΛCDM adds parameters on the same spacetime stage; SPUM removes the stage and keeps only the relational network. The two are comparable only at the **reading layer** (redshift, rotation curves, intra-cluster structure) and incommensurable at the noumenon layer — so judging L0 inconsistent directly with an external convention is a category error.

**Q10　Where should I start reading?**
Three routes: to be convinced, read §1 + *Water and the Star*; to review, read §9 + Appendix B + Appendix C; to run, read §8 + §12. **None of the three requires believing first.**

---

## References

**Documents in this repository (the source of this document's conventions)**

1. `SPUM2610.md` — full formalisation of §1–§9; the outward opening fraction of material particles (§5)
2. `SPUM2611.md` — axioms A0–A5, theorems T0–T11, counting chains C0–C9, glossary
3. `SPUM_System_Outline.md` (v5.2, 2026-11-13) — the seven-layer derivation chain, sole authority; the three-tier ruling on 12, the →_σ/∇σ layering, multidirectional topological reorganisation
4. `SPUM_Epistemic_Projection.md` — the epistemological layer (observer perturbation, double projection)
5. `SPUM_Language_Spec.md` — notation and writing conventions
6. `physics/teaching/water-and-the-star.md` — the teaching-layer entry point
7. `SPUM_Participation_Guide.md` — the three-tier participation ladder
8. *(source repository only)* the knowledge-network full text and its abridged edition, the node/edge registry (`500` nodes / `580` edges), the derivation tree, the module list and the adjudication protocol, plus the experiment directories (redshift verification, induced metric, rotation-curve pipeline, and the density-envelope proposal frame) and the conflict-report adjudication material
9. `engine/openSPUM/openspum.py` and `engine/openSPUM/src/l0–l4` — the unified entry point and the layered implementation (in the separate `OpenSPUM` code repository)
10. `engine/tools/score_calculator.py` — the v5.0 four-dimensional scoring and verdict rules (called by the unified entry point `openspum.py score`; the protocol layer additionally has the four-dimensional review gate `engine/core/src/core/review.py`, which judges on different dimensions and must be cited by version)

**External literature (used only for external readings and external theorems)**

11. Schütte, K. & van der Waerden, B. L. (1953) — the kissing number of equal spheres is 12
12. Lelli, F., McGaugh, S. S. & Schombert, J. M. (2016) — the SPARC galaxy rotation-curve sample (175 galaxies)
13. The SDSS cluster sample — the observational data used for intra-cluster z–σ and morphology–redshift correlations

---

> **Final declaration of the universe**: no stage, no clock, no pushing hand — only countless bubbles that, at the instant of tangency, weave a bubble ocean named the universe. This ocean has one verb only: **concentrate**. And concentration has no endpoint — because it is imperfect, it is eternal.

*SPUM 2027 Whitepaper · baseline date 2026-11-20 · Chinese source edition: gitee.com/space-particle-universe-model/spum-core · all readings reproducible via the §12.1 commands, dependency prerequisites in §8.3*
