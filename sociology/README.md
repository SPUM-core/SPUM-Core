# SPUM Sociology

> A topological formalization of the social relation network. Every object of sociology — relations, groups, power, institutions, culture, inequality, change — is reduced to a graph-theoretic expression in terms of ⟨P, ε⟩ + the S vector + the σ gradient.
>
> **Core stance**: sociology is not "the study of people". It is the precise science of **people as nodes, social relations as edges, and social structure as subgraph topology**. Confucius (Analects, Great Learning) was the earliest engineer of social subgraph topology; this module extends the Confucian intuition about social topology into a complete graph-theoretic framework for sociology.
>
> **Navigation**: skill.md (source repository only) — 57 nodes + simulation engine + reduction of the four classical sociologists + nine mid-range structures

---

## Directory layout

```
sociology/
├── README.md                    # this file — master index
├── skill.md                     # sociology subnetwork research-paradigm skill (57 nodes + engine + four classics + nine mid-range papers)
├── spum-social-network.md       # social relations as a SPUM subgraph (3 nodes)
├── spum-group-formation.md      # V⁺/V⁻ group dynamics at social scale (3 nodes)
├── spum-power-and-hierarchy.md  # centrality, hierarchy, power (3 nodes)
├── spum-inequality.md           # the σ gradient and social inequality (3 nodes)
├── spum-institutions.md         # institutions as stable subgraph patterns (3 nodes)
├── spum-culture.md              # culture as a shared cognitive projection (3 nodes)
├── spum-social-change.md        # social change, collapse, reconstruction (3 nodes)
├── spum-huainanzi.md            # multi-level governance: cosmos–society σ coupling (17 nodes, HNZ-001~017)
├── spum-simmel.md               # classical reduction ①: formal sociology (dyad and triad / the stranger / secrecy / conflict; SOC-044~045)
├── spum-durkheim.md             # classical reduction ②: mechanical/organic solidarity, anomie, suicide (SOC-046)
├── spum-weber.md                # classical reduction ③: three types of authority = three parameter settings of Power, bureaucracy, rationalization (0 new nodes)
├── spum-marx.md                 # classical reduction ④: class / exploitation / alienation / ideology (SOC-047, cross-registered with economics)
├── spum-family-and-kinship.md   # mid-range 3A: family / marriage / generations / kinship terms (SOC-023~025)
├── spum-organizations-and-roles.md # mid-range 3A: organization / role slot / span of control (SOC-026~028)
├── spum-state-and-governance.md # mid-range 3A: state / sovereignty / citizenship (SOC-029~031)
├── spum-religion.md             # mid-range 3B: religious institutional edges / ritual / taboo (SOC-032~034)
├── spum-deviance-and-social-control.md # mid-range 3B: deviance / labelling / social control (SOC-035~037)
├── spum-socialization-and-identity.md  # mid-range 3B: socialization / identity / role conflict (SOC-038~040)
├── spum-collective-behavior-and-social-movements.md # mid-range 3C: collective behaviour / movements / narrative (SOC-041~043)
├── spum-cities-and-population.md # mid-range 3C: cities / communities / migration (SOC-048~050)
├── spum-digital-society-and-ai-nodes.md # mid-range 3C: platforms / AI agents / digital Dunbar (SOC-051~053)
├── inclusion-plan.md            # module roadmap (Phases 0~5, opened 2026-10-21, all complete)
├── separation-admission-assessment.md # S1/S2/S3 separation assessment (Phase 5; verdict: qualified, but keep in the parent repository)
├── verify_sociology.py          # social simulation verification (falsifiable experiments E1~E7, 15/15 hard assertions)
├── verify_thresholds.py         # health-vector threshold calibration (healthy/pathological contrast, 3/3 directional assertions)
└── sim/                         # social simulation engine and application tools (stdlib only, no core dependency)
    ├── metrics.py               # graph metrics (σ/deg/L/C/δ/Gini/BC/modularity/power law/hierarchy)
    ├── society_core.py          # the G_social frame state machine (V⁺/V⁻, capacity, Matthew effect, in-group)
    ├── shocks.py                # exogenous shocks (hub removal / technology shock / fragmentation tipping-point scan)
    ├── dashboard.py             # application ① social health dashboard (CSV → C1~C8 + H_social + BC ranking)
    ├── org_diagnose.py          # application ② organizational diagnosis (three sources of Power / single point / parallel channels)
    ├── policy_sandbox.py        # application ③ policy sandbox (in-situ δ fragmentation point + three-level warning)
    ├── threshold_calibration.txt # health-threshold scan results (simulation-calibrated)
    └── verification-report-Phase1.md # seven experiments, falsification corrections and the calibration-upgrade table
```

