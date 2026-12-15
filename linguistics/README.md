# SPUM Linguistics

> A topological formalization of the cognitive signalling protocol. Every object of linguistics — phonetics, phonology, lexicon, semantics, syntax, pragmatics, language evolution, language–cognition coupling — is reduced to a graph-theoretic expression in terms of ⟨P, ε⟩ + σ_ling + signalling V⁺/V⁻.
>
> **Core stance**: language is not a "symbol system". It is **a coding protocol by which cognitive subgraphs establish a temporary σ isomorphism through physical V⁺/V⁻ signals**. Saussure's signifier/signified = edge and subgraph. Chomsky's universal grammar = the minimal topological constraint shared by cognitive subgraphs. Zhuangzi's "words cannot exhaust meaning" = the language-imperfection theorem (graph → sequence → graph necessarily loses information).
>
> **Navigation**: skill.md (source repository only) — 39 nodes

---

## Directory layout

```
linguistics/
├── README.md                    # this file — master index
├── skill.md                     # the linguistics subnetwork research-paradigm skill (39 nodes)
├── spum-language-network.md     # language as a formal cognitive signalling subgraph (4 nodes)
├── spum-phonetics-and-phonology.md # speech = physical V⁺/V⁻ pulse patterns; phonology = combinatorial constraints (3 nodes)
├── spum-lexicon-and-semantics.md   # word = signal→concept mapping edge; meaning = topological position (3 nodes)
├── spum-syntax-and-structure.md    # syntax = graph→sequence coding rules; recursion = self-referential V⁺ (3 nodes)
├── spum-pragmatics-and-communication.md # pragmatics = dependence on G_shared; speech act = social V⁺ (3 nodes)
├── spum-language-evolution.md   # change = σ_ling drift; grammaticalization = edge-role conversion (3 nodes)
├── spum-language-and-cognition.md   # Sapir–Whorf = economy constraint; translation = σ-isomorphism rebuild (3 nodes)
├── spum-morphology.md           # morpheme = minimal separable sub-cluster; inflection vs derivation (3 nodes)
├── spum-writing-and-script.md   # writing = channel re-encoding; glyph identity; decipherment as interface (3 nodes)
├── spum-prosody-and-suprasegmentals.md # suprasegmental = second-order modulation; tone vs intonation; rhythm clock (3 nodes)
├── spum-discourse-and-conversation.md # discourse = cross-frame G_shared maintenance; anchors; turn-taking (3 nodes)
├── spum-typology-and-word-order.md # word order = linearization strategy; κ_dir; E_lin (4 nodes)
├── spum-saussure.md             # classical reduction: sign = edge; value = position; langue = lower envelope (1 new node)
├── spum-chomsky.md              # classical reduction: UG / Merge / center-embedding wall (0 new nodes)
├── spum-grice.md                # classical reduction: implicature = the unsent edge (0 new nodes)
└── sim/writing.py               # E7/E8 verification engine: σ_write, ρ_iso, decipherment information gain
```

---

## File index

