# SPUM Epistemic Projection Theory — Paradigm Steadiness and Transition in a Relation Network

> **SPUM-CORE version: v4.4** | Scope: dedicated chapter on epistemology and meta-epistemology | On a par with `SPUM_System_Outline.md` v5.2
>
> **v4.4 changes (2026-12-03, derivation adjudication)**: the five ⏸️ items F.6 registered in v4.3 were each independently adjudicated and written back — ① COG-G1 accepted: Definition 2.2 split into two tiers, "ω-limit-set attractor A → D-perturbation return basin B(A)", dissolving self-reference; ② COG-G2 partly accepted: Proposition 2.3 demoted to a weak form (every orbit eventually enters a periodic orbit), with neutral periodic orbits and strong stability to be judged separately by recurrence counts; ③ COG-G3 accepted: the range of C changed from (0,1] to [0,1], with the domain |ε_c| ≥ 1 added, so C = 0 is reachable; ④ COG-G4 partly accepted: R ≥ 1 in Proposition 7.5 is carried by an explicit L0.5 projection convention, and Proposition 5.7 is demoted to a structural-analogy claim (⏸️ pending NT-T6); ⑤ COG-G5 accepted with amendment: Theorem 5.5 gains a second premise `E_maint(P′,t) ≤ E_recon(P′) < E_maint(P,t)`; the original single-condition sufficiency was refuted by a counting counter-example (old cumulative 220 / new cumulative 19010). **No new ontological claims** — all five items were notation self-reference or closure of the derivation chain; F.6 moves from pending clarification to the adjudication ledger.
>
> **v4.3 changes (2026-12-03)**: aligned with Outline v5.2 and the two **already adjudicated** changes of 11-22 / 11-23 — ① new §1.5 "L0.5 projection completeness contract" (three criteria + NT-T6 + the `unprojected` marker; source: an accepted item of the 2026-11-22 feedback verdict, **not a newly invented axiom**); ② new §6.5 "protocol-layer reconciliation mechanism" (the full expansion of Outline §6.5: GT-021 one-sided online property + the unique criterion of canonical status + multi-node complementarity); ③ §1.1 gains the event-level coverage-domain corollary of A2 (yinyang, core adjudication, parent node N005), the three-tier tagging of A3, and the ⏳ pending-merge tag of A4; ④ dangling cross-repository paths fixed — the Φ implementation lives in the independent `OpenSPUM` repository, and the source repository has no `src/spum_graph/`; ⑤ version and section provenance errors fixed (Outline v4.1→v5.2, §20→§6.1, §19→§3.3); ⑥ §7.2 gains a note on the S proxy (pointing to F.4); ⑦ F.1 gravitational reading aligned with the repository-wide ∇ΔN convention. This version **adds no ontological assertion**; it only writes adjudicated conclusions back into the chapter.
>
> **v4.2 changes (2026-11-18)**: new §1.2.1 "observer perturbation" (COG-008) — observation is perturbation; there is no external measuring bench. §1.2 had already dissolved the observer's **position** (neither inside nor outside); this section adds the **type of operation**: the act of observation is itself an edge-operation perturbation in ⟨P, ε⟩. Registration: node COG-008, five edges (N021→COG-008 derives_from, COG-002→COG-008 refines, N013→COG-008 refines, N007→COG-008 requires, COG-008→CTL-005 explains).
>
> **Terminology declaration**: every use of "energy", "cost" or "thermodynamics" in this document means **weighted counting of edge operations at the L0.5 level** (number of V⁺/V⁻ events, number of patch edges, per-frame operation ceiling), not reified into an energy substance of L2 physics, and introduces no "force" as a causal driver. Every use of "probability" means **the recurrence-count ratio of deterministic frame evolution over a finite perturbation set**, not a reification of probability. Both are grammatical discipline required by SPUM's anti-pattern self-check.

## Abstract

Taking the SPUM relational-network ontology ⟨P, ε⟩ as its sole substrate, this document raises Kuhn's theory of paradigms from empirical philosophy to a formalizable cognitive topology. Nine core contributions:

1. **Ontological foundation**: proving that a paradigm is not a set of beliefs but a **global projection coordinate system** on a cognitive subnetwork — a quintuple of relation-partition rules, dimension-selection rules, temporal-causal mounting rules, admissible-question rules, and admissible-evidence-encoding rules;
2. **Double projection theorem (strong and weak forms separable)**: cognition's projection onto the noumenal relation network cannot be eliminated — the one-dimensional temporal projection of the thinking layer is logically necessary (a universal law unbreachable by any medium), while the three-dimensional projection of the perceptual layer is the Pareto optimum for a carbon-based medium (a conditional assertion, migratable as the medium is enhanced); all knowledge is a cropped product after projection and never equals the noumenon;
3. **Incommensurability theorem**: commensurability defined by isomorphism of partition quotient graphs; two paradigms whose ways of partitioning relations differ are necessarily incommensurable, and no third-party neutral coordinate system can translate between them losslessly;
4. **Second law of cognitive thermodynamics**: maintenance cost and reconstruction cost defined by edge-operation counts; when the **two conditions** "the old paradigm's per-frame patching cost > the new paradigm's initial reconstruction cost ≥ the new paradigm's marginal maintenance cost" hold, the paradigm transition occurs topologically necessarily, automatically and irreversibly (v4.4 revision: the original single-condition sufficiency does not hold);
5. **Relational closure degree Φ**: a three-parameter quantitative criterion of paradigm quality, Φ = (C_self-consistency · S_stability)/R_redundancy, replacing the circular argument over "who judges a paradigm better" with a purely structural quantity, demonstrated by computation on three real knowledge systems;
6. **Metacognitive bootstrap**: SPUM offers no new paradigm, only the universal transformation grammar of all paradigms, and so escapes self-referential contradiction;
7. **Observer perturbation (§1.2.1)**: observation is not a static mapping from outside onto the noumenon but an edge-operation perturbation the observer applies to the observed subnetwork. There is no external measuring bench (degree 0 means non-existence); the reading is the result of the perturbation, not its narrator. This supplies the operational side of the double projection theorem — the structural side says "projection cannot be eliminated", the operational side says "projection is the trace of a perturbation";
8. **L0.5 projection completeness contract (§1.5)**: among the three criteria of the folded ledger, "homomorphism" and "boundary fidelity" are decided by the ledger, while "projection coverage" must be supplied by an external empirical contract; the Text→I projection operator NT-T6 remains open, and extraction omissions must be explicitly marked `unprojected` — preventing a false steady state in which "the ledger is all green but relations in the world have been lost". This is an item adjudicated on 2026-11-22, not a new axiom invented here;
9. **Protocol-layer reconciliation mechanism (§6.5)**: GT-021's one-sided online property yields "multi-node complementarity is not a vision but an engineering requirement"; a single node's output is novel by default, and the sole criterion of `canonical` is entry into the authoritative set `network/edges.txt`. This turns the incommensurability theorem into an executable discipline of cross-node reconciliation.

Conclusion: SPUM is neither a dogma that declares itself "unfalsifiable" nor a "testable" framework disguised as empirical science — it is **an applied meta-grammar prior to experience**: it stipulates the grammar of paradigm comparison, just as logic stipulates the grammar of inference. Its legitimacy is judged by **applied output** — whether it can supply a unified analytical language for different fields, reveal overlooked structural relations, and shift paradigm comparison from "who is right" to "whose topology is better" (Φ; §7.5 gives an applied demonstration). It does not accept empirical falsification, nor does it claim empirical necessity; its internal propositions remain non-closed and correctable (§F.5). It is not a new theory but a prior grammatical space for all theories.

## Keywords

SPUM; ⟨P, ε⟩ relation network; paradigm; projection coordinate system; double projection; projection migratability; incommensurability; cognitive thermodynamics; relational closure degree Φ; representative-edge-set bootstrap; metacognitive bootstrap; observer perturbation; no external measuring bench; L0.5 projection completeness contract; NT-T6; `unprojected` marker; protocol-layer reconciliation; GT-021 one-sided online property; yinyang coverage domain; applied meta-grammar prior to experience; formal epistemology; structural realism; discrete frames

---

## Meta-proposition of the whole book (setting the tone)

**The universe never speaks. The projector speaks. And we mistake the scratches on the projector for stars.**

---

# Preface: the historical position of this system

## P.1 Kuhn's achievement and three fundamental gaps

Kuhn's *Structure of Scientific Revolutions* accomplished **phenomenal description**: paradigms exist, paradigms are incommensurable, paradigms undergo transitions. Normal science, anomaly, crisis, revolution, gestalt switch — this narrative was the first to free the history of science from the myth of "rational cumulative progress" and to acknowledge how scientific communities actually operate.

But Kuhn never resolved three fundamental gaps:

| Gap | Kuhn's answer | Where the gap lies |
|------|-----------|----------|
| 1. What **is** a paradigm ontologically? | sociological explanation (community commitment, textbooks, training) | the paradigm is treated as a social event rather than a structural entity; no deep mechanism |
| 2. Why is incommensurability **necessary**? | linguistic difference (reference shift, standard change) | linguistic difference is a phenomenon, not a cause; no topological root |
| 3. How is scientific progress **judged as true, false, better, worse**? | truth suspended, appeal to community consensus | suspension equals abandoning judgement; no quantitative criterion |

## P.2 The suspensions of his successors

The philosophy of science after Kuhn each corrected a part but none reached the ontological layer:

- **Popper's falsificationism**: ties the criterion of progress to "falsifiability", but falsifiability is a property of propositions rather than of systems, and falsification verdicts go blind precisely during paradigm crises — anomalies never kill a paradigm immediately;
- **Lakatos' research programmes**: improves on Kuhn with "progressive/degenerating problem shifts", but the judgement of "progressive" still needs an external standard, and the protective belt of a programme's hard core is isomorphic to Kuhn's patching mechanism, still without a quantitative criterion;
- **Feyerabend's "anything goes"**: pushes incommensurability to the extreme and finally suspends every judgement, which amounts to declaring the bankruptcy of the philosophy of science;
- **SSK / Latour's actor-network**: reduces knowledge to social construction, still not answering "what structural constraints does construction obey".

The common disease: **all these theories stay at describing how paradigms work; none defines what a paradigm is.** The cause is not philosophical laziness but the lack of a sufficiently low-level ontological substrate — a graph-theoretic language in which "partition, projection, encoding, steadiness, transition" all receive strict definitions.

## P.3 Dialogue with formal epistemology and structural realism

This document does not reinvent the wheel — it plugs the tools of formal epistemology into a topological substrate and turns the ontological claims of structural realism into an executable rule set. The difference is a **difference of presupposition**: the sole presupposition here is the ⟨P, ε⟩ relation network; everything else is corollary.

### P.3.1 Formal epistemology: tools connectable, presuppositions replaceable

- **AGM belief revision** (Alchourrón, Gärdenfors & Makinson, 1985): formalization of contraction, revision and expansion. The patching mechanism here (Proposition 4.2) is the topological implementation of AGM's "revision" operation — an anomalous input forces the cognitive subnetwork to choose between "contracting the violated belief" and "expanding a patch edge"; and the question AGM never asked is precisely this document's R_crit: **when does revision fail, when does the whole coordinate system destabilize**. AGM operates at the single-belief level; here the cost of revision is cashed out as an edge-operation count (E_maint), making "revision cost" summable and comparable;
- **Bayesian epistemology** (Earman, 1992; Howson & Urbach, 1993): expresses degrees of belief as probability assignments. The relation to the Bayesian programme is **complementary, not competing**: (i) Bayesian updating is continuous rationality evidence by evidence, valid inside a coordinate system; (ii) paradigm transition is the discrete replacement of coordinate systems — priors and likelihoods are themselves determined by the coordinate system (the quintuple), so replacing the coordinate system is replacing the prior space, a step beyond the expressive range of the Bayesian framework. Here S_stability uses deterministic recurrence-count ratios in place of probability assignments (see the terminology declaration), meaningful only over a finite perturbation set;
- **Thagard's explanatory coherence** (ECHO, 1992): maximizes explanatory coherence over a connectionist network. Here C_self-consistency (the cost of the minimum feedback arc set) is the graph-theoretic sharpening of "consistency": ECHO approximates consistency maximization with a numeric network, while this document defines the lowest deletion cost of contradictory cycles with MFAS — two interconvertible versions of the same question; Φ adds the redundancy dimension R beyond C, making it a graph-theoretic generalization of ECHO.

### P.3.2 Structural realism: a forerunner in the same direction, missing three pieces

- **Epistemic structural realism (ESR, Worrall, 1989)**: continuous structure is retained across theories (e.g. Fresnel's equations surviving into Maxwell's theory). The incommensurability theorem here answers ESR's leftover question — why can structure be partly retained across theories? Because isomorphism of partition quotient graphs at a particular layer permits local translation (§6.4); but global incommensurability still holds;
- **Ontic structural realism (OSR, French & Ladyman, 2003; Ladyman & Ross, 2007)**: structure is the only noumenon. SPUM's primacy of ⟨P, ε⟩ runs in the same direction but supplies three pieces ESR/OSR lack:
  1. **Discretization**: SPUM rejects the continuum hypothesis — structure is not a field on a manifold but a discrete relation network under frame evolution;
  2. **Projection grammar**: OSR stops at "structure is the noumenon" and never explains the translation mechanism from structure to knowledge; SPUM's double projection axiom (§1.3) supplies the constrained path from structure to representation;
  3. **Comparative criterion**: OSR cannot answer "which of two structures is better"; SPUM's Φ (Chapter 7) supplies a computable comparative grammar.