---

## File index

| File | Central claim | Nodes |
|------|---------------|-------|
| [spum-social-network.md](spum-social-network.md) | G_social ⊂ ⟨P,ε⟩; deg = number of social connections; social edge V⁺/V⁻; σ = social density; imperfection = isolates always exist | SOC-001~004 |
| [spum-group-formation.md](spum-group-formation.md) | group = a σ-coupled, heavily clustered connected subgraph; boundary = a σ discontinuity surface; in-group preference = σ-isomorphic cognitive economy; Dunbar number = d_max | SOC-005~007 |
| [spum-power-and-hierarchy.md](spum-power-and-hierarchy.md) | power = deg + betweenness + V⁻ capacity; hierarchy = natural emergence under a d_max constraint; revolution = removal of high-betweenness nodes | SOC-008~010 |
| [spum-inequality.md](spum-inequality.md) | inequality = uneven σ distribution; Matthew effect = V⁺ positive feedback; mobility = migration along ∇σ | SOC-011~013 |
| [spum-institutions.md](spum-institutions.md) | institution = a cross-frame stable subgraph configuration + self-referential edge confirmation; entrenchment = triple lock; collapse = replacement edges completed | SOC-014~016 |
| [spum-culture.md](spum-culture.md) | culture = the set of mutually translatable [L2] projections under σ isomorphism; language = symbolic encoding of V⁺ patterns; conflict = σ difference that cannot be translated | SOC-017~019 |
| [spum-social-change.md](spum-social-change.md) | slow change = per-frame V⁺ accumulation; revolution = δ > δ_crit → V⁻ cascade; technology = a new class of V⁺ operator | SOC-020~022 |
| [spum-huainanzi.md](spum-huainanzi.md) | cosmos–society σ coupling; the mapping of heavenly to human way; management of the four seasons as frames; the ruler's technique (central-node protocol); equalizing customs (managing σ diversity); the great convergence | HNZ-001~017 |
| [spum-simmel.md](spum-simmel.md) | formal sociology = topology only, never attributes; the quantitative determination of dyad and triad; the stranger = high BC, low C bridging; conflict hardens boundaries | SOC-044~045 |
| [spum-durkheim.md](spum-durkheim.md) | mechanical solidarity = high-C isomorphism / organic solidarity = low-C interdependence (META-T3); anomie = an institutional-edge vacuum; four suicide types = integration × regulation, 2×2 | SOC-046 |
| [spum-weber.md](spum-weber.md) | traditional / charismatic / legal authority = three weightings α/β/γ of the three Power sources; bureaucracy = officed formal edges; rationalization = the F/I transformation; iron cage = triple lock | (subtypes of SOC-008) |
| [spum-marx.md](spum-marx.md) | class = a discrete region cut out of a continuous σ distribution and fixed by institutional edges; exploitation = net flow direction of edge weights; alienation = META-T8 projected onto labour; ideology = cognitive lock | SOC-047 |
| [spum-family-and-kinship.md](spum-family-and-kinship.md) | family = the smallest highly stable closed subgraph; marriage = a ritualized two-way edge; generations = derived from an initial edge set; kinship terms = edge-type encoding | SOC-023~025 |
| [spum-organizations-and-roles.md](spum-organizations-and-roles.md) | organization = nested subgraphs under a goal constraint; role = a replaceable slot; span of control = d_max projected onto the organization; department = subgraph partition | SOC-026~028 |
| [spum-state-and-governance.md](spum-state-and-governance.md) | state = monopoly on legitimate V⁻; sovereignty = no higher V⁻ within the territory; governance = the central-node protocol; citizenship = a guaranteed minimum degree | SOC-029~031 |
| [spum-religion.md](spum-religion.md) | religion = institutional edges anchoring a transcendent subgraph (outsourced surveillance); ritual = σ resonance; taboo = over-quantity V⁻ punishment edges | SOC-032~034 |
| [spum-deviance-and-social-control.md](spum-deviance-and-social-control.md) | deviance = departing from institutional edges; labelling = a self-referential edge made self-fulfilling; control = formal/informal pruning; prison = forced reconnection | SOC-035~037 |
| [spum-socialization-and-identity.md](spum-socialization-and-identity.md) | socialization = a new node builds edges into H; resocialization = forced cut and reconnect; identity = a self-referential position; role conflict = mutually exclusive templates | SOC-038~040 |
| [spum-collective-behavior-and-social-movements.md](spum-collective-behavior-and-social-movements.md) | collective behaviour = a temporary chain of information V⁺; movement = a narrative-coupled cross-group subgraph; movements mostly build edges, revolutions end in V⁻ cascades | SOC-041~043 |
| [spum-cities-and-population.md](spum-cities-and-population.md) | city = an extreme field of σ spatial differentiation; community = a high-C island; migration = edge-set rewiring; urbanization = a large subgraph swallowing others | SOC-048~050 |
| [spum-digital-society-and-ai-nodes.md](spum-digital-society-and-ai-nodes.md) | platform = non-human high betweenness; algorithm = V⁺ matchmaking; AI agent = an autonomous V⁺/V⁻ actor; digital Dunbar = apparent lift | SOC-051~053 |