| File | Central claim | Nodes |
|------|---------------|-------|
| [spum-language-network.md](spum-language-network.md) | G_ling = the σ-isomorphism protocol between cognitive subgraphs; language V⁺/V⁻ = encoding emission / decoding rebuild; σ_ling = vocabulary size / semantic edge count; language-imperfection theorem = graph→sequence→graph always loses something | LING-001~004 |
| [spum-phonetics-and-phonology.md](spum-phonetics-and-phonology.md) | speech = physical V⁺/V⁻ pulse patterns; phoneme = the minimal discriminable discretization template; phonology = the set of legal combination constraints; IPA = a complete sampling grid of human speech | LING-005~007 |
| [spum-lexicon-and-semantics.md](spum-lexicon-and-semantics.md) | word = a mapping edge (signal pattern, concept subgraph); meaning = the topological position of a concept subgraph; semantic field = a heavily clustered community of concept nodes | LING-008~010 |
| [spum-syntax-and-structure.md](spum-syntax-and-structure.md) | syntax = the linearization rules from concept subgraph to signal sequence; word order = how edge direction surfaces; recursion = self-referential V⁺ embedding; UG = a shared minimal topological constraint | LING-011~013 |
| [spum-pragmatics-and-communication.md](spum-pragmatics-and-communication.md) | pragmatics = decoding's dependence on G_shared; speech act = a language V⁺ that modifies the social subgraph; cooperative principle = communication optimized for minimal deg expenditure | LING-014~016 |
| [spum-language-evolution.md](spum-language-evolution.md) | change = σ_ling drift across frames; grammaticalization = an irreversible conversion from lexical edge to grammatical edge; divergence = isolation → independent drift → passing the mutual-translatability threshold | LING-017~019 |
| [spum-language-and-cognition.md](spum-language-and-cognition.md) | weak Whorf = σ_ling acting as an economy constraint on inference paths; acquisition = accumulation of symbol-edge weight; critical period = σ_ling fixation; translation = always reachable, always imperfect | LING-020~022 |
| [spum-morphology.md](spum-morphology.md) | morpheme = the minimal separable sub-cluster of a concept subgraph (carriable / indecomposable / substitutable); inflection = re-labeling the same symbol edge vs derivation = adding an edge and birthing a node; (S,F) four cells = packing strategies, not evolutionary stages | LING-023~025 |
| [spum-writing-and-script.md](spum-writing-and-script.md) | writing = re-encoding language V⁺ from the acoustic channel to the photonic channel (decoupling → transmission chain replaces live G_shared); glyph = endpoint marker of a symbol edge, identity given by graph position; decipherment = interface problem, I=0 unsolvable | LING-026~028 |
| [spum-prosody-and-suprasegmentals.md](spum-prosody-and-suprasegmentals.md) | suprasegmental = second-order modulation over segmental events (shape parameters only); tone = endpoint marker changing word identity vs intonation = path weight changing decoding prior; rhythm = the sampling clock, cross-language difficulty = phase mismatch | LING-029~031 |
| [spum-discourse-and-conversation.md](spum-discourse-and-conversation.md) | discourse = cross-frame cumulative maintenance of G_shared, not "a bigger sentence"; three anchor operations (reference / ellipsis / connectives); turn-taking = emission-right scheduling on a single channel, ~200ms responses prove decoding is predictive | LING-032~034 |
| [spum-typology-and-word-order.md](spum-typology-and-word-order.md) | word order = linearization strategy; S-first cuts entry dangling ends (76.7% vs 9.5% bias); universals = soft search-space selection bias; κ_dir scalar; E_lin = precision/deg; DLM records a tendency only | LING-035~038 |
| [spum-saussure.md](spum-saussure.md) | sign = an exclusive-confirmation edge, not a compounded bundle; value = graph position (no synonyms, only near-coincident neighborhoods); langue = the lower envelope of parole-event residuals; arbitrariness = no topological necessity + historical path dependence | LING-039 |
| [spum-chomsky.md](spum-chomsky.md) | UG = corollary of N007/R4/LING-004/GT-009 (0 new nodes); center-embedding wall is a capacity bound (simultaneously open edges k), not crossing — K_max ≈ B−1 against Karlsson 2007; competence/performance = rule layer unbounded vs event layer bounded | — |
| [spum-grice.md](spum-grice.md) | implicature = the unsent edge (completed by the hearer along G_shared, never enters the graph) ⇒ cancelability needs no mechanism; bridging cost c(d) = 3−2/d ⇒ implicature economizes only when the completion path is unique; the four maxims = four readings of one net-gain criterion | — |

---

## The 39 nodes at a glance

