# SPUM × Confucian, Buddhist and Daoist Philosophy

> Reading the core classics of the Confucian, Buddhist and Daoist traditions through the lens of SPUM's relation-network ontology. This is not analogy-mongering: it is a proof, in precise graph-theoretic language, that the intuition of the ancients and the discrete mathematics of SPUM **describe the same universe**.
>
> **Core principle**: no concept outside a classic's own framework is introduced — every traditional term must be traced back to the ⟨P, ε⟩ root nodes R1–R9.
>
> **Navigation**: skill.md (source repository only) — 80 nodes | 归约计划.md (source repository only) — the full roadmap of 14 reduction units
>
> **Milestones**: M5 ✅ + M6 ✅ — 14 reduction units (Dao 3 / Buddhist 6 / Confucian 4 / modern 1), 80 nodes, 29 cross edges, four regions closed; plus PHIL-001~014 / EPH-001~006

---

## The mission: a formal case for Chinese philosophy

> **Position (2026-11-11)**: the core of Chinese thought is **relation-primacy** — existence is defined by relational position, not by the attributes of an entity. The evidence: three independent routes (Dao = ε / dependent origination and emptiness / benevolence as an edge-generating orientation) + five verifiable items (the five mourning grades / the six pairs in chapter two / the tetralemma of the Middle Treatise / character etymology / technical arts). Full text in [spum-eastern-philosophy.md §0](spum-eastern-philosophy.md). "Making the case" does not mean claiming Chinese thought is superior: the two ways of carving the world are incommensurable, and comparison is only possible at the meta level (the Φ criterion).

The core mission of this repository is not simply "explaining old books with science". It is a **rigorous mathematical argument**:

```
preserve the classical texts        as an unalterable textual base
       │
       ▼
re-dissect with the discrete-topology paradigm    every core concept anchored to a ⟨P, ε⟩ root node
       │
       ▼
complete in three layers            01-ontology-axioms (concept → graph definition)
       │                          02-scripture-commentary (chapter-by-chapter topological translation)
       │                          03-engineering-spec (standardized output)
       ▼
join the Confucian–Buddhist–Daoist topological network   four regions closed, 29 cross edges, 80 nodes cross-validating
       │
       ▼
complete proof                      Chinese philosophy possesses an independent, complete, modernizable substrate
       ———— argued on three axes: logic, system, and implementability ————
```

**Argument architecture**: a three-layer scheme, first implemented in the Dao De Jing subfolder and reusable as the template for every later classic —

| Layer | Directory | Function | Dao De Jing status |
|-------|-----------|----------|--------------------|
| L1 ontology axioms | `{classic}/01-ontology-axioms/` | reduce the classic's core concepts to precise ⟨P, ε⟩ graph definitions | ✅ `dao-de-jing/01-ontology-axioms/`, 3 files |
| L2 scripture commentary | `{classic}/02-scripture-commentary/` | chapter-by-chapter SPUM topological translation, every line anchored to an axiom | ✅ `dao-de-jing/02-scripture-commentary/`, 1 file + per-chapter set |
| L3 engineering spec | `{classic}/03-engineering-spec/` | standardized formal output — derivable, computable, cross-checkable | ✅ `dao-de-jing/03-engineering-spec/`, 1 file |

**Long-range intent**: the layered subfolder structure carries the later Confucian and Buddhist expansion. New subfolders (the Mencius and the other Confucian classics; the Sinicized sutras — Platform, Avatamsaka, Lotus) reuse this same rigorous three-layer scheme, so that the repository converges into a single **topological argument system for Chinese philosophy**.

---

## Directory layout