---

## Nodes at a glance

```
SOC-001  G_social (society = a κ subgraph)
SOC-002  V⁺_social / V⁻_social (creation and decay of social edges)
SOC-003  σ_social (social density = people / relations ratio)
SOC-004  social imperfection theorem (isolates always exist)
SOC-005  group definition (connected subgraph with high internal, low external density)
SOC-006  in-group preference (σ isomorphism → cognitive economy)
SOC-007  Dunbar number (d_max ≈ 150 — the cognitive capacity ceiling)
SOC-008  power (a composite of degree, betweenness and V⁻ capacity)
SOC-009  hierarchy (natural emergence under the d_max constraint)
SOC-010  revolution (removal of high-betweenness nodes → V⁻ cascade)
SOC-011  inequality (uneven σ distribution)
SOC-012  Matthew effect (V⁺ positive feedback — high degree attracts more V⁺)
SOC-013  social mobility (nodes migrating along ∇σ)
SOC-014  institution (cross-frame stable subgraph + self-referential edge confirmation)
SOC-015  triple lock (topology + cognition + expectation)
SOC-016  institutional collapse (replacement edges completed → old edges abandoned)
SOC-017  culture (σ isomorphism → mutually translatable [L2] projections)
SOC-018  language (symbolic encoding of V⁺/V⁻ patterns)
SOC-019  cultural conflict (σ difference → projections become untranslatable)
SOC-020  slow change (per-frame V⁺ accumulation)
SOC-021  fast change / revolution (δ > δ_crit → V⁻ cascade)
SOC-022  technological change (a new V⁺ operator → degree distribution rebuilt)

_classical four, reduction nodes (v2.0)_
SOC-044  triadic structure / the third party (betweenness / arbitration / minimal carrier of majority rule, Simmel)
SOC-045  the boundary function of conflict (external controlled V⁻ hardens internal C/Q, Simmel)
SOC-046  anomie / normative vacuum (old institutional edges cut, new ones not yet built, Durkheim)
SOC-047  alienation / irreversible lock of functional transfer (META-T8 projected onto labour, Marx)

_mid-range structure nodes (v2.1, 3A organization and family)_
SOC-023  family (smallest highly stable closed subgraph)   SOC-024  generational seed subgraph (derived from a parent node)   SOC-025  kinship term (edge-type encoding)
SOC-026  formal organization (nested subgraphs under a goal constraint)   SOC-027  role slot (replaceable topology template)   SOC-028  span of control (d_max organization projection)
SOC-029  state (monopoly on legitimate V⁻)   SOC-030  sovereignty (no higher V⁻ in the territory)   SOC-031  citizenship (guaranteed minimum degree)
_mid-range structure nodes (v2.1, 3B institutional extensions)_
SOC-032  religious institutional edge (anchors the transcendent)   SOC-033  ritual resonance (collective effervescence)   SOC-034  taboo (over-quantity V⁻ punishment)
SOC-035  deviance (departing from institutional edges)   SOC-036  labelling self-referential edge (self-fulfilling)   SOC-037  social control (formal/informal pruning)
SOC-038  socialization (building edges into H)   SOC-039  identity self-reference (position report)   SOC-040  role conflict (mutually exclusive degree templates)
_mid-range structure nodes (v2.1, 3C cluster / space / digital)_
SOC-041  collective behaviour (temporary chain of information V⁺)   SOC-042  movement subgraph (narrative coupling)   SOC-043  narrative coupling ([L2] coupling edges)
SOC-048  city (extreme field of σ spatial differentiation)   SOC-049  community island (high-C island)   SOC-050  migration rewiring (edge-set rewrite)
SOC-051  platform node (non-human high betweenness)   SOC-052  AI agent node (autonomous V⁺/V⁻)   SOC-053  digital Dunbar (apparent lift vs d_max)

_HNZ nodes (Huainanzi)_
HNZ-001  cosmos–society σ coupling (Treatise on Celestial Patterns — a multi-layer σ network)
HNZ-002  four-season frame management (Treatise on Seasonal Rules — governing by frame norms)
HNZ-003  geographic σ differentiation (Treatise on Terrain — differences in geographic density)
HNZ-004  the sage = a global σ observer (cognitive cross-scale tracking)
HNZ-005  great convergence (∀ S_i ∈ H_i + cross-region connectivity)
HNZ-006  the politics of non-action (never operating against the σ gradient)
HNZ-007  the ruler's technique = the central-node operating protocol (threefold constraint on power)
HNZ-008  ruler non-acting, ministers acting (hierarchy emergence + central-node subtraction)
HNZ-009  law = institutional edges (cross-frame stable subgraph with V⁻ punishment)
HNZ-010  position = betweenness power (power from topological location)
HNZ-011  expediency = exceptional V⁻ operation (unconventional frames when δ > δ_crit)
HNZ-012  matching talent to task = degree–capability matching
HNZ-013  equalizing customs = managing σ diversity (each region autonomously satisfies S_i ∈ H_i)
HNZ-014  edification = slow [L2] V⁺ reconstruction
HNZ-015  rites and music = a multi-subgraph σ resonance protocol
HNZ-016  syncretist composition = multi-σ protocol routing
HNZ-017  law changes with the times = σ-adaptive update of institutional edges
```