| Node | Concept | One-line definition | File |
|------|---------|--------------------|------|
| LING-001 | G_ling | σ-isomorphism protocol over physical V⁺ signals between cognitive subgraphs | spum-language-network.md |
| LING-002 | language V⁺/V⁻ | encoding emission / decoding rebuild | spum-language-network.md |
| LING-003 | σ_ling | language density — vocabulary size / semantic edge count | spum-language-network.md |
| LING-004 | language imperfection | graph→sequence→graph always loses information | spum-language-network.md |
| LING-005 | speech | physical V⁺/V⁻ pulse patterns | spum-phonetics-and-phonology.md |
| LING-006 | phoneme | minimal discriminable discretization template | spum-phonetics-and-phonology.md |
| LING-007 | phonology | the set of legal combination edge constraints | spum-phonetics-and-phonology.md |
| LING-008 | word | a (signal, concept-subgraph) mapping edge | spum-lexicon-and-semantics.md |
| LING-009 | meaning | the topological position of a concept subgraph | spum-lexicon-and-semantics.md |
| LING-010 | semantic field | a heavily clustered community of concept nodes | spum-lexicon-and-semantics.md |
| LING-011 | syntax | graph→sequence linearization rules | spum-syntax-and-structure.md |
| LING-012 | phrase structure | the serialization boundary of a subgraph | spum-syntax-and-structure.md |
| LING-013 | recursion | self-referential V⁺ — depth bounded by deg | spum-syntax-and-structure.md |
| LING-014 | pragmatics | decoding's dependence on G_shared | spum-pragmatics-and-communication.md |
| LING-015 | speech act | a language V⁺ = an operation on social edges | spum-pragmatics-and-communication.md |
| LING-016 | cooperative principle | communication optimized for minimal deg expenditure | spum-pragmatics-and-communication.md |
| LING-017 | language change | σ_ling drift across frames | spum-language-evolution.md |
| LING-018 | grammaticalization | lexical edge → grammatical edge, irreversible | spum-language-evolution.md |
| LING-019 | language divergence | isolation → independent drift → a new language | spum-language-evolution.md |
| LING-020 | language–cognition coupling | σ_ling as an economy constraint on inference paths | spum-language-and-cognition.md |
| LING-021 | language acquisition | accumulation of symbol-edge weight | spum-language-and-cognition.md |
| LING-022 | translation limit | always reachable, always imperfect | spum-language-and-cognition.md |
| LING-023 | morpheme | minimal separable sub-cluster of a concept subgraph — carriable / indecomposable / substitutable | spum-morphology.md |
| LING-024 | inflection & derivation | inflection = re-labeling one edge (node set unchanged); derivation = add an edge, birth a node (metal, additive direction) → word class | spum-morphology.md |
| LING-025 | synthesis & fusion | S = sub-clusters carried per word; F = inseparability of sub-cluster boundaries on the signal; (S,F) four cells = packing strategies, not stages | spum-morphology.md |
| LING-026 | writing / writing system | re-encoding language V⁺ from acoustic to photonic channel; send/receive decoupling → transmission chain replaces G_shared; dual effect β↓α↑ | spum-writing-and-script.md |
| LING-027 | glyph identity | glyph = endpoint marker of a symbol edge; identity from graph position (deg / co-occurrence / slot / diachronic contacts) | spum-writing-and-script.md |
| LING-028 | transmission chain & decipherment | broken chain → symbol degrades to [L0] trace; decipherment = rebuilding σ-isomorphism across chains via three interfaces; I=0 unsolvable | spum-writing-and-script.md |
| LING-029 | suprasegmental & second-order modulation | second-order modulation over segmental sequences: shape parameters only (F0 / duration / amplitude); an edge-weight function, not a node marker | spum-prosody-and-suprasegmentals.md |
| LING-030 | intonation & decoding prior | intonation = prior re-weighting of the decoding path, cutting average decode deg; emotion = attribution by-product of prior shift | spum-prosody-and-suprasegmentals.md |
| LING-031 | rhythm & time frames | rhythm = frame-interval regularity of V⁺ events; the decoding sampling clock; cross-language difficulty = phase mismatch φ_mis | spum-prosody-and-suprasegmentals.md |
| LING-032 | discourse | cross-frame cumulative maintenance of G_shared — criterion is the shared-account balance, not cohesion density | spum-discourse-and-conversation.md |
| LING-033 | cohesion & anchor edges | three anchor operations: reference (reuse node + referring edge) / ellipsis (dangling end as slot) / connectives (meta-edges) | spum-discourse-and-conversation.md |
| LING-034 | turn-taking & emission right | turn = alternation of V⁺ emission right under a single-channel constraint; TRP = convergence point of multi-channel cues; silence = a vacant slot | spum-discourse-and-conversation.md |
| LING-035 | linearization strategy | SVO/SOV/VSO = three pivot-placement strategies; S-first cuts entry dangling ends (76.7% vs 9.5% bias) | spum-typology-and-word-order.md |
| LING-036 | word-order universals & topology | implicational universals = search-space selection bias under one topological constraint — soft, with counterexamples; samples are family-non-independent | spum-typology-and-word-order.md |
| LING-037 | typological scalar | κ_dir = same-direction dependent edges / total dependent edges; turns the head-initial/final binary into a continuous reading | spum-typology-and-word-order.md |
| LING-038 | linearization efficiency | E_lin = reconstruction precision / deg cost; DLM = its empirical shadow, a tendency only (37 languages shorter than random, longer than optimal) | spum-typology-and-word-order.md |
| LING-039 | speech event (parole) | one language V⁺ emission = one linearization + rebuild; bounded by slot capacity |V|−1; langue = lower envelope of event residuals, not the average | spum-saussure.md |