```
philosophy/
├── README.md                    # this file — master index
├── skill.md                     # the philosophy subnetwork research-paradigm skill (80 nodes)
├── 归约计划.md                  # roadmap of the 14 reduction units, dependencies, milestones
├── drafts/                      # raw notes and workspace for classics not yet reduced
│   └── README.md                #   draft status tracking
├── spum-dao-de-jing.md          #   Dao = ε (the edge set). 9 nodes
├── spum-zhuangzi.md             #   free roaming = σ degrees of freedom; equalizing things = [L1] co-origin; butterfly dream = [L1]/[L0] indistinguishable. 4 nodes
├── spum-liezi.md                #   the foolish old man = dv/dt ≤ const; the man who feared the sky = the σ field cannot collapse; the two children arguing about the sun = σ positional difference. 3 nodes
├── spum-shurangama-sutra.md     #   the four elements = four topological phases. 7 nodes
├── spum-heart-sutra.md          #   five aggregates = the S vector; no hindrance = S at the centre of H. 5 nodes
├── spum-diamond-sutra.md        #   [L1] projection ≠ [L0] noumenon; seeing the Tathagata = penetrating the projection. 4 nodes
├── spum-analects.md             #   benevolence = edge connectivity; rites = maintaining S ∈ H. 6 nodes
├── spum-doctrine-of-the-mean.md #   centrality = S at the centre of H; harmony = the global σ optimum. 5 nodes
├── spum-great-learning.md       #   investigating things = naked per-frame σ sampling; self → world = four-level nested convergence. 6 nodes
├── spum-the-secret.md           #   attraction = directed ∇σ coupling; resonance = ω matching; gratitude = S ∈ C_H. 4 nodes (**modern application example, [structural mapping]**)
├── spum-platform-sutra.md       #   no-thought / no-form / no-abiding / sudden awakening / seeing nature / concentration and insight / originally not a single thing. 7 nodes (three-layer subfolder)
├── spum-avatamsaka-sutra.md     #   one is all / no obstruction among phenomena / four dharma realms / Indra's net / ten profound gates / six characteristics. 6 nodes (three-layer subfolder)
├── spum-lotus-sutra.md          #   opening the provisional to reveal the real / three vehicles returning to one / one vehicle / skilful means / Buddha-knowledge / prophecy. 6 nodes (three-layer subfolder)
├── spum-mencius.md              #   human nature is good / four sprouts / flood-like qi / righteousness versus profit / people over ruler. 8 nodes (three-layer subfolder)
├── spum-eastern-philosophy.md   #   **the core of Chinese thought = relation-primacy (§0, the authoritative positioning)** + EPH-001~006
├── spum-western-philosophy.md   #   entity-primacy vs relation-primacy genealogy, PHIL-001~014
├── three-cognitive-layers.md    #   memorizing / understanding / awakening = cache / weights / configuration (COG-009; a theory of learning, not a classic reduction)
├── dao-de-jing/                 # **subfolder** — the Dao De Jing topological translation system (three-layer architecture)
│   ├── skill.md                 #   module dispatch entry (25 nodes)
│   ├── README.md                #   index + the mission statement of the argument chain
│   ├── node-index.md            #   submodule node index, joined to the top-level 80-node network
│   ├── migrate-record.md        #   migration ledger of the older documents
│   ├── 01-ontology-axioms/      #   SPUM ↔ Dao De Jing mapping theory
│   │   ├── spum-core-mapping.md #     10 core mapping anchors + three-layer translation rules
│   │   ├── spum-dao-gives-rise-to-all-things.md # Dao → one → two → three → ten thousand, full derivation (v1.1)
│   │   ├── spum-eternal-particles.md # the crystallite hierarchy as the geometric ladder of "three gives rise to ten thousand"
│   │   └── spum-key-concepts.md #     electron pairs / value systems / non-action / reversal is the movement of Dao / dv/dt
│   ├── 02-scripture-commentary/ #   topological reading of the original text
│   │   ├── spum-chapter-commentary.md # representative chapters + the six-step translation procedure
│   │   ├── three-chapters-synthesis-ch25-40-42.md # synthesis across chapters 25, 40, 42
│   │   └── chapters/            #   chapter-by-chapter translation (5 done, 76 scaffolded)
│   └── 03-engineering-spec/     #   unified rules for output, derivation and experiment
│       └── spum-translation-spec.md # two output forms + quality control
└── ...                          # all four traditions present
```

---

## Index by classic

### Daoist (3/3 complete)

| File | Central claim | Reduction path | Status |
|------|---------------|----------------|--------|
| [spum-dao-de-jing.md](spum-dao-de-jing.md) | Dao = ε (edge set); one-two-three = edge → node → binary state → three operations | Dao (edge ε) → one (node) → two (linked / not) → three (V⁺/V⁻/stable) → ten thousand things | ✅ M5 final review |
| [dao-de-jing/](dao-de-jing/) | **subfolder** — three-layer architecture: 25 nodes + 10 anchors + three-layer translation rules + chapter commentary + two output forms | see `dao-de-jing/skill.md` (source repository only) | v1.1 |
| [spum-zhuangzi.md](spum-zhuangzi.md) | free roaming = maximal σ freedom; equalizing things = all [L1] share one origin; Cook Ding carving the ox; the butterfly dream | roaming = S ∈ H° → equalizing = the R1 substrate → butterfly = [L1] not distinguishing [L0] | ✅ M2 |
| [spum-liezi.md](spum-liezi.md) | the foolish old man moving mountains = accumulation under dv/dt ≤ const; the man who feared the sky = the σ field cannot collapse; the two children arguing about the sun | old man = multi-frame dv/dt accumulation → fear = σ locked by Σ(6−deg) → argument = σ position gives the [L1] difference | ✅ M2 |

### Buddhist (6/6 complete)