## P.4 The claims of this document

**SPUM epistemology = the ontological foundation of Kuhn's system + the topological mechanism of cognitive science + the thermodynamic law of paradigm evolution + the two-tier projection constraint on human cognition**

Taking the **SPUM relational-network ontology** as its sole substrate, this book thoroughly topologizes, graph-theorizes, thermodynamizes and renders self-consistent Kuhn's empirical philosophy. The SPUM ontology has already been given in full by `SPUM_System_Outline.md` (⟨P, ε⟩, discrete frames, V⁺/V⁻, topological constant 12, imperfection theorem, σ and dv/dt ≤ const); this document does not repeat the derivation and builds the epistemological layer on top of it.

Results once complete:

- all epistemology, philosophy of science, the Chinese-versus-Western-medicine dispute, modes of reasoning, AI cognition and paradigm conflicts **obtain a unified comparative grammar and quantitative criteria**;
- paradigm competition obtains a purely structural quantitative criterion (Φ), no longer depending on authority, consensus or taste;
- SPUM itself obtains a bootstrap-consistent proof, able to judge every system without being dissolved by self-reference.

**This book is not a new theory but a correctable grammatical space for all theories, prior to experience and judged by applied output.**

## P.5 Structure of this document

Chapter 1 establishes cognitive ontology (relation network, layer decoupling, double projection, L0.5 projection completeness contract); Chapter 2 defines the paradigm as a projection coordinate system and gives its self-stabilizing mechanism; Chapters 3 and 4 characterize normal cognition and crisis dynamics; Chapter 5 gives the thermodynamic law of paradigm transition (the core chapter); Chapter 6 proves the topological necessity of incommensurability and gives the protocol-layer reconciliation mechanism as its engineering realization; Chapter 7 gives the quantitative criterion of paradigm quality Φ and demonstrates the computation on three real knowledge systems; Chapter 8 completes the metacognitive bootstrap; the final chapter summarizes the three-tier architecture and states the boundary with empirical science and the non-closure declaration. Appendix A is the symbol table; Appendix B maps the text onto SPUM's cognitive layer architecture (L0/L0.5/L1/L2) and the section numbers of the Outline §6.x.

---

# Chapter 1 Cognitive ontology: relation network, layer decoupling and the double projection theorem

## 1.1 SPUM ontological axioms (tracing Outline A0–A5)

The epistemological layer does not restate the ontological axioms; it traces the axiom system of `SPUM_System_Outline.md` v5.2 uniformly:

> **A0 (the sole ontological premise)**: relation defines existence — degree 0 = non-existence, degree ≥ 1 = minimal existence
> **A1**: relational binarity ε ∈ {0, 1} (connected or not)
> **A2**: exclusive occupancy — the tangent point exclusively occupies κ², indivisible
> **A3**: closure conservation Σ(6−deg(v)) = 12 (χ=2, topological invariant)
> **A4**: VSPT rule — virtual-face particle tree: k ≥ 3 anchoring, 120° branching, density envelope; growability is the topological origin of charge. ⏳ ③ the density envelope (hierarchical density rising then falling, peak at level 4) is a **proposal pending merge**, subject to the synchronized revision in the source repository's VSPT chemistry notes
> **A5**: VCAP rule — cooperative virtual-face annihilation = current + electromagnetic radiation

**Three-tier tagging of A3 (Outline §2.3 adjudication; must not be conflated)**: (a) combinatorial 12 = the L0 noumenal-layer count reading (counting operation under the presuppositions χ=2 + triangulation without holes + uniform saturation); (b) kissing number 12 = the L1 geometric projection reading; (c) "origin of three dimensions" = overreach, to be read as "co-occurrence". The projection operator from combinatorial 12 to geometric 12, **NT-T6, is not yet in place** (see §1.5). Every mention of 12 in this document follows this three-tier distinction.

**The event-level corollary of A2: the yinyang coverage domain (core adoption 2026-11-23, parent node N005)**: each V⁺ confirmation event divides the receptor subgraph S into "confirmable this time (yang)" and "not confirmable this time (yin)", the dividing line determined by S's own topology — **yin and yang are not two elements but the reachability bipartition of that relation**. Three adjudicated points: ① **it does not rise to a new axiom** (yin and yang are still defined by relation; degree 0 means non-existence); ② position is a **theorem-level corollary** of A2 exclusivity plus the locality of V⁺ — it appears beneath every layer not because "position is lower" but because V⁺ occurs at every layer; ③ the ontological criterion takes the **combinatorial semantics** (A2 exclusive competition / capacity margin), while geometric-occlusion semantics belong to the L1 projection layer (sensitive to discretization, without ontological standing). Measured reading (YB-001): for a uniform convex closed receptor the visible-cap fraction = **(1−R/d)/2**, and "tending to 1/2" **holds only in the limit d→∞**; at κ=6 the yang part is exactly **12 five-valent defect sites** (forced by χ=2). **Red line**: one may say only "not confirmed" (the noumenal event did not reach it), never "unobservable" (a property of the observer) — the latter violates layer discipline.

- $\mathcal{R}$ **has no dimension**: dimension is not an ontological property but only the coordinate grammar describing node positions (geometric genesis, SPUM cognitive layer L0.5);
- $\mathcal{R}$ **has no temporal order**: there is no "time itself", only a frame count — how many steps evolution has reached;
- $\mathcal{R}$ **has no primary/secondary and no causality**: all edges are equally primitive relational activity; causality is a human cropping product after temporal projection.

**The following constraints are not ontological axiom inputs (already demoted by the Outline)**: absence of dangling edges (minimum degree ≥ 2) is the stability condition of closed subgraphs; strict conservation of |ε| is a theoretical extrapolation. Both trace back to Outline §1.4.

Everything that exists is a **constrained projective emergence** of the relation network.

## 1.2 The layer-decoupling axiom (the core patch sealing dualism and self-reference paradox)

**Definition 1.2 (cognitive subnetwork)**: the cognitive subnetwork $\mathcal{R}_{cog} = (P_c, \varepsilon_c, w)$, where $\varepsilon_c \subseteq \varepsilon$ and $w: \varepsilon_c \to \mathbb{R}^+$ is the edge weight (activation strength). $\mathcal{R}_{cog}$ is a **self-referentially closed subset** of $\mathcal{R}$: every partition, encoding and recombination operation of the subnetwork acts only on representational relations inside $\varepsilon_c$, never directly on $\varepsilon \setminus \varepsilon_c$.

**Axiom 1.3 (layer decoupling)**:

> The cognitive subnetwork **does not directly operate on substrate relations of the noumenon**, only on "projected second-order representational relations".

**Proposition 1.4 (decoupling lemma)**: any change a cognitive operation makes to substrate relations of the noumenon is always indirect.

**Proof**: let the domain of cognitive operation φ be the representational layer of $\varepsilon_c$ (already-encoded relations). By the self-referential closure property, φ does not act directly on $\varepsilon \setminus \varepsilon_c$. If some φ did act directly on $\varepsilon \setminus \varepsilon_c$, then φ's domain would equal all of ε and the cognitive subnetwork would degenerate into the noumenon itself, contradicting the "proper subset" assumption. ∎

**Analogy**: a map can draw "the map itself", but that is **a re-projection of the map's projection**, not a replication of the real territory.

This dissolves two ancient paradoxes once and for all:

- **It does not fall into the dualism of "cognition inside or outside the world"**: the cognitive subnetwork is inside the noumenon, yet its operations are confined to its own representation — the inside/outside question is dissolved by layer decoupling; cognition is neither "inside" nor "outside" but a self-referentially closed region of operation within the noumenon;
- **It does not fall into the self-referential collapse of "the system describes itself"**: what the system describes is always the **representation of its representation**, not itself — between description and described there is always one layer of projection.

### 1.2.1 Observer perturbation (COG-008): observation is perturbation; no external measuring bench

> This section supplies the side §1.2 left unhandled. §1.2 dissolved the observer's **position** (neither "inside" nor "outside") but left the question of the **type of operation**: what is the act of observation itself in ⟨P, ε⟩? The answer here: **observation = perturbation**.

**Definition 1.2.1 (observer perturbation)**: let the observer subnetwork $\mathcal{R}_{obs} \subseteq \mathcal{R}$ be a self-referentially closed subnetwork. One observation is an edge operation $\phi_{obs}: \varepsilon_{obs} \to \varepsilon_{target}$, i.e. the observer applies one V⁺/V⁻ event to the observed subgraph and leaves a corresponding reading on its own $\varepsilon_{obs}$.

Three unavoidable corollaries follow:

1. **No external measuring bench**: there is no position outside $\mathcal{R}$ from which to observe $\mathcal{R}$. Any "observer" with no edge to the observed subgraph (degree 0) does not exist by A0 — not "hidden" but non-existent. Hence the "objective neutral bench" is a category error: it demands an external subject with no degree.
2. **Observation cannot be excluded by observation**: the observer's reading of itself is likewise obtained through a perturbation. Layer decoupling (§1.2) guarantees one layer of projection between description and described; **observer perturbation** further guarantees that this layer can never be penetrated to a "zero-perturbation reading".
3. **Perturbation need not come from outside**: cybernetics (CTL-005) assumes perturbation has an external injection source. Observer perturbation points out that **the act of observation is itself a perturbation source** — part of the change in the observed object's readings comes from the world and part from the act of "looking". Without separating the two, one cannot explain where the reconstruction cost in cognitive thermodynamics (§5) comes from.

**Correspondence with the N021/N015/N016 experiments** (not analogy but two readings of one phenomenon):

| Experimental reading | Observer-perturbation reading |
|-----------|--------------|
| dangling-end gradient norm is 2.5× the non-dangling end (p≈0) | observation leaves dangling ends in itself — the observer is not a clean window |
| anchor drift rate Δμ bottoms out at 6.16 (DeepCNN, 97.1% accuracy) | central imperfection: the observer's anchors oscillate perpetually and never "lock" |
| dangling ends cluster at semantic boundaries, 90.5% classification accuracy | the perturbation falls at the boundaries of the relation network — ambiguity is exactly where observation is most costly |

**Division of labour with COG-002 (double projection theorem)**: the double projection theorem is a **structural** proposition — cognition's projection onto the noumenon cannot be eliminated; observer perturbation is an **operational** proposition — the projection is not mapped from outside onto the noumenon but is the trace left by an internal perturbation. Together they dissolve the source of COG-003's (incommensurability) question: no third-party neutral coordinate system exists, because **even the act of "looking" happens inside the network being looked at**.

**Boundary declaration**: this section does not claim "the observer is unknowable" or any such agnosticism. Observation has readings, precision and error structure (N015/N016 give auditable metrics). It claims something more precise: **the reading is the result of the perturbation, not its narrator**. Any treatment of observation as the passive copying of "what is already so" is a variant of the first-projection fallacy (Corollary 1.8).

**Terminology**: "perturbation" here means an edge-operation event (V⁺/V⁻), not reified into physical disturbance or energy. Observation and perturbation are two faces of one act, forming no causal chain.

## 1.3 The double projection of human cognition: universal law and medium constraint (the hard-constraint ground of the whole book)

**Axiom 1.5 (double projection)**: a cognitive system applies projection to $\mathcal{R}$ — **projection cannot be eliminated (one-dimensional temporal order is the lower bound), and the dimension of projection migrates with medium parameters**. The current implementation in carbon-based cognitive systems is a two-stage projection:

$$\mathcal{R} \xrightarrow{\ \pi_1\ } M_3 \xrightarrow{\ \pi_2\ } \Sigma$$

### First projection (perceptual layer: medium topological constraint)

$$\pi_1: \mathcal{R} \longrightarrow M_3 \quad \text{(three-dimensional spatial representation)}$$

Three dimensions are not a cosmic truth but the **Pareto-optimal steady state** under the medium constraint of carbon-based neural systems:

- **the hell of two-dimensional ambiguity**: occlusion and many-to-one mapping collapse — two different relation configurations project onto the same planar representation, and cognition cannot distinguish them;
- **four-dimensional topological overload**: neural wiring explodes and energy consumption breaches physiological limits — the connectivity required to maintain 4D coordinates exceeds the per-frame reconfiguration ceiling of a carbon-based medium (dv/dt ≤ const).

**Proposition 1.6 (three-dimensional Pareto optimality)**: among projection dimensions d ∈ {2, 3, 4}, with "misjudgement rate × wiring cost" as the cost function, three dimensions minimize that cost.

**Proof** (sketch): define ambiguity A(d) = the number of indistinguishable relation-configuration pairs (rising sharply at d=2 because of occlusion), and wiring cost B(d) = the number of edge operations per frame needed to maintain d-dimensional coordinates (exceeding the physiological capacity ceiling at d=4, violating dv/dt ≤ const). The cost function is F(d) = A(d)·B(d). A rises steeply at d=2 and B breaks down at d=4, so F(3) is the unique feasible minimum. ∎