---

## R1–R9 mapping for linguistics

| No. | Root node | Linguistic mapping |
|-----|-----------|--------------------|
| R1 | ⟨P, ε⟩ | G_ling — the cognitive signalling protocol |
| R2 | V⁺/V⁻ | speaking = encoding emission / understanding = decoding rebuild |
| R3 | discrete frame τ | frame-by-frame drift of language change |
| R4 | dv/dt ≤ const | the nesting-depth ceiling of a single sentence |
| R5 | imperfection theorem | graph→sequence→graph always loses information |
| R6 | S vector | language health — σ_ling / lexical edges / phonological edges |
| R7 | health polyhedron H | H_ling — the safe range of change |
| R8 | ΔS | ΔS_ling — σ_ling drift within a frame |
| R9 | σ | σ_ling — precision / richness |

---

## Cross-module links

| Module | Relation |
|--------|----------|
| Sociology | speech act = social V⁺; high/low context = how information is split between G_shared and the signal |
| Confucian–Buddhist–Daoist philosophy | Zhuangzi's "words cannot exhaust meaning" = language imperfection; Laozi's "the name that can be named is not the constant name" = the arbitrariness of σ discretization |
| Mathematics | the V⁺/V⁻ signal substrate; grammar = formal combinatorial constraints |
| Economics | language = commodified transmission of information V⁺ |

---

## Milestones

| Version | Date | Content |
|---------|------|---------|
| v1.0 | 2026-06-16 | 22 nodes across seven subdomains: language network, phonetics/phonology, lexicon/semantics, syntax/structure, pragmatics/communication, evolution, cognition |
| v1.0.2 | 2026-12-10 | 25 nodes — new subdomain Writing & Script (LING-026~028): writing dual-effect theorem (β↓ α↑), glyph identity = symbol-graph position, decipherment = interface problem |
| v1.0.3 | 2026-12-10 | 28 nodes — new subdomain Morphology (LING-023~025): morpheme criteria, inflection vs derivation, (S,F) packing cells; `sim/writing.py` lands, selftest E1~E8 (11/11 green) |
| v1.0.4 | 2026-12-10 | 38 nodes — Phase 2B/2C closed: Prosody & Suprasegmentals (029~031), Discourse & Conversation (032~034), Typology & Word Order (035~038). The v1.2 word-order σ-efficiency promise is fulfilled here |
| v1.0.5 | 2026-12-10 | 39 nodes — Phase 3 classical reduction #1, Saussure: sign = edge, value = position, langue = lower envelope of parole residuals (new LING-039 + E9 measurement); four ❌ exclusions |
| v1.0.6 | 2026-12-10 | 39 nodes — Chomsky (0 new nodes = full coverage): the center-embedding wall computed via E10 — crossing readings constantly 0, the cost is simultaneously open edges k ⇒ capacity (LING-039), not DLM (LING-038); K_max ≈ B−1 against Karlsson 2007; selftest 13/13 green |
| v1.0.7 | 2026-12-10 | 39 nodes — Grice (0 new nodes; LING-016 already registered): implicature = the unsent edge ⇒ cancelability needs no mechanism; E11: bridging cost c(d)=3−2/d ⇒ implicature economizes only when the completion path is unique; selftest 14/14 green |
| v1.1 | planned | cross-region edges to Confucian–Buddhist–Daoist philosophy / sociology / economics |
| v1.2 | ✅ 2026-12-10 | typology — σ-efficiency comparison of SVO / SOV / VSO ordering strategies (fulfilled by v1.0.4 `spum-typology-and-word-order.md`: κ_dir / E_lin / DLM tendency) |
| v2.0 | planned | computational linguistics / NLP restated in SPUM terms |

---

## Citation discipline

- **Internal**: `LING-001` or `[LING-001]`.
- **Cross-module**: `SOC-001` → `LING-015` (social V⁺ → speech act).
- **Root nodes**: `R1, R2, R5, R9` (R1–R9 are globally shared roots).
- **Signalling classical theory**: mark it `[classical]` and state "the following is the [L1] cognitive-projection layer — see §X for the substrate".
