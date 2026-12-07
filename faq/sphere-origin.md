# Q003: where spherical geometry comes from

> **The question**: why is the space unit that gets propped up *spherical*? Spherical symmetry (SO(3)) is an extremely strong geometric presupposition. Before the relation network ε has propped up space, ε contains no information about distance or direction. Is the spherical form determined by the connection degree of ε, or prescribed by a hidden "least-action" topological potential? If the latter, that potential is itself a relation, must be made explicit, and produces bootstrapping.
>
> **One-line answer**: the sphere is not an extra geometric presupposition but **the only unbiased topological projection of equal-degree nodes under no directional constraint**. Saturated equal connection degrees come first; the spherical observational form comes after. Geometry is the appearance of topological connection, not a precondition for it. There is no hidden least-action topological potential.
>
> **Authoritative outline**: root [`SPUM_System_Outline.md`](../SPUM_System_Outline.md) §2 (intrinsic properties of space particles). Graph node: N019 (geometric structure is the statistical projection of edge connections).

---

## 1. Starting point: assume spherical symmetry is presupposed

Assume SO(3) symmetry is a pre-existing geometric property independent of the connection relations.

Then:
1. This "pre-existing geometry" is independent of ⟨P, ε⟩ — violating the axiom that relation is the only primitive.
2. To explain "why spherical rather than cubic or tetrahedral", an extra "least action" or "maximum entropy" principle must be introduced.
3. That principle is not itself a relation but an imposed meta-rule → bootstrapping (it must be made explicit, and making it explicit needs another principle → infinite regress).

**Conclusion: the sphere cannot be presupposed. It must follow necessarily from the single piece of information "connection degree exists".**

---

## 2. The derivation: from equal degree to spherical symmetry

### 2.1 Analysing the structure of a node P

A node P is the crystallization of a bundle of real edges converging:

- Every edge connecting to P carries **exactly equal topological weight**.
- No edge has priority (none is "heavier" than another).
- No directional distinction exists (no angular relations among edges, because angle has not yet emerged).

When a node of degree d exists, d edges extend outward. Being fully equivalent, **there is no reason for one edge's extension direction to differ from another's.**

### 2.2 Unbiased isotropic arrangement

With no external reference, no directional information and no edge priority, the outward extension of d edges takes the "uniform isotropic arrangement", because:

- any non-uniform arrangement implies a distinction: some direction differs from others;
- no relational information supports such a distinction;
- **the system's only unbiased state is isotropy.**

This is Laplace's principle of indifference in a topological relation field: absent bias information, equal probability (equal directional weight) is the only unbiased choice.

### 2.3 The sphere = the cognitive projection of an equidistant surface

As d approaches its saturated value κ, the locus surface traced by the endpoints of the uniform isotropic arrangement is — under the cognitive projection (L1) — equivalent to a sphere with SO(3) symmetry.

```
[L0] a node of degree d, its d edges extending uniformly and without bias
    → the equidistant surface traced by the endpoints appears spherical under [L1] cognitive projection
    → SO(3) symmetry is the apparent result of connection uniformity
    → not "there is a ball in space" but "uniform connection projects as a ball"
```

---

## 3. The necessary emergence of the kissing number 12

A necessary corollary of spherical symmetry is the **kissing number 12** in three-dimensional space:

1. Uniform isotropic extension → the equidistant surface is a sphere.
2. Optimal close packing of spheres: each sphere touches at most 12 others of equal size.
3. Touching = the achievement of an exclusory-confirmation event.
4. Therefore d_max ≥ 12 (a crystallite's degree lower bound is necessarily ≥ 12).

In the code, the degree→radius mapping of `step3_volume` is the mathematical expression of exactly this logic:

```
radius = κ / (κ + degree)
```

The larger the degree, the larger the sphere, the more neighbours it touches — which in turn bounds the maximum degree. This interlocking constraint spontaneously yields the regular icosahedral topology (12 vertices); no external force "sets" the kissing number.

---

## 4. There is no hidden topological potential

| Concept | Classical physics | SPUM |
|---------|-------------------|------|
| spherical shape | minimum surface energy | the projection of unbiased isotropic arrangement at equal degree |
| least action | an imposed variational principle | not needed — unbiased arrangement is already the unbiased path-integral form |
| potential function | defined by a Hamiltonian | not needed — topological pressure drives it directly |
| angle | a presupposed geometric property | derived after degree + uniform arrangement |

**"Uniform isotropic arrangement" is not least action — it is the only state available when there is no bias information.** No extra principle is needed to "choose" it.

---

## 5. The forced chain

```
node P is the convergence of d real edges (N004 → N005)
    → all edges have exactly equal topological weight
    → no information supports any directional distinction
    → the only unbiased state: uniform isotropic arrangement
    → the endpoint locus forms an equidistant surface
    → under [L1] cognitive projection the equidistant surface = a sphere, SO(3)
    → spherical close-packing constraint → kissing number 12 → regular icosahedron
    → larger degree → larger volume → the topological constant 12 emerges
    → no presupposed geometry, no hidden potential, no bootstrapping
```

---

## 6. Attachments

| Concept | Graph node | Path |
|---------|-----------|------|
| geometry = statistical projection | N019 | N005 → N019 |
| crystallite = saturated sphere | N014 (refines N004) | the saturated form of a space particle |
| σ = 2/⟨deg⟩ | GT-008 | global mean of how compressed the spheres are |
| kissing number 12 | N016 | topological constant 12 → regular icosahedron |
| degree→radius | the archived v1 frame kernels | code implementation (v1 archive) |

---

> **Related files**
> - Outline §2: intrinsic properties of space particles
> - Outline §6: definition of the crystallite
> - `faq/README.md` — the FAQ index
> - `faq/phase-transition-trigger.md` — phase-transition trigger conditions