**Position (conditional assertion)**: Proposition 1.6 is a **conditional assertion dependent on medium parameters** — the ceiling on wiring cost B(4) in F(d) is set by the dv/dt ≤ const of a carbon-based medium. Medium enhancements such as brain-computer interfaces or AI direct-reading channels can raise that ceiling, making higher-dimensional projection feasible or preferable. **Three dimensions are not an eternal law but the Pareto optimum under the current medium** (evolvability discussed at the end of §1.3).

**Note**: three dimensions are the **dimension of the projection**, not of the noumenon. Dimension is only coordinate grammar — the noumenon of the universe contains no "container".

### Second projection (thinking layer: logical-temporal constraint)

$$\pi_2: M_3 \longrightarrow \Sigma \quad \text{(one-dimensional temporal symbol chain)}$$


The physical substrate is a **fully parallel coupled field**; logical cognition must **serialize, down-sample, crop temporally and order causally**. Relation events happening in parallel within one frame are forced at the symbol layer into a single chain: before/after, cause/effect, premise/conclusion.

The core iron law:

> **The noumenon is parallel and timeless; cognition is serial and temporal.**

**Proposition 1.7 (the explanatory gap cannot be closed)**: no structure-preserving map h: $\mathcal{R} \to \Sigma$ exists.

**Proof**: $\mathcal{R}$ has no temporal order (no total order), while Σ has one (a serial chain). If a structure-preserving h existed, the relational structure on $\mathcal{R}$ would have to map order-preservingly into the total order of Σ, which requires $\mathcal{R}$ itself to carry a total order — contradicting §1.1's "$\mathcal{R}$ has no temporal order". Hence an **eternally unbridgeable explanatory gap** exists between them. ∎

**Position (universal assertion)**: Proposition 1.7 is an **unconditional logical assertion** — the proof depends only on "the noumenon has no total order" and "cognition must process order-preservingly", independent of medium. Any cognitive agent (carbon-based, silicon-based, BCI-augmented) that processes relational information must serialize parallel relations into a symbol chain with a total order.

### The evolvability of double projection: dimension can be broken through, temporal order cannot be escaped

Technological enhancement (brain-computer interfaces, AI direct-reading channels, cognitive exoskeletons) affects the two projections **asymmetrically**:

| Projection | Argument | Strength | Effect of technological enhancement |
|------|------|------|--------------|
| π₂ one-dimensional temporal order | Proposition 1.7 (no total order vs total order) | **universal law** | **unbreachable** — adding parallel channels only adds trajectories; each remains a frame sequence |
| π₁ three-dimensional space | Proposition 1.6 (Pareto optimality) | **conditional assertion** | **migratable** — raising the dv/dt ceiling makes higher-dimensional projection feasible; an AI direct-reading channel bypasses M₃ and the graph enters directly as symbol encoding (π₁ degenerates) |

**Key corollary: bypassing π₁ does not eliminate projection** — the graph must still be linearized into a symbol chain, and what remains is π₂ carrying the entire projection alone (graph → symbol → graph necessarily loses information: the linguistic imperfection theorem). Hence:

> **Projection cannot be eliminated (π₂ is the lower bound); the dimension of projection can migrate (π₁ is replaceable).**

The real core of the double projection axiom is not "two stages" but "**at least one stage (temporal) + projection necessarily loses information**". Technological enhancement cannot manufacture "projection-free cognition" — a direct-reading channel still reads the graph serially. Axiom 1.5 is therefore neither an "eternal law" (π₁ migrates) nor a "historical description" (π₂ is logically necessary): the dichotomy of two-stage projection is decomposed into a universal assertion (Proposition 1.7) and a conditional assertion (Proposition 1.6), propositions of two different strengths.

## 1.4 Corollaries of Chapter 1

**Corollary 1.8 (the non-identity of knowledge)**: all human knowledge, science, philosophy, medicine, logic and truth are **cropped products after two projections and never equal the noumenon**.

- not equal to the noumenon ≠ useless: projection is the optimal encoding under constraint;
- not equal to the noumenon = no usurpation: any paradigm claiming "my knowledge is the noumenon" commits the **first-projection fallacy** of mistaking the projection for the territory.

## 1.5 The L0.5 projection completeness contract (the necessary condition for an auditable ledger)

> **Source and layer declaration**: this section is the full expansion, in this document, of an **accepted item** of the 2026-11-22 central adjudication. The adjudication states explicitly that projection coverage **does not rise to an axiom** — axioms cannot be empirically falsified (Outline §1.6), whereas coverage is a **property of the observer / projection operator**, not of ⟨P, ε⟩; elevating it would be a layer jump plus the mathematical-judge error. Its formal status is an **empirical audit contract at the L0.5 layer**, complementary in three ways with §1.3 (structural side: projection cannot be eliminated) and §1.2.1 (operational side: projection is perturbation).

**Problem**: the folded ledger can be "all green in the mapping while relations in the world are lost". When homomorphism and boundary fidelity both pass, a real relation dropped during extraction is not exposed by any ledger field — hence **a clean ledger ≠ complete relations**.

**The three criteria of folding** (instance graph I → quotient graph Q, event set F = {V⁺, V⁻, prune}):

| Criterion | Content | Decidable by the ledger? |
|------|------|--------------|
| 1 homomorphism | φ∘F ≈ F_Q∘φ, decided by ledger μ and quotient-graph synchronization | ✅ yes |
| 2 boundary fidelity | `n_deg1_internal` visible at first level, no hidden dangling ends | ✅ yes |
| 3 projection coverage | P: Text → I has a declared domain + recall audit + `unprojected` marking | ❌ **no** — must be supplied by an external empirical contract |

**The γ counter-example (why criterion 3 is necessary)**: the source text has A→B, B→D, D→E, E→A, but C blocks A→B. The first four enter I and the blocking relation is dropped. After adding the chord A→D within the frame: homomorphism ✅ (ledger μ 1→2, quotient graph synchronized), boundary fidelity ✅ (`n_deg1_internal=0`), projection coverage ❌ (the relation `("C","blocks","A->B")` is missing and not marked `unprojected`). Of the three criteria only the third catches this false steady state.

**Contract clauses**:
1. World relations omitted during extraction **must be explicitly marked `unprojected`** — silent omission is more dangerous than a wrong edge, because it produces no error signal;
2. the declaration of the coverage domain (which relation types fall in the projection domain, how recall is audited) is empirical-contract content, **left to central adjudication** for now;
3. **NT-T6**: the projection operator P: Text → I is still undefined (an open item). This contract freezes only the bookkeeping **after** I and does not cover the step of extracting an instance graph from text/phenomena — "the contract is in place" must not be misread as "the projection is defined".

**Notation convention (document level, not noumenal)**: `χ_g = V − E` (1-skeleton, chain-count convention) and `χ_c = V − E + F` (2-complex) are two different conventions, bridged by the identity `χ_c − χ_g = F`; and `μ + χ_g = C`, so `χ_g` is a derived quantity and **must not be stored as an independent field**. The unchanged `χ_c` in Outline §2.3 and `SPUM2610.md` §3.1 holds under the applicable conditions of closed triangulated subgraphs; the two do not conflict.

**Relation to the main epistemological line**: §1.3 proves projection **cannot be eliminated**; this section requires projection **to be auditable** — "cannot be eliminated" does not mean "may stay silent". Corollary 1.8 says knowledge never equals the noumenon; this contract supplies the executable discipline that prevents mistaking a crop for completeness: the `unprojected` marker is the ledger trace of the non-identity of knowledge.

---

# Chapter 2 The cognitive subnetwork: edge-set weights, attractors and the birth of the paradigm

## 2.1 Cognition as the evolution of network weights

**Definition 2.1 (cognitive state space and evolution)**: let the state space of the cognitive subnetwork be the weight-configuration space W = { w: ε_c → ℝ⁺ }, with cognitive evolution a map F: W → W. All basic operations reduce to V⁺/V⁻ edge events:

- **learning** = strengthening and suppressing edge weights (V⁺ accumulation);
- **forgetting** = stripping weak edge sets (V⁻ events);
- **consolidation** = the subnetwork converging to a fixed point (weights no longer change).

Brain, consciousness and theoretical systems are all dynamic relation subnetworks — **one form, different instances**.

## 2.2 Concepts: steady-state attractors of the cognitive network

**Definition 2.2 (concept, two-tier definition)**: so-called "concepts, entities, properties, laws" are **not objective existents but topological basins** B(A) ⊂ W in weight space W, formed by an attractor A and its repeated activation. The definition has two tiers, and the basin must not appear on the right-hand side of its own definition:

1. **attractor (defined first)**: A = ω(w₀) = ⋂_{t≥0} cl{F^s(w₀) : s ≥ t}. On finite W, ω(w₀) is the periodic orbit the trajectory eventually enters (a fixed point being the period-1 special case); cl is closure on a finite set.
2. **basin (defined second)**: B(A) = { w ∈ W : ∀d ∈ D, dist(F^t(w+d), A) → 0 (t→∞) }, where D is a finite perturbation set and dist is an edge-count distance on a finite set, not a reification of probability.

**An input perturbation that does not change the core structure (returns to A within a finite number of frames) marks a stable cognitive unit.** The existence of a concept is defined by the volume of B(A) (the count of reachable weight configurations) — consistent with SPUM's "relation defines existence": a concept of degree 0 does not exist.

> **Adjudication note (COG-G1, 2026-12-03)**: the original form `F^t(w+d)→B` put B on the right-hand side, a circular definition. The derivation adjudication **accepts the two-tier definition**: first define A as the ω-limit set of the trajectory, then define B(A) by "return to A". The original claim (concept = topological basin) is unchanged; only the notational self-reference is dissolved.

**Proposition 2.3 (existence of attractors, weak form)**: for any deterministic evolution F on a finite cognitive subnetwork, every trajectory eventually enters a periodic orbit (a fixed point being the period-1 special case); that periodic orbit is the ω-limit set of the trajectory.

**Proof**: W is finite (weights take finitely-encoded counts) ⟹ the sequence of trajectory states must repeat ⟹ the repeating segment forms a periodic orbit. ∎

**Stability boundary (COG-G2 adjudication, partly accepted)**: the existence of the ω-limit set is **weak attraction** — it guarantees only that the trajectory itself converges to that periodic orbit, not that the orbit attracts a non-trivial perturbation neighbourhood. Under the identity map F = id every point is a fixed point, dist(F^t(1), {0}) = 1 constantly, and the periodic orbit {0} is neutral to {1} with no decay. Hence **strong stability must be judged separately by the D-perturbation return counts of Definition 2.2** and cannot be derived from this proposition. "Periodic orbit = attractor" holds only in the weak sense "attractor = ω-limit set". The existence conclusion of the original proposition is retained and no ontological claim is revoked.

**Significance**: a concept is not an entity that gets "discovered" but a structural fact of weight space — consistent with SPUM's "relation defines existence": a concept's existence is defined by the relations it can sustain in the cognitive network (the basin volume).

## 2.3 The SPUM topological definition of the paradigm (beyond Kuhn)

**Definition 2.4 (paradigm)**: **a paradigm = a complete global projection coordinate system**, formalized as a quintuple:

$$\mathcal{P} = (\, \gamma,\ \Delta,\ \tau,\ Q,\ E_0 \,)$$

| Component | Name | Function |
|------|------|------|
| γ | relation-partition rule | clusters the edge set into the quotient structure of "entities / properties / laws" |
| Δ | dimension-selection rule | decides which dimensions enter the representation and which are cropped |
| τ | temporal-causal mounting rule | decides how before/after and cause/effect are mounted on the serial chain |
| Q | admissible-question rule | decides which questions "may be asked" |
| E₀ | admissible-evidence-encoding rule | decides which inputs may be encoded as "evidence" |

A paradigm is not an opinion, a theory or a school but **the underlying coordinate system that makes all cognition possible**:

- an opinion = a coordinate value inside the system;
- a theory = a high-weight relation cluster inside the system;
- a school = a population of cognitive subnetworks sharing one coordinate system.

Kuhn's "paradigm" is a sociological black box; the paradigm here is an **enumerable quintuple** — every element of Kuhn's phenomenal description (commitment, standards, training) is an emergent manifestation of this quintuple.

## 2.4 The paradigm's self-stabilizing mechanism (topological inertia)

**Proposition 2.5 (paradigm self-stabilization / topological inertia)**: a paradigm P maintains itself through three mechanisms, whose topological cost rises by level:

1. **weak-edge suppression**: incompatible relations with weight w(e) < θ are simply judged noise and stripped from ε_c — zero-cost defence;
2. **local patching**: when an anomaly appears, local edge sets are patched first (adding patch edge p(e)), without disturbing the global partition γ — low-cost defence;
3. **coordinate-system lock-in**: a global rearrangement (replacing γ) requires a super-threshold number of V⁺/V⁻ operations, while per-frame change is bounded by dv/dt ≤ const and cross-frame accumulation is subject to inertial path dependence — high-cost defence, which by default does not happen.

