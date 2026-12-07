# SPUM — Geometric Reduction

> Geometry is not the noumenon. It is what the ⟨P, ε⟩ relation network produces once it is projected into cognition. L0 has no geometry (a purely combinatorial integer rotation system); geometry begins at the L1 local projection.
>
> **Core principle**: relation → node → point → line → plane → solid → dimension → distance → angle → curvature → π. Every geometric concept has a topological prototype and the order of occurrence cannot be skipped. π is a cognitive projection factor, not a cosmic constant. 12 is the forced solution of Euler's identity and contains no π.
>
> **Navigation skill**: skill.md (source repository only) — 38 nodes, 7 loading strategies, paradigm overview.

---

## Directory layout

```
geometry/
├── README.md                       # this file — master index
├── spum-geometric-axioms.md        # GEO-001~008: axioms + the five-layer role of geometry (L0–L4)
├── euclidean-geometry/
│   ├── spum-genesis.md             # GEO-009~017: the twelve births (refined SGG index)
│   └── spum-combinatorial-identities.md  # GEO-018~020: Σ(6−deg)=12 / Gauss–Bonnet (refined CGB index)
├── finsler-geometry/
│   ├── spum-finsler-postulates.md  # GEO-021~026: postulates F1–F6 (new)
│   ├── spum-randers-metric.md      # GEO-027~030: geometrizing the σ field (new)
│   └── spum-paradox-two-solution.md # GEO-031~033: defining the embedding metric (new)
└── spum-geometry-application-bridge.md   # GEO-034~038: cross-module bridge
```

---

## File index

| File | Node range | Central claim |
|------|-----------|---------------|
| [spum-geometric-axioms.md](spum-geometric-axioms.md) | GEO-001~008 | geometric projection axiom, relation precedes geometry, discreteness first, demotion of π, genesis of dimension, necessity of the sphere, the three-way projection invariant, the five-layer role of geometry |
| [spum-genesis.md](euclidean-geometry/spum-genesis.md) | GEO-009~017 | the twelve births: relation→node→point→line→plane→solid→dimension→distance→area→volume→angle→π |
| [spum-combinatorial-identities.md](euclidean-geometry/spum-combinatorial-identities.md) | GEO-018~020 | spherical Euler V−E+F=2 / angle deficit Σ(6−deg)=12 / Gauss–Bonnet projection 4π=12·(π/3) |
| [spum-finsler-postulates.md](finsler-geometry/spum-finsler-postulates.md) | GEO-021~026 | F1 direction dependence / F2 non-reversible metric (corollary R1: round-trip blindness) / F3 anisotropy of the σ field / F4 V⁺V⁻ duality / F5 induced coordinates / F6 Randers form |
| [spum-randers-metric.md](finsler-geometry/spum-randers-metric.md) | GEO-027~030 | g_ij induced by σ, b_i induced by ∇σ, r⁻² degeneration of gravity, cumulative redshift reading |
| [spum-paradox-two-solution.md](finsler-geometry/spum-paradox-two-solution.md) | GEO-031~033 | the Finsler answer to AGENT.md §paradox two ("embedding metric undefined") |
| [spum-geometry-application-bridge.md](spum-geometry-application-bridge.md) | GEO-034~038 | physics→gravity / cosmology→redshift / chemistry→sphere / graph theory→metrics / L0–L4 unification |

---

## The 38 nodes at a glance

```
Axiom layer GEO-001~008
  001 projection axiom   002 relation first   003 discreteness first
  004 demotion of π      005 genesis of dimension   006 necessity of the sphere
  007 projection invariant triad   008 five-layer role of geometry

Euclidean genesis GEO-009~017
  009 relation   010 node   011 point
  012 line       013 plane  014 solid
  015 dimension  016 distance   017 π

Combinatorial identities GEO-018~020
  018 spherical Euler identity   019 angle-deficit identity   020 Gauss–Bonnet projection

Finsler postulates GEO-021~026
  021 F1 direction dependence   022 F2 non-reversible metric
  023 F3 σ-field anisotropy     024 F4 V⁺V⁻ duality
  025 F5 induced coordinates    026 F6 Randers form

Randers metric GEO-027~030
  027 Randers metric   028 σ-field metric correspondence
  029 power degeneration of gravity   030 cumulative redshift reading

Paradox two, resolved GEO-031~033
  031 embedding metric defined   032 induced coordinate function   033 paradox two closed

Application bridge GEO-034~038
  034 physics→geometry   035 cosmology→geometry
  036 chemistry→geometry 037 graph theory→geometry   038 L0–L4 unification
```

---

## How this module sits among the others

```
             ┌── graph-theory/  GT-001~026 (topological layer: is the structure legal?)
             │                  GT-027~032 (sphere-geometry layer: how does it move?)
             │
             ├── physics/  (gravity = space flow, reading ∇σ; light = eternal particle; matter = interlocking gaps)
             │
⟨P, ε⟩ ──── geometry/ ──── relativity-and-cosmology/  (redshift, induced coordinates, L0.5 embedding)
             │
             ├── mathematics/  (V⁺/V⁻ primitives, category = directed subgraph, number theory)
             │
             └── OpenSPUM/  (L0–L4 code implementation)
```

**Layer clarification**

- GT-027~032 (sphere geometry) is **direct noumenon at L3**, the matter layer (nucleus / bond angle / shell).
- The Finsler geometry here is an **L2 projection-layer artifact** (embedding metric / direction dependence).
- Both are pinned by the same relation network, but they live on different projection layers and cannot be derived from one another.

---

## Milestones

| Version | Content | Status |
|---------|---------|--------|
| v1.0 | axiom layer + Euclidean genesis + combinatorial identities | ✅ |
| v1.1 | Finsler postulates F1–F6 | ✅ |
| v1.2 | Randers metric + σ-field geometrization | ✅ |
| v1.3 | paradox two closed + application bridge | ✅ |

---

## Reference material (not nodes, reduction examples)

| File | Nodes | Content |
|------|-------|---------|
| [zhihu-12-vertex-5-regular-component-separation.md](zhihu-12-vertex-5-regular-component-separation.md) | GEO-018~020 | reduction of an external Zhihu discussion: can the 12-vertex 5-regular component be separated by local rewriting? |