| File | Central claim | Reduction path | Status |
|------|---------------|----------------|--------|
| [spum-shurangama-sutra.md](spum-shurangama-sutra.md) | four elements = four topological phases; neighbouring dust = a κ particle; form and emptiness are not two | elements combine → four phases of the κ network; neighbouring dust → the minimal space unit | ✅ M0 |
| [spum-heart-sutra.md](spum-heart-sutra.md) | five aggregates = the five components of S; no hindrance = S at the centre of H | aggregates → S → emptiness = no self-nature → no hindrance = S at the centre of H | ✅ M1 |
| [spum-diamond-sutra.md](spum-diamond-sutra.md) | [L1] projection ≠ [L0] noumenon; seeing all marks as no-mark is seeing the Tathagata | mark = [L1] → delusion = projection ≠ noumenon → seeing = penetrating the projection | ✅ M1 |
| [spum-platform-sutra.md](spum-platform-sutra.md) | no-thought = S ∈ C_H; no-form = not anchoring [L1]; sudden awakening = a single-frame σ phase transition; seeing nature = naked sampling of the self-referential edge | BUD-017~023 | ✅ M6 |
| [spum-avatamsaka-sutra.md](spum-avatamsaka-sutra.md) | one is all = the local contains the global; no obstruction among phenomena = full connectivity; Indra's net = recursive holography | BUD-024~029 | ✅ M6 |
| [spum-lotus-sutra.md](spum-lotus-sutra.md) | opening the provisional to reveal the real = [L1] → [L0]; three vehicles returning to one = multiple paths, one origin; one vehicle = the single truth of [L0] | BUD-030~035 | ✅ M6 |

### Confucian (4/4 complete)

| File | Central claim | Reduction path | Status |
|------|---------------|----------------|--------|
| [spum-analects.md](spum-analects.md) | benevolence = the optimal interval of edge connectivity; rites = the protocol that maintains S ∈ H | benevolence = deg(v) ∈ [d_min, d_max] → rites = constraining V⁺/V⁻ → reciprocity = σ coupling symmetry | ✅ M1 |
| [spum-doctrine-of-the-mean.md](spum-doctrine-of-the-mean.md) | centrality = S at the centre of H; harmony = the global σ optimum | centrality = C_H → harmony = network-wide S ∈ H → sincerity = inter-frame continuity | ✅ M1 |
| [spum-great-learning.md](spum-great-learning.md) | investigate things, extend knowledge, make the intent sincere, rectify the heart, cultivate the self, order the family, govern the state, pacify the world | investigating things = naked per-frame σ sampling → self to world = four-level nested subgraph convergence | ✅ M2 |
| [spum-mencius.md](spum-mencius.md) | human nature is good = S → C_H; four sprouts = four primitive topological drives; flood-like qi = a self-sustaining ∇σ flow | RU-018~025 | ✅ M6 |

### Modern (1/1, application example)

| File | Central claim | Reduction path | Status |
|------|---------------|----------------|--------|
| [spum-the-secret.md](spum-the-secret.md) | law of attraction = directed ∇σ coupling; same-frequency resonance = matching of the dominant σ oscillation; gratitude = the optimal S ∈ C_H broadcast | attraction = σ isomorphism → ∇σ → 0 → resonance = ω match → V⁺ sync → gratitude = pure signal at S ∈ C_H | ⚠️ modern application example ([structural mapping]); not a traditional classic, no claim of M2 closure |

### Classification layer (Eastern 6 + Western 14)

| File | Central claim | Range |
|------|---------------|-------|
| [spum-eastern-philosophy.md](spum-eastern-philosophy.md) | **the core of Chinese thought = relation-primacy** (§0, authoritative); six families: Daoist / Confucian / Buddhist / names-and-disputation / qi theory / Neo-Confucian | EPH-001~006 |
| [spum-western-philosophy.md](spum-western-philosophy.md) | entity-primacy vs relation-primacy genealogy; each node tagged [reversal] / [precursor] / [isomorphic] / [structural mapping] | PHIL-001~014 |

---

## Milestones

| Milestone | Description | Nodes | Status |
|-----------|-------------|-------|--------|
| **M0** | base substrate | 16 | ✅ |
| **M1** | all core classics reduced | 39 | ✅ |
| **M2** | auxiliary classics reduced | 52 | ✅ |
| **M3** | modern interpretations reduced | 56 | ✅ |
| **M4** | cross-region connections closed | 57 | ✅ |
| **M5** | roadmap final review | 57 | ✅ |
| **M6** | East–West classification expanded (+Platform/Avatamsaka/Lotus/Mencius; +PHIL/EPH classification layer) | 80 (four regions) + 20 (classification layer) | ✅ reviewed 2026-11-11 |

---

## Citation discipline

Every SPUM reading of a classic must:

1. **quote the original** as the starting point of the reduction;
2. give the **complete reduction path** — traditional concept → SPUM intermediate layer → R1–R9 root node;
3. end with a **[L0] correspondence table** mapping traditional concepts to graph/topological terms;
4. **not act as defence counsel** — where a classic cannot be reconciled with SPUM, say so plainly;
5. **separate intuition from derivation** — mark which items are the ancients' intuition landing exactly (e.g. "neighbouring dust" ≈ κ particle) and which are strict SPUM derivations.