**Corollary 2.6**: the three self-stabilizing mechanisms form a "cost ladder", with the consequence that **an anomaly is always suppressed first rather than faced**. This is precisely the topological mechanism of Kuhn's "accumulation of anomalies during normal science".

---

# Chapter 3 Normal cognition: puzzle-solving dynamics inside a paradigm

## 3.1 The essence of normal cognition

**Proposition 3.1 (normal cognition = assimilation)**: normal cognition is **edge-set assimilation** under a fixed projection coordinate system:

- assimilating edge sets: encoding the new input edge set ε_new into the existing clustering structure of γ;
- filling gaps: adding V⁺ to low-weight holes in ε_c;
- removing local contradictions: making minimal local modifications to contradictory cycles (preferring mechanisms 1 and 2).

Kuhn's "normal science" is only the **human-scientific special case** of this chapter. The theory covers everyday thinking, philosophy, art, medicine, religion and AI reasoning — every cognitive activity conducted inside a fixed coordinate system follows the same puzzle-solving dynamics.

**Invariant of puzzle-solving dynamics**: normal cognition does not change the quintuple γ, Δ, τ, Q, E₀ itself — the coordinate system is unchanged, so all "progress" is coordinate updating inside the system.

## 3.2 The endogenous limits of a paradigm

**Proposition 3.2 (systematic blind-spot theorem)**: every paradigm, in order to be self-consistent, must **actively crop vast numbers of noumenal relations**.

**Proof**: by Q (admissible-question rule) and E₀ (admissible-evidence-encoding rule), a paradigm must give a determinate encoding for every input. If some edge set cannot be encoded in E₀, that input is judged "meaningless" and discarded — that is cropping. The sharper the partition of γ (the finer the clustering), the lower the proportion of encodable edges and the greater the crop. Hence **the price of self-consistency = systematic blind spots**. ∎

**Corollary 3.3 (the doom of crisis)**: every paradigm is born with residuals, omissions and boundary-failure zones.

- residual: the edge sets discarded because they cannot be encoded;
- omission: questions unaskable inside the coordinate system (the structural blind spot of Q);
- boundary-failure zone: the overlapping/ambiguous region at the edges of γ's clustering blocks.

This is the **a priori doom** by which every cognitive system necessarily moves toward crisis — not a defect but the price of a paradigm's existence. Filling one gap necessarily creates more new gaps (the cognitive-layer counterpart of a geometric contradiction).

---

# Chapter 4 Anomaly and crisis: edge-set overflow and encoding collapse

## 4.1 The topological definition of anomaly

**Definition 4.1 (anomaly)**: **an anomaly = a new input relation edge set ε_anom ⊆ ε_new that cannot be encoded by the current coordinate system**:

$$\gamma(\varepsilon_{anom}) \ \text{is undefined, or yields a contradictory cycle}$$

An anomaly is not a factual error but an **insufficiency of coordinate-system capacity**. The same input may be meaningless noise in coordinate system A and core evidence in coordinate system B — the relativity of anomaly follows directly from the relativity of paradigms.

## 4.2 The mechanism by which crisis forms

**Proposition 4.2 (accumulation of patch redundancy)**: each anomaly triggers a local patch p: ε_anom → ε_patch; patch edges take no part in the core clustering structure of γ and are **isolated edges**. If the anomaly input rate λ_a is constant, the number of patches |P_patch(t)| is monotonically non-decreasing in the frame count t.

**Proof**: the patch p(e) only encapsulates the anomaly (converting it from "unencodable" to "archivable exception") and does not remove the input source of anomalies. Hence each new anomaly produces a new patch, while an old patch is removed only when overwritten by a stronger anomaly (a rare event). Therefore the patch count is monotonically non-decreasing. ∎

**Definition 4.3 (carrying threshold)**: the patch carrying threshold of paradigm P is

$$R_{crit} = c \cdot |\varepsilon_c|$$

where c is the paradigm capacity constant (determined by the clustering granularity of γ). When patch redundancy R(t) = |P_patch(t)| exceeds R_crit, the paradigm enters the crisis state.

**Mechanism of crisis formation (complete chain)**:


```
sporadic anomalies → local patch suppression (mechanism 2)
    ↓
accumulating anomalies → patch redundancy rises monotonically (Proposition 4.2)
    ↓
patch redundancy exceeds the carrying threshold R_crit → global coordinate system destabilizes
```

## 4.3 The essence of crisis

**Proposition 4.4 (crisis = the projection rules becoming ambiguous)**: when R(t) > R_crit, the paradigm can no longer stably distinguish what is real, what is error and what is noise.

**Proof**: distinguishing "real / error / noise" depends on the encoding consistency of E₀. Patch edges are exception encodings inconsistent with E₀; once the number of patches exceeds the threshold, the order of magnitude of exceptions approaches that of regular encodings and the boundary between exception and rule disappears — the projection rules become thoroughly ambiguous. The same input can then be given conflicting encodings by E₀ and by the patches, and unresolvable contradictory cycles appear inside the paradigm. ∎

**Empirical correlate of crisis**: SPUM's topological-cognition experiments (N013/N016) observed the "central imperfection" of cognitive systems — the anchors (the gravitational centres of each class) oscillate perpetually and never lock (under a DeepCNN at 97.1% accuracy the anchor-drift rate Δμ bottoms out at 6.16, with 0 of 18 checks passing the 0.01 threshold). The crisis state is the macroscopic manifestation of anchors oscillating out of control and dangling ends (semantically unencodable relations) clustering in semantic space.

---

# Chapter 5 Paradigm transition: cognitive thermodynamics and the principle of least energy (the core chapter)

> **Terminology restated**: "energy" in this chapter always means weighted counting of edge operations at the L0.5 level (number of V⁺ events per frame), auditable and computable, not reified.

## 5.1 A paradigm transition is not a gradual update but a topological mutation

**Lemma 5.1 (no intermediate state)**: a paradigm transition completes within one frame; there is no transitional paradigm and no smooth correction.

