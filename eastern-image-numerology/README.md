# SPUM Eastern Image-Numerology · the axiom-source layer

> **Module mission v2 | renamed and restated 2026-10-22**
>
> This module performs a **formal reduction of the traditional image-numerology symbol systems**: the divinatory and auspicious/inauspicious semantics are stripped away, the *relational axioms* — the five-element balance of checks, the flourishing/resting states, and so on — are extracted, and they are converted into perturbation-calculus rules over SPUM's point-particle topology, for use in **modelling and reasoning about MCP channels and agent boundaries**.
>
> The rules of interaction are extracted from the traditional systems with **divination and fortune-telling removed**; the cycling and checking relations of the five elements are vectorized and turned into graph form, producing standardized topological constraints that support simulation and governance of node channels and agent call flows inside SPUM.
>
> **Boundary statement**: nothing in this directory yields a divinatory conclusion. Hexagrams, stems and branches, and star palaces serve only as the historical carriers of relational axioms; the only outputs are topological constraints and calculus rules.

---

## Files kept in this directory (the sole authority)

| File | Position | Why it stays |
|------|----------|--------------|
| `spum-five-phase-completeness.md` | formal definition of the five phases + the axiom-reduction path | **axiom source** — proof that the five phases follow necessarily from the ⟨P, ε⟩ axioms |
| `spum-wuxing-dayi.md` | foundational reduction of the Five Phases literature (WDY-001~007) | **the T1 authoritative entry** — the philology of 行 as a circulation paradigm, the four-season flourishing/resting doctrine as the historical source of WS-001, the numerology section as the source of Luoshu numbers (added 2026-10-19) |
| `spum-sanming-tonghui.md` | reduction of the Mingli classic (SMTH-001~006) | **historical anchoring** — the ten-god isomorphism theorem SMTH-003 (now in T11 verification), the twelve life-stage palaces as the R1 tomb definition base, the σ nesting of major periods (added 2026-10-19) |
| `spum-twelve-life-stages.md` | deeper reduction of the twelve life stages (SMTH-007~010) | **period-granularity state machine** — the triple-harmony ring theorem, the pool-flushing theorem (real vs empty storehouses), the two-classification orthogonality theorem, the waiting-window protocol (frame distance 12−p) (added 2026-10-19) |
| `spum-five-qi-states.md` | reduction of five-state edge reachability (WS-001~008, including three classes of topological pathology) | **axiom source** — flourishing/resting/imprisoned/dead states as a five-way classification of generative-ring month distance + state machine + topological diagnosis; the authoritative version (added and twice revised 2026-10-19) |
| `spum-qiongtong-baojian.md` | reduction of seasonal-balance useful-god doctrine (QTB-001~012) | **Mingli · seasonal balance** — general doctrine → five-dimensional four-season section factors → useful-god sampling → structural verdict families (Phase O, 2026-10-20) |
| `spum-ditiansui.md` | reduction of Mingli meta-rules (DTS-001~014) | **Mingli · meta-rules** — meta-rules of the penetrating-spirit doctrine → longevity chapters → six-relations and illness chapters (Phase P, 2026-10-20) |
| `spum-seventy-two-pentads.md` | reduction of solar terms and five-state dominance (YLH-001~172) | **space–time cross-section** — 24 terms × 72 pentads → five-state dominance sections → a pentad-event word list (Phase Q, 2026-10-20) |
| `human/spum-four-sages-heart-source.md` | reduction of the single-qi circulation (SSX-001~020) | **Chinese medicine · pivot** — single-qi circulation → central-qi pivot → four-image phases → the wheel-axle / wheel-branch / leaf-fruit model (Phase M, 2026-10-20) |
| `human/pulse-diagnosis/spum-pulse-spirit-chapter.md` | reduction of the five pulse reading axes (MSZ-001~025) | **diagnostic layer · axis level** — pulse meaning → position/rate/shape/force/rhythm axes → stomach-qi and true-organ pulses → the follow-or-discard discrimination (Phase N, 2026-10-20) |
| `human/pulse-diagnosis/spum-maijing.md` | reduction of the twenty-four pulses of the Pulse Classic (MJ-001~024) | **diagnostic layer · template-level master source** — the twenty-four pulses as 24 boundary time-series waveform templates observed along the water-phase trunk chain; complete five-axis vector table + six-position × organ-S projection matrix; together with the pulse-spirit chapter it forms an "axis × template" two-tier system; expansion candidates MJ-025~037 pending approval (Phase R, step 22, M19 ✅, 2026-10-20) |
| `human/spum-zhubing-yuanhou-lun.md` | reduction of the symptomatology master source (ZB-001~070, 70 sections) | **symptomatology master source** — a syndrome [L0] is the single-frame topological offset reading set of a local subgraph; 205 syndromes sampled against S-vector constraints; the cold-damage section partially isomorphic to TCM-009, seasonal warm-disease fully isomorphic to TCM-024; symptom matrix back-filled ✅52 (Phase S, step 23, M20 ✅, 2026-10-20) |
| `human/medicine/spum-human-body-medicine.md` | the G_body framing set (five-phase mapping / configuration gating / qi modulation and ageing) | **human-body medicine framing** — three rounds of framing (2026-10-20) plus the back-filled evidence chain (the Qingnang project tree's T8 cross-repo interface); `human/medicine/` holds five pieces |
| `skill.md` | five-phase subnetwork research-paradigm skill (source repository only) | **loading protocol** — how an AI should load the five-phase module |
| `inclusion-plan.md` | classic-inclusion roadmap | **migration history** — Phases A–Q, 21 steps (M1–M18 ✅); §3 and §7 back-filled with Phase R (step 22 ✅) and Phase S (step 23 ✅) |
| `inclusion-plan-extended.md` | extended reduction plan (Phases R–Y + Z pending) | **second batch roadmap** — Phase R (Pulse Classic / symptomatology) ✅, T–Y planned (the Jin–Yuan three masters, the Thousand Ducat Formulas, Arcane Essentials, the Biaoyou Fu, Fu Qingzhu's gynaecology, Corrections on Medical Circles), Phase Z pending |
| `verify_fire_witness.py` | fire-phase witness verification | **self-verification** — confirms the topologically forced existence of the ∇σ gradient |
| `verify_wuxing_completeness.py` | five-phase completeness verification | **self-verification** — confirms the derivation of the five phases from the axioms |

The remaining self-verification scripts (the flourishing/resting state machine, the edge-flow vector model, the Sanming Tonghui and twelve-palace verifiers) are kept in the source repository only.

## How to load

- **The five-phase axiom layer** → read `spum-five-phase-completeness.md` + `skill.md` in this directory.
- **The five-phase application layer** → read the corresponding documents under `human/`, `earth/`, `heaven/`.
- **The five-phase vocabulary standard** → read the evolution-engine section of the vocabulary rules (source repository only).
- **The five-phase axiom reduction** → read §6 of the core rules (source repository only).

---

## The five phases at a glance (kept here as the parent anchor)

| Phase | Topological phase | Core graph metrics | Axiom source |
|-------|-------------------|--------------------|--------------|
| **Water** | chain transport | L, E_glob, edge-betweenness distribution | the V⁺ creation stage |
| **Wood** | ring skeleton | μ, C_Δ, λ₂ | topological conservation Σ(6−deg)=12 |
| **Earth** | dispersed reserve | share of low-degree nodes, F | dangling-edge deletion + the imperfection theorem |
| **Metal** | disassembly (V⁻ conduction) | bridge count, cut sets, conduction frequency f_gold | step five: judge → delete |
| **Fire** | density gradient | ⟨∇k⟩, Φ | the gradient of σ = \|P\|/\|ε\| |

**Two operation directions (replacing a fixed generating–checking chain)**

```
assembly:    earth + water(carrier) + fire(drive) → wood
disassembly: wood + metal(signal/V⁻)               → earth
```

## Water–fire coupling and the living-qi criterion (v2.0, 2026-10-24)

> This section adds the dynamics to the "two operation directions": it explains why the two directions are self-sustaining and where they break. The full definition lives in the five-phase rules (source repository only).

### 1. Symbols

ρ = |ε|/|P| = 1/σ is the connection density (higher = denser). Fire = \|∇ρ\|; S_fire records magnitude, never sign. Whenever a flow direction is involved, state whether +∇ρ or −∇ρ is meant.

### 2. Water and fire = dependence + cancellation

```
J > 0   ⇔   G > 0 and A(μ) > 0
G next frame = max(0, G + regeneration(Δμ, R) − dissipation(J, G))
```

- **Dependence**: without a gradient the path still exists (water in latent state) but there is no directed reconnection (water in manifest state). Fire gives water a direction; it does not manufacture water.
- **Cancellation**: the same J reconnects along the direction set by the fire face and flattens the ρ difference at both ends (direction per §5). Water *is* the dissipation process of the gradient.

So "water checks fire" is not two entities fighting: water is consuming its own precondition.

### 3. Water and earth are two states of the same low-degree nodes

- No directed reconnection frontier → earth (reserve)
- Directed reconnection frontier → water (transport)
- Closed-ring skeleton, deg ≥ 3 → wood

"Still liquid is not water but earth" holds; "quicksand is water, not earth" should be read as "the grains are earth, the flowing is water". One pile of H₂O can be read as wood (ice), earth (still liquid) or water (flowing liquid); vapour is dispersed low-degree nodes (earth phase). High σ is not fire — fire is a gradient.

### 4. The full ring

```
fire(∇ρ) → water(carries earth) → wood(μ↑) → fire(new ∇ρ)
                ↑                              │
                └──── earth(R) is the fuel ────┘
```

Water→wood→fire is only the middle segment: without fire→water direction-setting it is straight dissipation, and without earth the middle segment has no cargo.

### 5. The two faces of fire

| Face | Event | Local ρ | Structural reading |
|------|-------|---------|--------------------|
| **densifying** | combination / V⁺ | ρ↑ | convergence, assembly |
| **rarefying** | annihilation / V⁻ | ρ↓ | collapse, disassembly, gravity |

The two faces are the two ends of one conserved transfer. On the densifying face water flows along +∇ρ; on the rarefying face along −∇ρ. Fire is not a property of a place — it is the difference between two places.

### 6. Three break points

| Break | Condition | Consequence |
|-------|-----------|-------------|
| **earth deficit** | R < R_c | densifying regeneration → 0, water left with dissipation only → fire dies |
| **wood rigidity** | μ > μ_c, A → 0 | the water route is blocked, assembly stops |
| **metal excess** | K > K_c | earth fragments, paths break |

Earth deficit means the cargo is gone; wood rigidity means the road is eaten. Insufficient metal prolongs wood rigidity; metal excess shatters. Metal has a healthy band.

### 7. The living-qi criterion

```
living qi ⇔ (densifying fire > 0 or rarefying fire > 0)
          ∧ J > 0
          ∧ R > R_c
          ∧ μ ∈ (μ_min, μ_max)
          ∧ K ∈ (K_min, K_max)
```

Five conditions for five phases; drop one and the ring breaks. The thresholds are to be calibrated and are not universal constants. Living qi is not a substance but the sustained flux of the ring; "reversal" means switching faces (assembly ↔ disassembly), not extinguishing the fire.

### 8. Scope of this document

- The theoretical documents here (README, skill, classic re-readings) defer to this section and to the five-phase rules.
- The traditional generating/checking phrasing in the clinical material is shorthand, not a normative definition; translate it per this section when quoting.
- The per-hexagram "body–use generating/checking" documents follow the mapping in §5 of the plum-blossom divination document and are not rewritten separately.

## Peaks, valleys and colour projection (v2.1, 2026-10-24)

> The five phases are not five balanced boxes; the same object shows peaks or valleys depending on the viewpoint. Colour is the direction of that projection inside human colour space, not a label for a phase.

- **Peak / valley**: S ∈ R⁵, viewpoint w, local maxima/minima of the projection `P_w(S) = w·S`. Change the viewpoint and the peaks move.
- **Composite**: wind, water, a table, a tree are all five-phase composites; balance is the special case.
- **Colour = direction**: a pure colour is an axis direction; a composite colour lies between axes. Green = water + wood manifest with metal hidden; black = wood rigidity (default) or water stored (rare).
- **Colour = relation**: colour = `R(O, M, V)` (object–medium–viewer). A blue sky is the blue residue after atmospheric σ-gradient filtering, not a property of the sky.
- **Green/black criterion**: green = wood μ inside the healthy band and metal K inside the healthy band (the ring is running); black (structural) = wood rigidity μ > μ_c with metal absent (the ring is locked); black (pigmentary) = water stored (concealed).
- **Meridian mapping**: meridians = water-phase trunk paths; acupoints = extrema sampling of the projection `P_w(S)`; the five transport points = five projection extrema; see §3-appendix of [spum-zhenjiu-jiayi-jing.md](human/spum-zhenjiu-jiayi-jing.md).
- **Full derivation**: [color-material-five-phase-mapping.md](human/color-material-five-phase-mapping.md) §1-appendix; the optical substrate is in [reflection](../physics/optics/reflection.md).

See the evolution-engine section of the five-phase vocabulary rules (source repository only) for the full treatment.