### R1–R9 mapping

| Root node | SOC node | Mapping |
|-----------|----------|---------|
| R1 ⟨P,ε⟩ | SOC-001 | G_social — the social network subgraph |
| R2 V⁺/V⁻ | SOC-002 | creation / decay of social edges |
| R3 discrete frame | SOC-020 | frame-by-frame accumulation of change |
| R4 dv/dt | SOC-007 | Dunbar number — the cognitive capacity ceiling |
| R5 imperfection | SOC-004 | society always has isolates / institutions always have holes |
| R6 S vector | SOC-014 | the S vector of an institution — inside H or not |
| R7 H | SOC-013 | the healthy range of social mobility |
| R8 ΔS | SOC-020 | per-frame social change |
| R9 σ | SOC-003, SOC-011 | σ_social — the core metric of social density |

---

## Link to the Confucian module

Sociology directly inherits the social-topology substrate of the Confucian module (`philosophy/`):

| Confucian concept | Confucian node | Sociological extension |
|-------------------|----------------|------------------------|
| 仁 (benevolence) = deg(v) ∈ [d_min, d_max] | RU-001 | → SOC-001 (degree-based definition of society) |
| 礼 (rites) = maintaining S ∈ H socially | RU-002 | → SOC-014 (the H-maintenance mechanism of institutions) |
| 恕 (reciprocity) = σ coupling symmetry | RU-003 | → SOC-005, SOC-006 (σ isomorphism and group formation) |
| 平天下 (peace under heaven) = ∀ S ∈ H | RU-017 | → SOC-011 (the inequality threshold) |

---

## Milestones

| Milestone | Content | Status |
|-----------|---------|--------|
| **v1.0** | 7 sub-files + skill + README (22 nodes) | ✅ 2026-06-15 |
| v1.1 | computable graph metrics (social formulas for clustering, betweenness, σ distribution) | ✅ 2026-06-16 |
| Phase 0 | baseline debt clean-up: HNZ-001~017 registered, duplicate edge lists merged, skill as single source, navigation completed, threshold criteria audited | ✅ 2026-10-21 |
| v1.2 / Phase 1 | social simulation experiments (sim/ engine + 7 falsifiable experiments + verify, 15/15 hard assertions) | ✅ 2026-10-21 (see [sim/verification-report-Phase1.md](sim/verification-report-Phase1.md)) |
| v2.0 / Phase 2 | reduction of the four classical sociologists (Simmel / Durkheim / Weber / Marx): four three-part translation tables + SOC-044~047 registered (4 nodes, 12 edges) + bidirectional registration with economics | ✅ 2026-10-21 |
| v2.1 / Phase 3 | nine mid-range papers (family / organization / state; religion / deviance / socialization; collective / city / digital): 27 nodes (SOC-023~043, 048~053) + 55 edges; "person = node" revised to "actor = node" | ✅ 2026-10-21 |
| v2.2 / Phase 4 | cross-module bridging formalized: 134 SOC endpoint edges (GT 6 / WX 5 / LING 6 / ECON 10 / HNZ 22 / PROG 3); META-T1~T8 registered as social projections; five-phase mapping; logic tree rewritten; RU edges kept commented out under D11 | ✅ 2026-10-21 |
| v2.3 / Phase 5 | three application tools (dashboard / org_diagnose / policy_sandbox) + verify_thresholds calibration; fixed a bug where BC normalization was 2× too large; S1/S2/S3 separation assessment (qualified, recommended to stay in the parent repository) | ✅ 2026-10-21 |
