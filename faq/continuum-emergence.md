# Q004: how continuous spacetime emerges from the discrete

> **The question**: given a discrete ⟨P, ε⟩ network, how does the smooth continuous spacetime we perceive emerge from purely topological connection (adjacency / non-adjacency)? If it depends on a "statistical averaging over many P", a coarse-graining rule must be defined — and that rule is either a meta-law imposed on top of ε (violating "a single ontological basis") or it must arise spontaneously from some substructure inside ε. In SPUM, what is this coarse-graining Hamiltonian?
>
> **One-line answer**: the coarse-graining operator is not imposed. It is intrinsic to the **cross-node overlap statistical field of the VSPT virtual-face particle tree**. Every saturated node's unfilled connection gaps (virtual faces) extend virtual-relation branches outward; neighbouring nodes' VSPT branches overlap and interpenetrate, and the degree of overlap is itself the natural coarse-graining Hamiltonian. The "continuous spacetime" humans perceive is the superposition statistics of an enormous field of interlocking virtual relations — no merging rule needs to be bolted on.
>
> **Authoritative outline**: root [`SPUM_System_Outline.md`](../SPUM_System_Outline.md) §2 (intrinsic properties of space particles — virtual faces). Graph nodes: VSPT-001 (virtual/real face distribution), N014 (crystallite), N015 (hierarchy), N019 (geometry = statistical projection).

---

## 1. Starting point: an imposed coarse-graining rule leads to infinite regress

Suppose a coarse-graining rule is introduced to explain "discrete → continuous" (real-space lattice renormalization, block-spin transformation).

Then:
1. The rule defines "how to merge a set of discrete P into macroscopic lattice sites".
2. The rule itself must come from some deeper theory.
3. That theory either returns to ⟨P, ε⟩ (bootstrapping) or introduces another meta-rule.
4. Explaining the meta-rule needs yet another meta-rule → **infinite regress**.

**Conclusion: the coarse-graining rule must arise spontaneously from a substructure inside ⟨P, ε⟩; it cannot be imposed.**

This is the core difference between SPUM and other discrete quantum-gravity frameworks (causal sets, loop quantum gravity, ER=EPR).

---

## 2. VSPT virtual faces: the built-in coarse-graining substructure

### 2.1 Virtual faces are inevitable

By the imperfection theorem (N013), any saturated node (crystallite) necessarily has **virtual faces** — unfilled connection gaps:

```
crystallite degree = κ (saturated)
theoretical maximum degree = D_max = 4κ (the 3-D close-packing hard limit)
virtual faces = D_max − κ > 0  (N013 forces δ > 0)
```

These virtual faces are not "nothing". They are the anchors of dangling potential edges — the gaps where relation tension is unbalanced.

### 2.2 The VSPT virtual-relation tree

Each virtual face extends a **virtual-relation branch** (VSPT branch) outward:

- A branch is a **latent relation** (not yet solidified into a real edge ε).
- Branches obey the three VSPT laws: minimum connectivity k ≥ 3, branch angle ≈ 120°, density power law ρ ∝ r⁻³.
- Branch density decays with distance r, and the decay is exactly controlled by ρ ∝ r⁻³.
- The number of virtual faces per saturated node is of order O(κ) ≈ O(50).

### 2.3 Cross-node branch overlap

Two neighbouring saturated nodes' VSPT branches necessarily overlap in the region between them:

```
node A's VSPT branch ↘
                       ↕ overlap zone (superimposed virtual-relation density)
node B's VSPT branch ↗
```

The virtual-relation density in the overlap zone = ρ_A(r_A) + ρ_B(r_B). When N nodes' VSPT fields are superimposed, the total virtual-relation density is:

```
ρ_total(x) = Σ_i ρ_i(|x − x_i|)   where ρ_i(r) ∝ r⁻³
```

---

## 3. The intrinsic definition of the coarse-graining operator

### 3.1 The virtual-face overlap tensor

The **Virtual-Face Overlap Degree (VFOD)** is SPUM's intrinsic coarse-graining operator:

```
VFOD(x) = Σ_{i,j} overlap(VF_i, VF_j) · kernel(|x − x_i|, |x − x_j|)
```

It meets every requirement of a coarse-graining operator:

| Requirement | How VFOD meets it |
|-------------|-------------------|
| **locality** | virtual-relation density decays as r⁻³, so overlap is confined to neighbourhoods |
| **continuity** | the statistical superposition of many discrete virtual relations yields a smooth density field |
| **no external parameters** | branch density ρ ∝ r⁻³ is derived from the VSPT growth rule, not presupposed |
| **hierarchical nesting** | the N015 fractal constraint keeps coarse-graining consistent across scales |

### 3.2 The form of the equivalent Hamiltonian

No hand-written "merging rule" is needed. The system's effective Hamiltonian is just the total overlap integral of the virtual-relation field:

```
H_eff = ∫ VFOD(x) d³x
```

This is not imposed — it is the counting of all VSPT branch overlaps. Microscopically there is only a discrete binary judgment ("do these branches overlap?"); macroscopically it appears as a smooth function.

---

## 4. The fundamental difference from existing discrete quantum-gravity frameworks

| Framework | Source of the coarse-graining rule | Imposed? |
|-----------|-----------------------------------|----------|
| **causal sets** | hand-defined causal order + embedding into a Lorentzian manifold | yes (causal order is input) |
| **loop quantum gravity** | spin networks → spin-foam amplitudes | yes (vertex amplitudes are hand-defined) |
| **ER=EPR** | wormhole geometry corresponds to entanglement entropy | yes (AdS/CFT duality is an imposed hypothesis) |
| **SPUM** | VSPT virtual-face branch overlap forms the statistically continuous field | **no (intrinsic to the imperfection theorem)** |

The difference is this: **continuous spacetime is not "constructed"; it is the necessary projection produced when the observer's cognitive system, situated inside the VSPT overlap field, performs statistical smoothing.**

### A thought experiment

Suppose you are a cognitive system living inside ⟨P, ε⟩:

1. You cannot see each discrete node and edge's binary connection state directly — your perceptual resolution is finite.
2. You can only feel the superimposed density of the local VSPT field — it presents as a smooth density gradient.
3. Within that gradient you plan paths and measure distances — distance = the "topological step count" needed to overcome VSPT overlap along the density gradient.
4. **The "smooth space" you perceive is the iso-density surface of the VSPT field** — at your resolution its discreteness is unresolvable.

---

## 5. Where the predictions diverge from causal sets

| Prediction | Causal sets | SPUM |
|------------|-------------|------|
| Lorentz-symmetry violation | observable at the Planck scale | no background → Lorentz symmetry does not exist at L0 |
| dispersion-relation correction | E² = p² + m² + ξp³/E_Pl | none at the emergent continuum layer (coarse-graining has smoothed it) |
| spacetime foam | quantum fluctuations randomize optical path | VSPT virtual-relation density fluctuations → observable anisotropy |
| **falsifiable point** | gamma-ray-burst arrival delays | **the VSPT branch imprint in large-scale cosmic structure** |

SPUM's key falsifiable prediction is not a Planck-scale correction but the **statistical inhomogeneity of the virtual-relation density field ρ_total(x) at large scales** — it should show up as a non-random, scale-dependent anisotropy pattern.

---

## 6. The forced chain

```
imperfection theorem (N013) → every saturated node must have virtual-face gaps
    → virtual faces grow VSPT branches outward (VSPT-001)
    → virtual-relation density ρ(r) ∝ r⁻³
    → neighbouring nodes' VSPT branches must overlap
    → the overlap zone yields the superimposed density field VFOD(x)
    → statistical superposition of the VSPT fields of countless nodes → a smooth continuous field
    → the cognitive system perceives space inside this field
    → continuous spacetime = the L1 cognitive projection of superposed VSPT virtual relations
    → the coarse-graining operator is intrinsically defined by branch overlap
    → no imposed rule, no infinite regress
```

---

## 7. Attachments

| Concept | Graph node | Path |
|---------|-----------|------|
| VSPT virtual / real faces | VSPT-001 | N018 → VSPT-001 |
| fractal-constrained growth | N015 → N016 | level ratios locked by the topological constant 12 |
| geometry = statistical projection | N019 | N005 → N019 |
| density power law ρ ∝ r⁻³ | VSPT-001 | topological constraint on branch growth |
| space-crystallite saturation | N014 (refines N004) | crystallite definition |

---

> **Related files**
> - Outline §2: intrinsic properties of space particles (virtual-face definition)
> - `faq/README.md` — the FAQ index
> - `faq/phase-transition-trigger.md` — phase-transition trigger conditions
> - `faq/sphere-origin.md` — the origin of spherical geometry