**Proof**: the coordinate system is a global object — the quotient-graph structure of the partition rule γ is either A's clustering or B's clustering, and there is no third clustering that is "half A, half B" (an intermediate state would mean the same input is encoded simultaneously by two E₀'s, violating encoding uniqueness). Hence the transition is a **global jump in phase space**, i.e. the noumenal mechanism of the gestalt switch. ∎

## 5.2 The cognitive energy function

**Definition 5.2 (maintenance cost)**: the maintenance cost of paradigm P at frame t is

$$E_{maint}(\mathcal{P}, t) = \sum_{e \in \varepsilon_{patch}(t)} c(e)$$

i.e. the number of patch-edge V⁺ operations invested per frame to suppress anomalies. The accumulated maintenance cost is the frame-by-frame sum.

**Definition 5.3 (reconstruction cost)**: the initial reconstruction cost of candidate paradigm P′ is

$$E_{recon}(\mathcal{P}') = \sum_{e \in \varepsilon_c} \mathbb{1}[\gamma(e) \neq \gamma'(e)] \cdot c_{switch}(e) + C_{build}$$

where the first term is the partition-change cost (the number of operations moving that edge from the old clustering to the new one) and $C_{build}$ is the one-off construction cost of establishing the new coordinate system.

**Axiom 5.4 (principle of the least cognitive-energy path)**: at each frame the cognitive subnetwork selects the current coordinate system along the **least path of relational-capacity redistribution** — an effect equivalent to minimizing frame by frame the accumulated cost

$$C_{tot}(t) = \underbrace{\sum_{s \le t} E_{maint}(\mathcal{P}_{now}, s)}_{\text{maintenance cost already paid}} + \underbrace{E_{recon}(\text{coordinate systems already switched})}_{\text{reconstruction cost already paid}}$$

This is the projection onto the cognitive layer of SPUM frame evolution (local rules per frame, redistribution of relational capacity): **choosing a coordinate system is itself choosing the least path of relational-capacity redistribution**.

**Important clarifications (not a global objective function)**:
- $C_{tot}$ is a **cross-frame bookkeeping quantity** at the cognitive layer (accumulated paid cost), not a **global target the subnetwork converges to**;
- each frame's choice is a **local rule** (along the least path), yet the bookkeeping quantity accumulates across frames — the relationship between the two requires bridging how per-frame local operations produce a cross-frame total comparison;
- this is isomorphic to SPUM physical frame evolution: physical frames are also local rules per frame (edge operations bounded by dv/dt ≤ const) and do not converge to a global energy minimum.

## 5.3 The trigger law of paradigm transition (a thermodynamic iron law)

**Theorem 5.5 (paradigm transition theorem / second law of cognitive thermodynamics, conditions revised)**:

> Necessary condition: the old paradigm's local-patching and ad-hoc-redundancy costs of maintaining its steady state exceed the new paradigm's initial reconstruction cost;
> **Sufficient condition (added in this revision)**: the new paradigm's marginal maintenance cost does not exceed that one-off reconstruction cost.
> When both hold **and** P′ is the candidate with the least accumulated cost at that time, **the paradigm transition occurs topologically necessarily**.

Formally: let the current paradigm be P and a candidate be P′, and write K = E_recon(P′). If a frame t₀ exists such that for all frames t ≥ t₀

$$E_{maint}(\mathcal{P}, t) \;>\; E_{recon}(\mathcal{P}') \;\ge\; E_{maint}(\mathcal{P}', t) \qquad \text{(two conditions)}$$

then P necessarily transitions to P′ within finitely many frames, irreversibly.

**Proof (revised)**: suppose P is still maintained after t₀. By Proposition 4.2, E_maint(P,t) is monotonically non-decreasing, so for any n ≥ 1 the accumulated increment of the maintenance path is Σ_{i=1}^{n} E_maint(P,t₀+i) > n·K. If the switch happens at t₀, the accumulated increment of the switching path is K + Σ_{i=1}^{n−1} E_maint(P′,t₀+i) ≤ K + (n−1)·K = n·K. Subtracting, C_tot(P′,t₀+n) < C_tot(P,t₀+n) holds for all n ≥ 1. By Axiom 5.4 (least accumulated cost each frame), the transition necessarily occurs from frame t₀+1. Irreversibility is guaranteed by Lemma 5.1 (no intermediate state) and Proposition 4.2 (the old paradigm's patches do not vanish with the switch, and switching back still costs an excess). ∎

> **Adjudication note (COG-G5, 2026-12-03, amendment accepted)**: the original proof took `E_maint(P′,t) ≤ E_maint(P,t₀)` directly as a premise, but that inequality is **insufficient** to yield a reversal of accumulated cost. Counter-example (measured counts, K = 10): E_maint(P,t) = 11 > K and E_maint(P′,t) = 100; at n = 20 the old accumulation is 220 and the new is 19010 — switching is worse. The sufficiency of "trigger conditions met implies necessary transition" does not hold. The revision tightens the condition to `E_maint(P′,t) ≤ E_recon(P′) < E_maint(P,t)`, which closes the proof. If the new paradigm's marginal cost is equally out of control, no transition occurs even when the trigger condition holds — consistent with multi-candidate rule ② (pre-attractor weight threshold) and Proposition 7.8 (degenerate transitions possible). This item is a **narrowing of the domain of applicability, not a refutation of the conclusion**.

**Multi-candidate selection rules**: when several candidate paradigms P′₁, P′₂… exist:
- the trigger condition (a **two-condition** test from v4.4 onward) is computed independently for each candidate (as formalized in Theorem 5.5);
- which candidate actually transitions is decided by **two temporal factors**: ① that candidate is the earliest to satisfy both conditions simultaneously (E_recon below the old paradigm's marginal cost, and its own marginal cost ≤ E_recon); ② that candidate has already formed a pre-attractor of sufficient weight in the cognitive subnetwork (otherwise the transition cannot occur even if the conditions hold, because the weight is too low);
- Φ takes no part in triggering — it provides only **ex post structural evaluation** after a transition (Φ(P′) > Φ(P) means the transition went to a better structure; otherwise it is a degenerate transition, explicitly listed in Proposition 7.8). This preserves the independence of Φ and thermodynamics (different criteria, different times of judgement).

**Corollary 5.6 (the outcome of transition)**:

- the old attractor's basin collapses (the old coordinate system's steady-state attractor loses its input maintenance and its weight structure destabilizes);
- the new global projection coordinate system takes over all edge sets (γ′ re-clusters ε_c);
- many of the old paradigm's "truths" become pseudo-problems, pseudo-relations and pseudo-entities outright (their encoding in E₀ is untranslatable under the new coordinate system E₀′).

**Proposition 5.7 (isomorphism with SPUM frame evolution — a claim, ⏸️ pending NT-T6)**: cognitive transition and SPUM physical evolution share one structure — deleting a dangling edge necessarily creates a new dangling edge (imperfection theorem), and patch suppression necessarily produces new patches (Proposition 4.2). **The irremovability of cognitive crisis is the necessary projection onto the cognitive layer of the universe's imperfection theorem.** The cognitive system and the physical system are one ⟨P, ε⟩ network evolving at different layers.

> **Status demotion (COG-G4 adjudication)**: this is a **structural-analogy claim**, not a proven isomorphism — the document gives no bijection or edge-label-preserving map from the cognitive layer to the physical layer, and the NT-T6 projection operator is not yet in place. Hence R ≥ 1 in Proposition 7.5 is no longer derived from this proposition but carried by the L0.5 projection convention of §7.2. The item stays ⏸️: it may not be used as a proof, nor recorded as refuted.

## 5.4 The value of this chapter

It gives a quantitative resolution of the circular argument over "who judges a paradigm better":

- the old solutions: consensus (a social circle) → authority (a power circle) → aesthetics (a subjective circle);
- the solution here: **topological energy replaces human judgement, scientific consensus and subjective taste** — a transition is the minimization computation of the cognitive subnetwork, requiring no external judge and not turning on any judge's will.

---

# Chapter 6 Incommensurability: the topological barrier of relational partitioning (the key parting from Western philosophy of science)

## 6.1 The SPUM topological proof: incommensurability is structurally necessary, not accidental

Kuhn: incommensurability = languages do not connect, beliefs differ.
SPUM: incommensurability = **the ways of clustering relations are entirely different**.

**Definition 6.1 (partition quotient graph)**: the partition rule γ of paradigm P clusters ε_c into a set of supernodes, with inter-block relations as superedges, yielding the **partition quotient graph**:

$$\hat{G}_{\mathcal{P}} = (V_{\gamma}, \hat{\varepsilon}_\gamma)$$

Every "entity / property / law" of a paradigm is a supernode in the quotient graph; a paradigm's "world picture" is the structure of its quotient graph.

## 6.2 The mechanism of topological incommensurability

**Definition 6.2 (commensurability)**: paradigms A and B are commensurable ⟺ an order-preserving bijection h: Ĝ_A → Ĝ_B exists that preserves the whole order of relation inclusion.

**Theorem 6.3 (incommensurability)**: if the partition quotient graphs of paradigms A and B are non-isomorphic (Ĝ_A ≇ Ĝ_B), then A and B are thoroughly incommensurable, **and no third-party neutral coordinate system can translate the two partitions losslessly**.

**Proof**: suppose a neutral coordinate system T translates A and B losslessly. Lossless translation requires T to preserve both A's clustering structure (semantics unchanged after intra-block relations are merged) and B's partition structure (semantics unchanged after inter-block relations are split) — that is, T induces an order-preserving bijection between Ĝ_A and Ĝ_B. But Ĝ_A ≇ Ĝ_B, so no such bijection exists; contradiction. Hence incommensurable. ∎

**The mechanism in three steps**:

1. paradigm A **clusters** a set of scattered relations **into one entity** (the γ_A merge block);
2. paradigm B **splits** the same whole **into several independent relations** (the γ_B split block);
3. no third-party neutral coordinate system can translate the two partitions losslessly (Theorem 6.3).

**Different structure → no mapping → thorough incommensurability.**

**Theorem 6.4 (diversity of partitions)**: over the same relation set ε there exist several mutually non-isomorphic partition quotient graphs.

**Proof**: for the same ε, clustering granularity (number of blocks), intra-block relation density and inter-block connection patterns may all differ, and the quotient graphs are correspondingly non-isomorphic. By the paradigm quintuple, the choice of γ is not uniquely determined by the structure of ε — the same relation set can be partitioned anatomically, functionally or topologically, yielding mutually non-isomorphic quotient graphs. ∎

**Corollary**: the paradigm space is open — new partitions (new paradigms) are logically infinite in number; a new paradigm is not a "better old paradigm" but "another map".

## 6.3 Demonstration: an ontological proof of the mutual exclusion of Chinese and Western medical paradigms

- **Western medicine**: a subnetwork of anatomical entities — the partition rule γ_W clusters by **spatial location and material structure**: molecular edges of the same organ aggregate into one supernode, and the world picture is a "entity–space–hierarchy tree";
- **Chinese medicine**: a subnetwork of five-phase functions — the partition rule γ_T clusters by **dynamic relation and coupling flow**: edges of the same functional chain (five-phase topological phases: water = chain transport, wood = closed-loop skeleton, earth = loose reserve pool, metal = change (structural addition, deletion and reconnection), fire = density-gradient drive) aggregate into one supernode, and the world picture is a "function–coupling–cycle network".

The quotient graphs Ĝ_W and Ĝ_T are non-isomorphic (a tree of entities versus a functional network: one clusters by "what it is", the other by "how it flows"). By Theorem 6.3:

the **edge-set slices they encode are entirely different**, and they can never be unified or reduced to one another.

**Meta-level verdict on the Chinese-versus-Western-medicine dispute:**

> **It is not that one is right and the other wrong; they are two incommensurable projection coordinate systems.**

"the same symptom" is evidence of anatomical abnormality in the Western coordinate and evidence of five-phase imbalance in the Chinese coordinate — the evidence-encoding rules E₀ differ, so the same input yields two incompatible legitimate encodings. This is not a defect of either side but the necessary manifestation of incommensurability.

## 6.4 Weak commensurability: Φ meta-comparison

Incommensurability ≠ no communication at all, ≠ incomparability. **Two kinds of legitimate meta-level operations exist between paradigms**:

1. **local translation**: item-by-item correspondence (symptom → index) can be made in the boundary-failure zone, but the translation loss cannot be eliminated and cannot be globalized (Theorem 6.3 forbids lossless translation);
2. **Φ meta-comparison**: the relational closure degree Φ of Chapter 7 is computable and comparable for any two paradigms at the meta-grammatical layer (the L0.5 graph-theoretic language) — depending on neither side's coordinate system.

**Proposition 6.5 (weak commensurability)**: comparison between paradigms is possible only at the meta level (outside coordinate systems), never inside the coordinate system of one paradigm. This is exactly the position of SPUM's metacognition: **it is not inside any paradigm's coordinate system but compares them from outside all of them**.

## 6.5 The protocol-layer reconciliation mechanism: engineering realization of incommensurability

> **Source**: the full expansion of Outline §6.5 (landed in v5.2). This is not a new theorem but the translation of Theorem 6.3's structural barrier into an executable cross-node discipline.

**Graph-theoretic ground (GT-021 one-sided online property)**: any cognitive node's (carbon-based / LLM / AI) access to the L0 noumenon can take only **one side** of a relation, the other side remaining suspended. Distortion is not a lack of ability but a **structural limitation of the mode of access** — one access, one side; it cannot be eliminated and can only be hedged by multi-node complementarity.

Hence one engineering constraint: **the output of a single cognitive node is necessarily a one-sided projection, inevitably distorted; a cognitive network is not a vision but a requirement.**

**Protocol implementation**: the authoritative snapshot is the protocol snapshot in the source repository (the sole authoritative path after the code layer moved out on 2026-11-22; the old `engine/core/network/protocol/` path is void). Trajectory counts and deduplicated edge counts are read from the snapshot header and **not hard-coded**. Edge structure: `source → target | relation (derives_from / requires / refines / explains) | source trajectory | frame | timestamp | weight | canonical/novel`.

**The three reconciliation principles**:
1. every node's output is `novel` by default; **cross-confirmation by two or more independent trajectories is the threshold for promotion to a candidate schema edge, not a criterion of canonical status**. Reaching the threshold only means the edge may be proposed for registration — it becomes `canonical` only after registration in the authoritative set `network/edges.txt`. The **sole criterion** of `canonical` is presence in that set;
2. the duty of AGT-001 (the review node) is **cross-node factual reconciliation** (paths, identifiers, version numbers, counts) — it does not adjudicate the rightness of theoretical paradigms. This boundary is isomorphic to §6.4's "comparison only at the meta level": the reviewer compares auditable facts rather than acting as an ontological judge for some paradigm;
3. each reconciliation itself produces new edges written back to the snapshot, forming a consensus network accumulated over many frames — reconciliation is not a one-off acceptance but an edge that keeps growing.

**Consistency with the main line of this document**: Theorem 6.3 says no lossless translation exists between two partitions; this section does not try to bypass it — multi-node reconciliation does not merge different paradigms into one graph but makes **multiple one-sided readings of the same relation set** expose each other's crops. The `unprojected` marker of §1.5 is the discipline of omission **within a single node**; the reconciliation here is the discipline of complementarity **across nodes**; together they handle "what was missed" and "only one side was seen", constituting the complete operational face of "projection cannot be eliminated but must be auditable".


---

# Chapter 7 A quantitative criterion of cognitive quality: the relational closure degree Φ (sealing the coherence-theory loophole)

## 7.1 Rejecting the correspondence theory of truth and subjective coherentism

**Proposition 7.1 (statement of position)**: SPUM does not discuss "whether knowledge approaches the noumenal truth" but only **the steady-state quality of a paradigm's structure**.

- **correspondence theory rejected**: correspondence needs the "noumenal truth" as a reference object, but the noumenon is not directly accessible (Corollary 1.8), so the reference object is unavailable;
- **subjective coherentism rejected**: coherentism makes "self-consistency" the sole criterion, yet any locally self-consistent closed narrative (myth, conspiracy theory) is self-consistent — self-consistency has no threshold and must be combined with a criterion of structural quality.

## 7.2 The quantitative formula

### The paradigm closure ratio Φ

$$
\Phi(\mathcal{P}) = \frac{C_{\text{self-consistency}}(\mathcal{P}) \cdot S_{\text{stability}}(\mathcal{P})}{R_{\text{redundancy}}(\mathcal{P})}
$$

**Strict definition of the parameters (graph-theoretic + thermodynamic)**

**Definition 7.2 (self-consistency C)**: the cost of the minimum feedback arc set:

## Observation-fitting discipline for the physics subnetwork (added 2026-12-05 · executable workflow)

> This section is the **working discipline** that lands the observer-perturbation definition of §1.2.1 in the physics subnetwork.
> Central adjudication: every cosmic observation must first be restored as the complete narrative of the interaction between the observing subnetwork and the observed subnetwork; only then is SPUM introduced and fitted against the SPUM inference chain. **A failed fit is a counter-example to SPUM, and it is SPUM that must adjust.** The results endorsed by the mainstream may not be used to negate SPUM's existing node chain directly.

### The three-step method (no step may be skipped)

**Step 1: restore the complete narrative of the observational interaction**

No observational datum is a number handed down directly — it is one perturbation-and-reading process between the observing subnetwork (telescope / detector / analyst) and the observed subnetwork (photon / galaxy / gravitational field). It must be restored in full:

| Observational item | Observing subnetwork R_obs | Observed subnetwork R_target | Perturbation φ_obs | Reading |
|---|---|---|---|---|
| Type Ia supernova redshift | telescope + spectrograph | photon CES (supernova → Earth) | interaction of the photon with the CCD | λ_obs / λ_emit → z |
| Gravitational-lensing deflection | telescope + image-reconstruction algorithm | background-galaxy photon path + foreground κ network | photon path deflected by the κ density gradient | θ → inferred mass distribution |
| Galaxy rotation curve | telescope + radio interferometry | orbital motion of stars/gas in the galaxy | light emitted by stars → propagation → observation | v(r) → inferred M(r) |
| Cosmic web structure | SDSS/LSS survey | large-scale galaxy position distribution | light from each galaxy to the telescope | 3D distribution → topological quantities |

**Key point**: the mainstream paradigm's "standard conclusions" (e.g. the ΛCDM lensing mass, the GR deflection formula) **are also fitting results** — produced from the same observational interaction by that paradigm's inference chain, not objective truth.

**Step 2: run the local interaction code → read the fitted formula out of the run**

**The noumenon of a SPUM argument is code running, not formula derivation** — SPUM has only local interactions and no global assumptions. Therefore:

- **write the local interaction rules first** (each node looks at its neighbours → self-consistency check → V⁺/V⁻) — **no global structure is presupposed; let it emerge**;
- **run many frames of simulation** — observe the emergent behaviour;
- **read a mathematical compressed representation out of the run** — not "write the formula first and check whether the simulation matches" but "run the simulation first and see what mathematical relation it produces".

| Observational item | Local interaction rule | Simulation run | Mathematical compression read out | Difference from the mainstream |
|---|---|---|---|---|
| Redshift | photon CES appends a σ record at each hop | photon crosses N hops of the κ network | z = ΣΔσ_i / σ_emit | not 1+z = a₀/a |
| Lensing deflection | photon takes the path of least resistance in κ density | photon path deflected by the κ gradient | θ = 2×∫(∇ΔN) ds / c² | not 4GM/(c²b) |
| Rotation curve | visible matter + κ halo jointly supply the ΔN gradient | orbital motion of galactic stars | v(r) = √(G_eff M(r)/r) | not visible matter alone, nor CDM alone |

**Core discipline**: a formula is a compressed representation of a run result, not the starting point of an argument. Positional correction to the "F=GMm/r² derivation" in `physics/`: it is not "SPUM derived Newton's law mathematically" but "SPUM's local-interaction simulation produced Newtonian gravitational behaviour, compressed mathematically into this formula".

**Step 3: fit verdict → internal adjustment of SPUM**

| Residual situation | Verdict | Action |
|---|---|---|
| residual within statistical error | ✅ fit successful | no adjustment needed |
| residual systematically too large | ❌ fit failed → internal counter-example to SPUM | adjust SPUM: wrong inference chain? wrong parameters? wrong restoration of the observational interaction? → refit after correction |
| residual too large in some subregion (e.g. galactic outskirts) | ⚠️ local fit failure | check the assumed ΔN source in that region (κ halo? closure residue?) |

### Absolutely forbidden

| Forbidden | Why |
|---|---|
| accepting a mainstream conclusion first (e.g. "lensing = dark matter") and then pulling SPUM in that direction | skips Steps 1–2 and treats someone else's fit as a given |
| saying "data X supports ΛCDM and refutes SPUM" | data X is only the result of an observational interaction — whichever paradigm restores that interaction better is better |
| letting a mainstream conclusion set SPUM's "direction of correction" | the mainstream conclusion is itself another paradigm's fit, not objective truth |
| using "the mainstream has refuted it" as a reason to change a SPUM sentence | only a completed Steps 1–3 fit licenses a change; changing before that violates the methodology |

### The floor of zero-parameter derivation (what no observation can kill)

Only two places: **the face-partition derivation Σ(6−deg)=12** (a pure Euler identity) and **the imperfection theorem** (a zero-parameter topological forcing). Physical laws cannot overturn mathematical and topological forcings. All other statements at the observable level may be adjusted in the course of fitting.

---

$$C_{\text{self-consistency}} = 1 - \frac{|\text{MFAS}(\varepsilon_c)|}{|\varepsilon_c|}$$

where MFAS is the minimum feedback arc set (deleting these edges makes all contradictory cycles disappear) and |MFAS| is the lowest deletion cost for contradictory cycles. **Domain |ε_c| ≥ 1; range C ∈ [0, 1]**; C = 1 ⟺ MFAS = ∅ (no contradictory cycle); **C = 0 ⟺ MFAS = ε_c** (every edge must be deleted to remove the cycles, as in a pure self-loop set).

> **Adjudication note (COG-G3, 2026-12-03)**: the original range (0,1] is wrong — C = 0 is reachable when MFAS = |ε_c| (single-node self-loop: |ε| = 1, MFAS = 1, by direct counting). Changed to [0,1] with the domain added. C = 0 does not make Φ divide by zero: Φ's denominator is R, so C = 0 gives Φ = 0, meaning a wholly inconsistent paradigm scores zero; "the imperfection theorem forbids R = 0" is a separate, independent constraint and must not be conflated with it.

**Definition 7.3 (stability S)**: the attractor basin volume — the deterministic-return count ratio over a finite perturbation set D:

$$S_{\text{stability}} = \frac{1}{|D|}\sum_{d \in D} \mathbb{1}[\text{perturbation } d \text{ returns deterministically to the original attractor within finitely many frames}]$$

S ∈ (0, 1]; S = 1 ⟺ every perturbation is absorbed (maximal disturbance rejection). "Probability" here is a count ratio over a finite sample, not a reification of probability.

> **Implementation note (F.4, an honest demotion)**: the current `OpenSPUM` implementation takes S as the **static-graph proxy** `S = 1 − |cyclic_edges|/|ε_c|`, a proxy for Definition 7.3's dynamical semantics rather than the return count itself. Under the proxy **S ≤ C always holds** (MFAS ⊆ cyclic edge set ⟹ |MFAS| ≤ |cyclic_edges|), so the numerator of Φ = (C·S)/R **counts the same cyclic-structure signal twice** — an information redundancy that weakens the claim of "three independent parameters" under this convention; and `S=1` for an acyclic graph is only the trivial value "no cycle to break", not the dynamical sense "every perturbation is absorbed". Real dynamical return F: W→W remains a roadmap item. **Whenever Φ values from this document are cited, the convention must be stated**: Definition 7.3 is the target semantics, the F.4 proxy is the currently computable implementation.

**Definition 7.4 (redundancy R)**: the number of ad-hoc isolated edges:

$$R_{\text{redundancy}} = |P_{patch}| = \text{number of patch, epicycle and exception-hypothesis edges}$$

**Proposition 7.5 (Φ is well defined, with an L0.5 premise)**: under the **L0.5 projection convention** — the ε_c covered by a cognitive paradigm P inherits the parent's finite, χ = 2, hole-free triangulation constraint (given by Definition 2.4's "the global coordinate system covers ε_c", not by an arbitrary cropped subgraph) — the imperfection theorem entails that dangling ends / patch edges must remain every frame, hence R ≥ 1 and Φ's denominator is non-zero.

> **Adjudication note (COG-G4, 2026-12-03, partly accepted)**: the original derivation hung R ≥ 1 directly on Proposition 5.7 ("cognitive transition is isomorphic to physical evolution"); the isomorphism is a **claim** rather than a proof, and a cross-layer inference lacks a bridge. The revision replaces the bridge with the explicit L0.5 projection convention (the cognitive subnetwork inherits the parent's graph-theoretic constraints on projection) and no longer derives it from Proposition 5.7; Proposition 5.7 is correspondingly demoted to a structural-analogy claim (⏸️ pending NT-T6). Outside that convention (cropped subgraphs with R = 0 allowed), Φ is undefined (division by zero) and must be explicitly marked "not applicable", never assigned ∞. A perfect system that is "wholly self-consistent with no exceptions" does not exist under that convention.

## 7.3 A four-tier rating of systems

**Corollary 7.6 (four tiers)**: from the behaviour of Φ's three parameters, cognitive systems fall into four tiers:

| Tier | Name | Features | Φ behaviour |
|------|------|------|--------|
| 1 | open prototype | low C, low S, very high R | Φ → 0 |
| 2 | semi-closed narrative | locally consistent, many global contradictory cycles, low S, high R | low Φ |
| 3 | quasi-consistent theory | high C, moderate S, moderate R | moderately high Φ |
| 4 | mature system | **high C, high S, low R** | **Φ extremum maximized** |

Under the L0.5 projection convention of §7.2, a mature system's R is not 0 but the **smallest positive value** (the imperfection theorem forbids R = 0) — a mature system is not "exception-free" but "minimal in exception cost". Outside that convention R = 0 is reachable, in which case Φ is undefined (division by zero) and takes no part in the rating.

## 7.4 The sole criterion of paradigm competition

**Theorem 7.7 (legitimacy of Φ comparison / no-arbiter theorem)**: for any two paradigms A and B, Φ(A) and Φ(B) can be computed and compared from structural quantities at the meta-grammatical layer (the L0.5 graph-theoretic language), without any external judge, authority, consensus or taste.

**Proof**: Φ's three parameters (MFAS size, return-count ratio, patch-edge count) are all auditable graph-theoretic quantities on ε_c, and their computation does not depend on the coordinate system of A or B (it passes through neither γ_A nor γ_B encoding). Hence Φ is a **coordinate-system-independent pure structural ordinal**. ∎

**Proposition 7.8 (Φ and the transition theorem are complementary)**:

- Φ decides **which is better** (structural criterion): Φ(P′) > Φ(P) ⟹ P′ has higher structural quality;
- the thermodynamic theorem decides **when to switch** (dynamical criterion, two conditions from v4.4): E_maint(P,t) > E_recon(P′) ≥ E_maint(P′,t) ⟹ the transition occurs;
- the two are independent: structurally better but the two conditions unsatisfied ⟹ no switch (the old paradigm lingers — the historical norm); two conditions satisfied but structurally not better ⟹ a degenerate transition (possible, because Φ is orthogonal to the dynamical criterion; if the new paradigm's marginal cost is equally out of control, the two conditions do not hold and no transition occurs at all).

**The sole criterion of paradigm competition**:

> **Whichever has the higher Φ is the better cognitive system.**
> No authority, no bias, no limitation of era, no subjective taste. Purely structural, purely topological, purely quantitative.

## 7.5 A demonstration of Φ computation: three real knowledge systems

> **Method declaration**: the complete edge set of a real knowledge system cannot be exhaustively enumerated, so this demonstration uses the **representative edge-set snapshot** method — extracting from each system's core concept map the core relation subgraph described in authoritative reviews (concept nodes + relation edges) and computing the three parameters on it. All numbers are **illustrative estimates**; the aim is to show Φ's method of computation and its discriminating power, not to report empirical measurements. A real computation needs the complete edge set and an MFAS approximation algorithm, and all conclusions defer to measurement (see the non-closure declaration in F.5). The selection standard for "representative" is given in the bootstrap scheme of §7.5.1.

### 7.5.1 Bootstrap selection of the representative edge set (removing the external judge)

Manual selection of a representative edge set introduces an **external judge**: who decides what is "representative"? The bootstrap scheme internalizes the judge into the Φ criterion itself:

$$\varepsilon^* = \underset{\varepsilon \subseteq S}{\arg\max}\ \Phi(\varepsilon) \quad \text{s.t.} \quad \varepsilon \text{ covers a connected skeleton of } V_c$$

where S is the full set of candidate relation edges of the system and V_c the list of core concepts. Properties:

- **a fixed point rather than a circular argument**: Φ is an ordinal (a comparison criterion) and does not depend on a particular ε — "using Φ to select ε" is not circular, just as BIC is used for model selection with the criterion independent of the objects selected; on a finite candidate set the argmax necessarily has a solution (compactness);
- **degeneration guard**: the covering constraint (every concept of degree ≥ 2, echoing the minimum-degree axiom) prevents degeneration into a minimal edge set that is "hollowly self-consistent" (empty set / single cycle → C=1, S=1 but no representational power);
- **the external judge retreats rather than disappearing**: from per-edge human adjudication to criterion-internal bootstrap, the residual external input is the enumeration of V_c and S (the concept list is itself a cognitive projection and cannot be eliminated, but the granularity of adjudication retreats from "per edge" to "the list"); V_c additions and deletions can be rechecked by recomputation (F.5);
- **consistent with the imperfection theorem**: ε\* still contains contradictory cycles and patches (C < 1, R ≥ 1) — the bootstrap yields no perfect representative set, only the optimal representative set within the current candidate domain;
- **reproducible**: a change in S gives a deterministically reproducible ε\* (finite enumeration + MFAS approximation, see the F.4 computation pipeline).

The bootstrap turns "representativeness" from a human claim into a computable fixed point of Φ.

> **Implementation status**: the bootstrap has landed as executable code `bootstrap_selection` in the **independent repository** `OpenSPUM/core/src/spum_graph/closure.py` (the code layer moved out on 2026-11-22; the source repository `spum-core` contains no `src/` or `tests/`, and the old path `src/spum_graph/closure.py` is dangling) — an exhaustive mode (exact benchmark on small candidate sets) and a greedy + local-search mode (starting from a set-cover skeleton); when the covering constraint is unreachable it returns the best-effort set and honestly reports the missing nodes (a soft constraint, consistent with the imperfection theorem); tests in `OpenSPUM/tests/test_cog.py::TestBootstrapSelection` (exhaustive = greedy optimum, covering constraint, missing-node report, Φ always positive, determinism).

### Demonstration 1: Ptolemaic geocentrism vs Copernican heliocentrism (late scholastic vs early form)

| Parameter | Ptolemaic system | Copernican system (early) |
|------|-----------|-------------------|
| core edge set \|ε_c\| | 40 (planetary orbits, epicycle–deferent mechanism, uniform-circular-motion postulate) | 35 (heliocentric structure, ordering of planetary orbits, residual epicycles) |
| MFAS size | 6 (contradictory cycles from epicyclic superposition on Mars/Mercury retrograde) | 3 (local contradictory cycles introduced by residual epicycles) |
| C_self-consistency | 1 − 6/40 = 0.850 | 1 − 3/35 ≈ 0.914 |
| S_stability | 0.6 (return ratio under retrograde-observation perturbation, qualitative estimate) | 0.5 (early data fits unstable) |
| R_redundancy | 12 (epicycles, eccentric epicycles, equant points and other ad hoc devices) | 4 (the few epicycles retained) |


| **Φ** | 0.850 × 0.6 / 12 ≈ **0.0425** | 0.914 × 0.5 / 4 ≈ **0.114** |

**Note on discriminating power**: early Copernican predictions were not more accurate than Ptolemy's (this is the historical record), yet its Φ is higher — the advantage lies in **structure** (higher C, lower R), not in data fitting. The Φ criterion supplies the dimension Kuhn's narrative lacks: a revolution is not "more accurate" but "fewer patches, fewer contradictions, more stable".

### Demonstration 2: Newtonian mechanics vs general relativity (late-19th-century form vs post-1916 form)

| Parameter | Newtonian system (late 19th c.) | General relativity (post-1916) |
|------|---------------------|---------------------|
| core edge set \|ε_c\| | 50 (three laws, inverse square, planetary perturbation computation) | 55 (field equations, geodesics, the three classical tests) |
| MFAS size | 1 (the "precession = sum of known perturbations" loop needs correction) | 1 (unsettled items such as the cosmological constant) |
| C_self-consistency | 1 − 1/50 = 0.980 | 1 − 1/55 ≈ 0.982 |
| S_stability | 0.9 | 0.95 |
| R_redundancy | 3 (the Vulcan hypothesis and its orbit, added perturbation terms — none observationally confirmed) | 1 (minimal patch) |
| **Φ** | 0.980 × 0.9 / 3 ≈ **0.294** | 0.982 × 0.95 / 1 ≈ **0.933** |

**Transition consistency**: Mercury's perihelion precession is a standard anomaly (Definition 4.1); Le Verrier's Vulcan hypothesis is a standard local patch (§2.4 mechanism 2), and its observational failure pushes patch redundancy past the threshold — the maintenance cost (the V⁺ count of continued patching) exceeds relativity's reconstruction cost, while relativity's own marginal maintenance cost is below that reconstruction cost (R=1, Φ=0.933 in the table above), so the **two conditions** of Theorem 5.5 hold. This transition is an instance of the theorem, not an exception.

### Demonstration 3: classical humoral theory vs modern pathogenic microbiology

| Parameter | Galenic humoral theory (late) | Modern pathogenesis |
|------|------------------|-----------|
| core edge set \|ε_c\| | 30 (four humours, temperaments, diagnostic chain) | 60 (core pathogen–host–transmission relations) |
| MFAS size | 4 (contradictory causal cycles of humour imbalance) | 2 (a few residual disputed cycles) |
| C_self-consistency | 1 − 4/30 ≈ 0.867 | 1 − 2/60 ≈ 0.967 |
| S_stability | 0.4 | 0.9 |
| R_redundancy | 8 (added ad hoc devices such as "black-bile mutation") | 2 |
| **Φ** | 0.867 × 0.4 / 8 ≈ **0.0433** | 0.967 × 0.9 / 2 ≈ **0.435** |

**Note on tier separation**: low-Φ systems (humoral theory 0.04, Ptolemy 0.04) and high-Φ systems (relativity 0.93, pathogenesis 0.44) differ by two orders of magnitude — Φ is not a vague "score" but a structural quantity that separates real systems.

## 7.6 The genealogy of Φ among existing tools

| Tool | Field | Relation to Φ |
|------|------|-------------|
| Thagard's ECHO (1992) | explanatory coherence networks | C_self-consistency is the graph-theoretic sharpening of its "consistency" (MFAS cost); Φ adds the R redundancy dimension |
| AGM belief revision (1985) | logic of belief change | the patching mechanism is the topological implementation of the "revision" operation; R_crit answers AGM's unasked "when does revision fail" |
| Bayesian epistemology | probabilistic degrees of belief | complementary within a coordinate system; transition (replacement of the coordinate system) exceeds the Bayesian expressive range |
| structural realism (ESR/OSR) | scientific realism | same ontological direction (primacy of structure); Φ adds the comparative criterion OSR lacks |

---

# Chapter 8 Metacognitive bootstrap: SPUM's self-consistent solution (sealing the self-reference paradox)

## 8.1 The greatest philosophical trap

**Proposition 8.1 (the self-reference trap)**: if SPUM is a paradigm coordinate system, then "all cognition is projection" applies self-referentially to SPUM itself:

- SPUM is a projection ⟹ SPUM is relative, without authority, dissolvable;
- SPUM is not a projection ⟹ "all" is false, and the system collapses.

A dilemma. This is the doom of every "all X" proposition — unless the proposition does not fall within its own scope.

## 8.2 SPUM's self-consistent solution (meta-grammatical bootstrap)

**Proposition 8.2 (the meta-grammatical solution)**:

> **SPUM offers no new paradigm, only "the universal transformation grammar of all paradigms".**

- the form of SPUM's propositions is $\forall \mathcal{P}: \mathcal{P}$ is a projection — the quantified objects are **paradigms** (first-order objects), while SPUM itself is **second-order meta-grammar** and does not fall within the scope of P;
- SPUM outputs no γ, Δ, τ, Q, E₀ (it partitions no relations), only transformation rules: P → Φ(P) (computation), P → Ĝ_P (quotient-graph extraction), P₁ → P₂ (coordinate-system mapping grammar).

**Analogies**:

- Euclidean and non-Euclidean geometry are concrete geometric paradigms;
- "rules of geometric transformation" are **meta-grammar**, belonging to no geometry.

SPUM's position: **the projection of projections, the meta-structure of paradigms, the grammar of cognition**.

It competes with no truth; it **supplies a testable grammar for comparing truths** — namely the computability conditions of Φ and the sufficient conditions of transition dynamics (both revisable working definitions, open to meta-level self-scrutiny and lower-level testing, see F.5).

**Proposition 8.3 (bootstrap consistency)**: SPUM's meta-grammatical propositions (the definition of Φ, the incommensurability theorem, the transition theorem) need no projection coordinate system to encode them — they are the transformation rules themselves, and the truth of a rule is decided at the level of the rule set, not inside a coordinate system. Hence SPUM generates no self-referential truth conflict.

**Isomorphic to the Gödel projection**: SPUM's self-reference loop is projection-isomorphic to Gödel's incompleteness theorem (an internal note in the source repository): a closed self-referential structure cannot fully dissolve its own constraints by internal rules. SPUM's solution exploits exactly this — it closes inside no coordinate system but stands between coordinate systems (the L0.5 graph-theoretic layer, "the smallest operable unit of cognition").

## 8.3 The freedom of metacognition

**Corollary 8.4 (meta-freedom)**: the grammatical rules of switching between paradigm coordinate systems belong to the meta level, so whoever masters that grammar can switch freely among all paradigms:

- ordinary people are held hostage by the three-dimensional projection, by logical temporal order, by a paradigm's coordinate system;
- SPUM metacognition sees all projection rules and **can switch freely among all paradigms, imprisoned by no framework**.

Meta-freedom is not "abandoning all frameworks" (impossible — cognition necessarily has a coordinate system) but "being able to choose a coordinate system explicitly" — from passive imprisonment to active choice.

## 8.4 The closing propositions of the book

> **The world has no truth, only topological projection.**
> **Systems have no right or wrong, only higher or lower closure.**
> **Cognition has no endpoint, only the meta-freedom of continually unbinding coordinate systems.**

---

# Final chapter: summary of the SPUM meta-framework (the outline of the whole book)

## F.1 The complete three-tier architecture

With this, SPUM completes a three-tier architecture:

1. **ontology**: relation defines existence, the discrete-unified substrate, the anti-continuum universe (⟨P, ε⟩, frames, V⁺/V⁻, the topological constant 12);
2. **epistemology**: double projection, paradigm topology, quantified incommensurability, cognitive thermodynamics (this document);
3. **meta-epistemology**: bootstrap self-consistency, the ability to judge every system (Φ + meta-grammar).

SPUM is no longer a physical hypothesis, no longer a philosophical opinion, and not a "testable" framework disguised as empirical science. **SPUM is an applied meta-grammar prior to experience**: it stipulates the grammar of paradigm comparison as logic stipulates the grammar of inference; its legitimacy is judged by applied output, and its lower-level propositions remain non-closed and revisable.

- **internal consistency at the meta level**: whether the definition of Φ, the transition theorem and the incommensurability theorem are self-consistent inside the ⟨P, ε⟩ axiom system, and whether they produce computable structural comparisons, is itself open to scrutiny and revision;
- **lower-level applied output**: SPUM's cognitive characterization (dangling ends persist, anchors drift, transition conditions) and physical characterization (space flow driven by net annihilation; the reading ∇ΔN ∝ m/r², with ΔN = ∫σ dr the accumulated hop count, listed alongside frame evolution) supply a unified analytical language, whose value is shown by application demonstrations in controlled settings (structural facts such as the dangling-end gradient norm of 2.5× and the DeepCNN anchor drift of 6.16) — a demonstration of what the language can say, not a falsification test of whether the framework is true;
- **prior rather than dogmatic**: any act of judging paradigms, explaining cognition and knowledge, or handling two incommensurable systems needs a coordinate-system mapping and comparison grammar — SPUM offers such a **revisable candidate**, not the proclamation of a "unique formal premise".

## F.2 The unified list

The SPUM meta-framework provides one unified grammar (not unified conclusions — incommensurable systems remain incommensurable, only comparable by one grammar):

- modern physics and Eastern philosophy (different-layer projections of one ⟨P, ε⟩);
- Western anatomical medicine and the Chinese five-phase model (the coexistence of two incommensurable coordinate systems, not their merger);
- revolutions in the history of science and everyday thinking errors (one transition dynamics at different scales);
- the nature of human and AI cognition (medium instantiations of one weight-evolution dynamics);
- observer and observed (a perturbation–reading relation inside one network, not the dichotomy of an external bench and an object, §1.2.1 COG-008);
- single node and multiple nodes (multiple one-sided readings of one relation set in complementarity, GT-021 one-sided online property + protocol-layer reconciliation, §6.5; not the merger of incommensurable paradigms into one graph);
- yang part and yin part (the reachable / unconfirmed bipartition of one V⁺ event, the A2 coverage-domain corollary, §1.1; not two elements);
- logical linearity and the parallel noumenon of the universe (the necessary product of the second projection).

## F.3 The boundary with empirical science: applied output rather than falsification

The meta-grammatical layer offers no assertion inside a coordinate system and accepts no empirical falsification — a categorical property rather than a defect: logic accepts no falsification simply because it is not the type of proposition that empirical statements are. SPUM's empirical interface exists in the form of **applied output** (consistent with the experimental validation of `SPUM_System_Outline.md` §8):

- **applied demonstration (cognitive layer)**: in the representation space of any artificial cognitive system (neural network), dangling ends (insufficiently encoded relations) persist and anchors keep drifting — the P0/P2/N015/N016 experiments show that this language yields discriminating structural facts (dangling-end gradient norm 2.5× that of non-dangling ends; DeepCNN anchor drift bottoming out at 6.16, with 0 of 18 checks passing the closure threshold). These are applications of the language, not falsification tests of the framework — they do not decide whether the framework is true, only show what it can say;
- **applied demonstration (Φ layer)**: Φ's three parameters are computable on real knowledge systems (§7.5 gives three demonstrations), and its structural resolution (low-Φ systems around 0.04 versus high-Φ systems around 0.93, two orders of magnitude apart) shows the discriminating power of the comparison grammar; the monotone rise of patch redundancy R(t) is measurable and the transition point predictable from R(t) > R_crit — operable corollaries of the same grammar;
- **open boundary**: if these structural facts did not hold in real systems (e.g. dangling ends could be entirely eliminated, or Φ could not distinguish known high- and low-quality systems), the corresponding internal propositions would be revised or discarded — this is the framework's **non-closure**: it reflects the applicability boundary of the grammar itself, not "the framework empirically refuted".

Note the distinction: empirical science **is judged by** evidence; meta-grammar **is evaluated by** applied output. SPUM belongs to the latter.

## F.4 Outlook

- **the Φ computation pipeline (implemented, independent repository `OpenSPUM/core/src/spum_graph/closure.py`)**: all three parameters land as executable graph-theoretic computations —
  - **C_self-consistency** = 1 − |MFAS|/|ε_c|: MFAS approximated by deterministic greedy cycle decomposition (NP-hard → an effective feedback arc set that leaves no contradictory cycle, promising no global optimum but reproducible and auditable);
  - **S_stability** = the proportion of non-contradictory cyclic edges: a single-edge perturbation return count (the proportion for which deleting any one core edge does not break the contradictory-cycle structure), a deterministic count with no reification of probability. **Proxy declaration**: this implementation is a static-graph proxy for the dynamical semantics of Definition 7.3 (the return count of weight evolution F: W→W); under the proxy **S ≤ C always holds** (MFAS ⊆ cyclic edge set ⟹ |MFAS| ≤ |cyclic_edges|), the numerator of Φ = (C·S)/R counts the same cyclic-structure signal twice, and the claim of "three independent parameters" is weakened under this convention — real dynamical return remains a roadmap item (see "remaining extensions");
  - **R_redundancy** = patch-edge count: under the L0.5 projection convention of §7.2 the imperfection theorem (N013) forces R ≥ 1, and R = 0 is explicitly rejected (after the COG-G4 adjudication this premise must be stated explicitly and may not be derived across layers from Proposition 5.7);
  - **Φ aggregation and the §7.3 four-tier rating**: open prototype / semi-closed narrative / quasi-consistent theory / mature system, in a report format compatible with the spum-review scoring mechanism; the six systems in the three pairs of §7.5 have reproduced their values (mode B, manual estimate snapshots) and pass 93 pytest items (`OpenSPUM/tests/test_closure.py` 68 + `OpenSPUM/tests/test_cog.py` 25, the latter covering COG registration completeness, COG-005 Φ integration and proxy properties, and COG-006 bootstrap fixed-point/determinism/boundary/self-loop integration). **End to end it is connected**: `run_demo(edges_path)` — given an **explicit** `edges_path` — automatically extracts the arc set from that file and computes the three parameters for the whole graph and for module subgraphs (COG/N) (mode A); a cross-repository call must pass the parent's absolute path `network/edges.txt` (source repository) (no default path; without it only mode B, the manual snapshot, runs), upgrading the demonstration from a "formula reproducer" to an "independent validator";
  - **remaining extensions**: (i) batch computation of Φ rankings (traversing all module subgraphs) remains to be wired in; MFAS error self-check is implemented (`estimate_mfas` reports best/mean/worst/standard deviation over random-restart sampling, seed fixed and reproducible); representative edge-set bootstrap is implemented (`bootstrap_selection`, see §7.5.1); (ii) time-series sampling of patch redundancy R(t) — an interface placeholder is provided (`forecast_transition(patch_history, r_crit)`, currently a linear extrapolation; real dynamical sampling F: W→W and the R_crit criterion remain to be implemented); (iii) computing the three parameters in the representation space of a neural network under training (coupled with the Φ computability prediction of F.3);
- **paradigm phase diagram**: plotting the phase space of paradigm competition with (E_maint, E_recon) as coordinates to locate the transition critical line;
- **AI cognitive engineering**: applying the double projection axiom to large-model architecture — the projection constraints of serial temporal cropping and three-dimensional spatial representation — to supply a topological framework for explaining and correcting AI hallucination.

## F.5 Non-closure declaration

That the meta-grammar accepts no empirical falsification does not mean it is self-enclosed. SPUM's openness shows at three levels:

- **internal propositions are revisable**: the double projection axiom, the paradigm quintuple, the transition theorem, the Φ criterion — if systematic failure appears in application (e.g. Φ cannot distinguish known high- and low-quality systems, or a decidable counter-example to double projection exists), the corresponding proposition is revised or discarded. This is the grammar's capacity for self-correction, not an empirical verdict;
- **applied numbers are recheckable**: the Φ numbers of §7.5 are illustrative estimates from representative edge-set snapshots, not empirical measurements; a real computation needs the complete edge set and an MFAS approximation algorithm, and every number can be rechecked, replaced or overturned;
- **the grammar itself is dispensable**: the only reason for a meta-grammar to exist is its applied output — if it no longer supplies a unified analytical language or discriminating structural comparisons, it no longer deserves to serve as the grammar of paradigm comparison and can be replaced by a better grammar.

Non-closure is not a weakness of the framework but its qualification as a "prior grammatical space": **a grammar that cannot be wrong and cannot be changed cannot supply a grammar for any knowledge system that can be wrong.** Conversely, revisable does not mean falsifiable — revision happens inside the grammar, judgement happens on applied output, and the two belong to different logical levels.


**A bootstrap-closed, quantifiable, evolvable, non-closed applied meta-grammar is hereby proposed — not a finished product but an open working starting point.**

## F.6 Gap adjudication ledger (v4.4: five items adjudicated)

> **Discipline**: the five ⏸️ items registered in v4.3 were each independently derived and adjudicated on 2026-12-03, with the conclusions written back to their places in the text. Three verdicts: accepted / partly accepted / rejected. Zero new ontological claims — all five were notational self-reference or an unclosed derivation chain, not counter-examples and not refutations.

| ID | Location | Verdict | Basis of derivation | Written back to | Residue |
|------|------|------|----------|----------|------|
| COG-G1 | Definition 2.2 | ✅ accepted | `B` on the right-hand side makes the definition circular; define the ω-limit set A first, then the return basin B(A), dissolving the self-reference | §2.2, the two tiers of Definition 2.2 | none |
| COG-G2 | Proposition 2.3 | ✅ partly accepted | under the identity map F = id, dist(F^t(1),{0}) is constantly 1 — the periodic orbit is neutral, with no decaying attraction; existence holds but strong stability cannot be derived | §2.2 stability boundary | none (the original existence conclusion retained) |
| COG-G3 | Definition 7.2 | ✅ accepted | single-node self-loop \|ε\|=1, MFAS=1 ⟹ C=0 reachable; (0,1] changed to [0,1], with \|ε_c\| ≥ 1 added | §7.2, Definition 7.2 | none |
| COG-G4 | Proposition 7.5 / 5.7 | ✅ partly accepted | isomorphism is a claim, not a proof — no bijection or edge-label-preserving map; R ≥ 1 is carried by the explicit L0.5 projection convention instead | §5.3 the demotion note on Proposition 5.7, §7.2 Proposition 7.5 | NT-T6 still ⏸️ (a pre-existing open item, outside this adjudication) |
| COG-G5 | Theorem 5.5 | ✅ amendment accepted (the original single-condition sufficiency rejected) | K=10 counter-example: old accumulation 220, new 19010 — switching is worse; with the second premise added the Σ comparison closes | §5.3 the two conditions of Theorem 5.5 and the revised proof | none (domain narrowed) |

**Boundary declaration**: the "partly accepted" of COG-G2 / G5 is a **narrowing of the domain of applicability**, not a refutation; in COG-G4, Proposition 5.7 stays ⏸️ and is bound to NT-T6. Three originally open items (NT-T6 / the three great contradictions / A4-③ density envelope) were not closed by this adjudication — under the 2026-11-30 convention they count as missing rather than contradictory and may not be recorded as refuted. Only when an item is proved **completely unreachable** under noumenal operations (violating the five-step frame rules or edge conservation) does it escalate to ❌.

**Related gaps handled in this version**: NT-T6 (still open but now explicitly registered, §1.5); dangling implementation paths (closed, §7.5.1 / F.4); the S-proxy convention (explicitly demoted, §7.2 / F.4); the unexpanded Outline §6.5 (closed, §6.5); the five F.6 items (closed item by item in this version).

---

# Appendix A: symbol table

| Symbol | Meaning | First appearance |
|------|------|----------|
| $\mathcal{R} = \langle P, \varepsilon \rangle$ | the all-domain relational noumenon (node set P, edge set ε) | §1.1 |
| $\mathcal{R}_{cog}$ | cognitive subnetwork (self-referentially closed subset) | Definition 1.2 |
| w(e) | edge weight (activation strength) | Definition 1.2 |
| π₁ | perceptual projection: ℛ → M₃ | Axiom 1.5 |
| π₂ | thinking projection: M₃ → Σ | Axiom 1.5 |
| W | cognitive weight-configuration space | Definition 2.1 |
| B | attractor basin (concept) | Definition 2.2 |
| $\mathcal{P} = (γ, Δ, τ, Q, E₀)$ | paradigm (the quintuple of a projection coordinate system) | Definition 2.4 |
| R_crit | patch carrying threshold | Definition 4.3 |
| R(t) = \|P_patch(t)\| | patch redundancy | Definition 4.3 |
| E_maint(P, t) | maintenance cost (patch V⁺ count per frame) | Definition 5.2 |
| E_recon(P′) | initial reconstruction cost | Definition 5.3 |
| $\hat{G}_{\mathcal{P}}$ | partition quotient graph | Definition 6.1 |
| Φ(P) | relational closure degree | Definitions 7.2–7.4 |
| C_self-consistency | self-consistency (1 − MFAS ratio) | Definition 7.2 |
| S_stability | stability (return-count ratio) | Definition 7.3 |
| R_redundancy | redundancy (patch-edge count) | Definition 7.4 |
| MFAS | minimum feedback arc set | Definition 7.2 |
| `unprojected` | explicit marker of a world relation omitted during extraction (L0.5 contract) | §1.5 |
| NT-T6 | Text → I projection operator (undefined, open item) | §1.5 |
| χ_g / χ_c | Euler characteristics of the 1-skeleton / 2-complex, bridged by χ_c − χ_g = F | §1.5 |
| GT-021 | one-sided online property — the graph-theoretic ground of multi-node reconciliation | §6.5 |
| YIN-YANG | the coverage-domain partition of V⁺ (yang = confirmable this time, yin = unconfirmed) | §1.1 |

# Appendix B: interface with the SPUM cognitive layer architecture

The chapters of this document correspond to the SPUM cognitive layer architecture (`SPUM_System_Outline.md` v5.2 §6.1):

| Layer | Position here |
|------|----------|
| L0 noumenal layer | §1.1: the all-domain relation edge set, pure V⁺/V⁻ operations, no observation |
| L0.5 graph-theoretic projection layer | the inferential substrate of all definitions and theorems: quotient graphs, MFAS, return counts, patch counts — all auditable graph-theoretic quantities |
| L1 popular-science interface layer | the metaphors of "projector", "coordinate system", "map and territory" |
| L2 classical projection layer | the classical philosophy-of-science language of Kuhn / Popper / Lakatos — demoted here to L2 approximations |

**Section-number mapping onto Outline v5.2 §6.x** (to avoid drift in cross-document references):

| This document | Outline | Topic |
|------|------|------|
| §1.2 / §1.2.1 | §6.1 (layer architecture) | layer decoupling / observer perturbation (COG-008) |
| §1.3 | §6.2 | double projection theorem (π₂ universal law + π₁ conditional assertion) |
| §1.5 | §6.1 (L0.5 layer) + the 11-22 adjudication | projection completeness contract / NT-T6 |
| §6.2–6.4 | §6.3 | incommensurability theorem + weak commensurability |
| §6.5 | §6.5 | protocol-layer reconciliation mechanism |
| §5.2–5.3 | §6.4 | second law of cognitive thermodynamics (Theorem 5.5 = Outline Theorem 6.3) |
| §7.2–7.4 | §6.3 (weak-commensurability item) | Φ's three parameters and the legitimacy of comparison |

> Note: this document has its own numbering (Theorem 6.3 = incommensurability, Theorem 5.5 = transition), different from the Outline §6.x theorem numbers; citations must say "this document" or "the Outline" and must not give a bare number.

**Core declaration**: every proposition in this document is stated at the L0.5 layer and reducible to a sequence of V⁺/V⁻ operations; every use of "energy", "thermodynamics" or "probability" has been demoted to counting language per the terminology declaration.

---

# References

## Philosophy of science (L2 object layer)

1. Kuhn, T. S. *The Structure of Scientific Revolutions*. University of Chicago Press, 1962. (the phenomenal object described by the theory of paradigms)
2. Popper, K. R. *The Logic of Scientific Discovery*. Routledge, 1959.
3. Lakatos, I. *The Methodology of Scientific Research Programmes*. Cambridge University Press, 1978.
4. Feyerabend, P. *Against Method*. New Left Books, 1975.

## Cognitive science

5. Hopfield, J. J. Neural networks and physical systems with emergent collective computational abilities. *PNAS* 79(8):2554–2558, 1982. (attractors and conceptual basins)
6. Rumelhart, D. E., McClelland, J. L. *Parallel Distributed Processing*. MIT Press, 1986. (cognition as weight evolution)
7. Friston, K. The free-energy principle: a unified brain theory? *Nature Reviews Neuroscience* 11:127–138, 2010. (a comparison with the cognitive minimization principle — this document substitutes edge-operation counts for free energy, avoiding a reification of probability)

## Formal epistemology and structural realism

8. Alchourrón, C. E., Gärdenfors, P., Makinson, D. On the logic of theory change: Partial meet contraction and revision functions. *Journal of Symbolic Logic* 50(2):510–530, 1985. (AGM belief revision — the topological forerunner of the patching mechanism)
9. Thagard, P. *Conceptual Revolutions*. Princeton University Press, 1992. (explanatory coherence ECHO — the connectionist forerunner of C_self-consistency)
10. Earman, J. *Bayes or Bust? A Critical Examination of Bayesian Confirmation Theory*. MIT Press, 1992.
11. Howson, C., Urbach, P. *Scientific Reasoning: The Bayesian Approach* (2nd ed.). Open Court, 1993.
12. Worrall, J. Structural realism: The best of both worlds? *Dialectica* 43(1–2):99–124, 1989. (ESR — structure retained across theories)
13. French, S., Ladyman, J. Remodelling structural realism: Quantum physics and the metaphysics of structure. *Synthese* 136:31–56, 2003. (OSR — structure is the noumenon)
14. Ladyman, J., Ross, D. *Every Thing Must Go: Metaphysics Naturalized*. Oxford University Press, 2007. (the programme statement of OSR)

## SPUM ontological literature

15. `SPUM_System_Outline.md` (v5.2, 2026-11-13) — the sole authoritative outline of this document; §6.1 cognitive layer architecture, §6.2–6.4 the three hard-core theorems, §6.5 protocol-layer reconciliation mechanism, §2.3 the three-tier tagging of the topological constant 12, §3.3 dv/dt ≤ const. The old citations "§20 / §19" were v4.x section numbers and are void.
16. An internal worldview note in the source repository — the worldview baseline; cognitive projection, the seven cognitive cages, the summary of topological-cognition experiments, the Gödel projection isomorphism. *(source repository only, not part of the public edition)*
17. `SPUM2610.md` — the complete theoretical text (⟨P, ε⟩ axioms, frame protocol, derivation of the imperfection theorem).
18. `graph-theory/spum-graph-axioms.md` — the five axioms of L0.5 graph theory (connection priority, dangling ends cannot be eliminated, frame snapshots, perfection unreachable, local closure sufficient).
19. The archive of the topological-cognition experiments P0/P1/P2/N015/N016, held in the central control repository (a cross-repository path; the experimental assets are archived there) — dangling-end gradient norm 2.5×, anchor drift (minimum 6.16, 0/18 passing the threshold), 90.5% dangling-end classification accuracy, the two-level closure criterion, and the N013 falsification test. *(source repository only)*
20. `eastern-image-numerology/human/spum-huangdi-neijing.md` — the formalization of the five-phase partition of the Chinese-medicine functional subnetwork (the topological phases of water / wood / earth / metal / fire), supporting case 6.3.
21. `graph-theory/spum-counting-relations.md` — the auditable counting-relation layer C1–C9, the graph-theoretic basis of Φ's three auditable parameters.
