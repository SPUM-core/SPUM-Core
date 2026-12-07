# SPUM Programming Science

> A topological formalization of the σ-isomorphism protocol by which a program subgraph is built on a hardware subgraph. Every object of programming — program network, data structures, control flow, functions and types, concurrency and state, algorithmic complexity, software evolution, large models and AI, multi-end architecture and AI ops, testing and formal verification — is reduced to a graph-theoretic expression in terms of ⟨P, ε⟩ + σ_prog + programming V⁺/V⁻.
>
> **Core stance**: programming is not "commanding a machine with symbols" — it is a **second-order σ-isomorphism protocol over a subgraph of the ⟨P, ε⟩ universe (the hardware)**. Code = an artificial concept subgraph; a process = an instance of that subgraph rebuilt as a σ-isomorphic copy on physical hardware; a programming language = the rebuild protocol. The bug-imperfection theorem is the programming edition of the language-imperfection theorem: graph (design) → sequence (instructions) → graph (runtime state) necessarily loses information, and concurrency adds topological non-alignment.
>
> **Dual purpose**: this module does both "concept reduction" (programming concepts → SPUM graph theory) and "AI-programming insight" (SPUM intuition → programming practice). Reduction is only the means — **unifying programming with the substrate of the universe in order to improve an AI's understanding of code and its ability to write it** is the end. When an AI writes a loop, picks a data structure, chases a concurrency bug or refactors, it can call on the topology of the SPUM universe as a cognitive anchor.
>
> **Navigation**: skill.md (source repository only) — 67 nodes + AI-programming application scenarios | [programming-quick-reference.md](programming-quick-reference.md) — single-shot cheat card | 迭代协议.md (source repository only) — the iteration interface (writing experience back)

---

## Directory layout

```
computer-science/
├── README.md                    # this file — master index
├── skill.md                     # programming-science research-paradigm skill (node count derived from the registry, currently 67)
├── 迭代协议.md                   # iteration interface — experience write-back template + five-step pipeline + acceptance criteria
├── spum-program-network.md      # program subgraph, programming V⁺/V⁻, σ_prog, imperfection theorem (4 nodes)
├── spum-data-structures.md      # variable = σ anchor, data structure = subgraph topology pattern, reference = pointer edge (3 nodes)
├── spum-control-flow.md         # sequence = frame sequence, branch = subgraph selection, loop = self-referential V⁺ (3 nodes)
├── spum-functions-and-types.md  # function = subgraph template, abstraction = σ compression, type = σ-isomorphism constraint (3 nodes)
├── spum-concurrency-and-state.md# concurrency = parallel frames, sync = frame alignment, deadlock = σ-cycle lock (3 nodes)
├── spum-algorithmic-complexity.md # time = frame count, space = σ occupancy, recursion = nested self-reference (3 nodes)
├── spum-software-evolution.md   # architecture = subgraph layering, modularity = closed subgraph, bug = σ drift (3 nodes)
├── spum-blockchain.md           # hash chain = σ compression chain, consensus = σ-isomorphism alignment, contract = on-chain σ contract (3 nodes)
├── spum-llm-and-ai.md           # LLM = compressed cognitive subgraph, pretraining = σ accumulation, LoRA = low-rank σ perturbation, prompt = σ anchor injection (4 nodes)
├── spum-multi-end-architecture-and-ai-ops.md # multi-end subgraphs = contract σ boundary, single config source, AI cognitive OS, doc size ceiling, experience deposition (8 nodes)
├── spum-testing-and-formal-verification.md # test = per-frame σ invariant check, assertion = σ constraint clause, mock = subgraph simulation, coverage = σ coverage density, formal verification = global σ-isomorphism proof (8 nodes)
├── spum-hardware-reduction.md   # G_hardware, CPU frame engine, storage σ layering, bus and interrupts, ISA, multicore MESI, hardware imperfection, physical limits (12 nodes)
├── spum-agent-engineering.md    # memory layering = cognitive σ gradient, internalized evaluation edges = trust structure of the evolution loop, context anchoring (3 nodes)
└── spum-model-topology-and-sparse-architecture.md # sparse activation = decoupling σ total from σ reach, hybrid state space, quantization = resolution downgrade, inference-time frame reuse, language runtime, benchmark saturation (6 nodes)
```

---

## File index

| File | Central claim | Nodes |
|------|---------------|-------|
| [spum-program-network.md](spum-program-network.md) | G_prog = the σ-isomorphism protocol by which an artificial cognitive subgraph is rebuilt on hardware; programming V⁺/V⁻ = assignment / state update; σ_prog = instruction and control-flow edge density; the imperfection theorem = bugs are topologically inevitable | PROG-001~004 |
| [spum-data-structures.md](spum-data-structures.md) | variable = σ anchor; data structure = subgraph topology pattern (stack = chain / tree = acyclic layers / graph = arbitrary); reference = pointer σ-coupling edge | PROG-005~007 |
| [spum-control-flow.md](spum-control-flow.md) | sequence = frame sequence; branch = subgraph selection driven by ∇σ; loop = self-referential V⁺ bounded by dv/dt ≤ const | PROG-008~010 |
| [spum-functions-and-types.md](spum-functions-and-types.md) | function = subgraph template; abstraction = σ compression; type system = the set of σ-isomorphism constraints | PROG-011~013 |
| [spum-concurrency-and-state.md](spum-concurrency-and-state.md) | concurrency = parallel frames; synchronization = frame alignment (a mutex forcibly σ-couples); deadlock = σ-cycle lock (metal-phase excess) | PROG-014~016 |
| [spum-algorithmic-complexity.md](spum-algorithmic-complexity.md) | time complexity = frame counting (O(log n) = logarithmic shell peeling by V⁻); space complexity = σ occupancy; recursion = nested self-referential V⁺ bounded by deg | PROG-017~019 |
| [spum-software-evolution.md](spum-software-evolution.md) | architecture = subgraph layering (high cohesion, low coupling = a σ distribution); modularity = closed subgraph (the 12-crystallite principle, engineered); bug = σ drift | PROG-020~022 |
| [spum-blockchain.md](spum-blockchain.md) | hash chain = a deterministic one-way σ compression chain; consensus = multi-node σ-isomorphism alignment; smart contract = an on-chain σ-contract subgraph template | PROG-023~025 |
| [spum-llm-and-ai.md](spum-llm-and-ai.md) | LLM = a σ-accumulated compression instance of pretraining corpora; pretraining = per-frame σ accumulation; LoRA = low-rank σ perturbation (an r-dimensional subspace); vocabulary pruning = aggressive σ node compression (physical boundary 3–4×); overfitting = ΔS pushed outside H_model; system prompt = σ anchor injection at inference time | PROG-026~029 |
| [spum-multi-end-architecture-and-ai-ops.md](spum-multi-end-architecture-and-ai-ops.md) | multi-end subgraphs (backend / frontend / APK) joined at contract σ boundaries; single config source + generator = a σ projection transform; AI cognitive OS = frame protocol; doc size ceiling = a σ density constraint; experience deposition = cross-frame σ accumulation; GPU-accelerated multi-agent parallelism = parallel frames | **PROG-030~037** |
| [spum-testing-and-formal-verification.md](spum-testing-and-formal-verification.md) | test = per-frame σ invariant check (one case = one test frame); assertion = a σ constraint clause; mock = subgraph simulation preserving the σ edge interface; coverage = σ coverage density (≠ correctness); formal verification = a global σ-isomorphism proof; property / fuzz / contract testing = invariant sampling and two-sided σ-boundary checks | **PROG-038~045** |
| [spum-hardware-reduction.md](spum-hardware-reduction.md) | G_hardware = the L0 hardware layer; CPU as frame engine; storage σ layering; bus and interrupts; ISA; multicore MESI; the hardware imperfection theorem; clock wall / Landauer / tunnelling / rate limit / the origin of heat | **PROG-046~057** |
| [spum-agent-engineering.md](spum-agent-engineering.md) | memory layering = a cognitive-side σ gradient (institutional / working / summary / persistent, dual path, deliberate forgetting); internalized evaluation edges = the trust structure of the evolution loop (external → teaching to the test; internal → closed loop); context anchoring = σ reach vs anchor reachability | **PROG-058~060** |
| [spum-model-topology-and-sparse-architecture.md](spum-model-topology-and-sparse-architecture.md) | sparse activation = decoupling σ total from σ reach; hybrid state space = constant occupancy with lossy recall; quantization = σ edge-weight resolution downgrade; inference-time frame reuse (prefix cache / speculative decoding / MTP); language-runtime evolution; benchmark saturation | **PROG-061~066** |

---

## Nodes at a glance (67 currently registered)

| Node | Concept | One-line definition | File |
|------|---------|--------------------|------|
| PROG-001 | G_prog | the program subgraph — the protocol by which an artificial cognitive subgraph is rebuilt σ-isomorphically on hardware | spum-program-network.md |
| PROG-002 | programming V⁺/V⁻ | assignment = state edge-weight update; object creation = V⁺; GC = V⁻ | spum-program-network.md |
| PROG-003 | σ_prog | program density = instruction count / control-flow edge count | spum-program-network.md |
| PROG-004 | programming imperfection theorem | bugs are unavoidable — graph→sequence→graph plus non-alignable concurrency topology | spum-program-network.md |
| PROG-005 | variable | a σ anchor — a stable-state weight node | spum-data-structures.md |
| PROG-006 | data structure | a subgraph topology pattern (stack = chain / tree = acyclic layers / graph = arbitrary) | spum-data-structures.md |
| PROG-007 | reference / pointer | a σ-coupling edge — indirect connection across subgraphs | spum-data-structures.md |
| PROG-008 | sequential execution | a frame sequence — advancing frame by frame, no interpolation | spum-control-flow.md |
| PROG-009 | conditional branch | subgraph selection — ∇σ drives the path switch | spum-control-flow.md |
| PROG-010 | loop | self-referential V⁺ bounded by dv/dt ≤ const | spum-control-flow.md |
| PROG-011 | function | a subgraph template — a reusable σ-isomorphism pattern | spum-functions-and-types.md |
| PROG-012 | abstraction | σ compression — an equivalent representation with lower edge density | spum-functions-and-types.md |
| PROG-013 | type system | the set of σ-isomorphism constraints — the legal combination rules | spum-functions-and-types.md |
| PROG-014 | concurrency | parallel frames — several independent frame sequences | spum-concurrency-and-state.md |
| PROG-015 | synchronization | frame alignment — a mutex forcibly σ-couples | spum-concurrency-and-state.md |
| PROG-016 | deadlock | σ-cycle lock — the engineered form of metal-phase excess | spum-concurrency-and-state.md |
| PROG-017 | time complexity | frame counting — O(log n) = logarithmic shell peeling by V⁻ | spum-algorithmic-complexity.md |
| PROG-018 | space complexity | σ occupancy — the subgraph density a program needs to run | spum-algorithmic-complexity.md |
| PROG-019 | recursion | nested self-referential V⁺ bounded by deg | spum-algorithmic-complexity.md |
| PROG-020 | software architecture | subgraph layering — high cohesion / low coupling as a σ distribution strategy | spum-software-evolution.md |
| PROG-021 | modularity | closed subgraph — the 12-crystallite principle engineered | spum-software-evolution.md |
| PROG-022 | bug | σ drift — the engineered manifestation of the imperfection theorem | spum-software-evolution.md |
| PROG-023 | blockchain | hash chain — a deterministic one-way σ compression chain | spum-blockchain.md |
| PROG-024 | consensus and decentralization | a distributed ledger = cross-node σ-isomorphism alignment | spum-blockchain.md |
| PROG-025 | smart contract and token | an on-chain σ-contract subgraph template | spum-blockchain.md |
| PROG-026 | large model (LLM) | a σ-accumulated compression instance of pretraining corpora — the weight matrix is a compressed G_cognition subgraph | spum-llm-and-ai.md |
| PROG-027 | pretraining | per-frame σ accumulation over T frames of corpus — weights converge to a stable σ density | spum-llm-and-ai.md |
| PROG-028 | fine-tuning | σ perturbation of G_params — LoRA = sparse low-rank perturbation; vocabulary pruning = aggressive σ node compression; overfitting = ΔS pushed outside H_model | spum-llm-and-ai.md |
| PROG-029 | inference and prompting | inference = per-frame σ rebuild; system prompt = σ anchor injection; chat template = a σ segmentation boundary | spum-llm-and-ai.md |
| PROG-030 | multi-end subgraph architecture | backend / frontend / APK as three closed subgraphs joined by contract σ boundaries; each deploys and rolls back independently | spum-multi-end-architecture-and-ai-ops.md |
| PROG-031 | API contract freeze | additive only; version negotiation via X-Client-Version / X-API-Version; removal only after a deprecation window | spum-multi-end-architecture-and-ai-ops.md |
| PROG-032 | single config source | ports.toml / version.toml + generate.py = a σ projection transform; separation of duties = projection never crosses a subgraph boundary | spum-multi-end-architecture-and-ai-ops.md |
| PROG-033 | runtime address delivery | APK and frontend never burn in a server IP; they request the σ boundary parameters at startup | spum-multi-end-architecture-and-ai-ops.md |
| PROG-034 | AI cognitive OS | a six-step frame protocol in AGENT.md; a layered network of skills; the anti-pattern blacklist as a V⁻ constraint set | spum-multi-end-architecture-and-ai-ops.md |
| PROG-035 | ops-doc size ceiling | L = base + k·log₂(N+1); 120% triggers a ΔS compression refactor; check_docs_size.py enforces it | spum-multi-end-architecture-and-ai-ops.md |
| PROG-036 | AI experience deposition | step 6 of the frame protocol mandates deposition; log → MEMORY.md → anti-pattern blacklist; cross-frame σ accumulation | spum-multi-end-architecture-and-ai-ops.md |
| PROG-037 | GPU-accelerated parallel AI ops | skill subgraphs → multiple agents → parallel evolution across GPU cores; cross-references = inter-frame sync σ edges; the 4–8 agent sweet spot | spum-multi-end-architecture-and-ai-ops.md |
| PROG-038 | unit-test framework | a per-frame σ invariant checker — a test case is a test frame (construct → execute → assert) | spum-testing-and-formal-verification.md |
| PROG-039 | assertion semantics | a σ constraint clause — a decidable predicate over the current frame's σ state | spum-testing-and-formal-verification.md |
| PROG-040 | mock | subgraph simulation — a minimal closed subgraph replaces the dependency, keeping the σ edge interface | spum-testing-and-formal-verification.md |
| PROG-041 | coverage | σ coverage density = \|E_visited\|/\|E_total\| — an observed ratio, not correctness | spum-testing-and-formal-verification.md |
| PROG-042 | formal verification | a global σ-isomorphism proof — ∀ reachable frames satisfy invariant I | spum-testing-and-formal-verification.md |
| PROG-043 | property testing | random frame sampling of σ invariants — counterexample minimization = σ compression | spum-testing-and-formal-verification.md |
| PROG-044 | fuzz testing | out-of-bounds frame injection — probing σ-coupling breakage and dangling-end bursts | spum-testing-and-formal-verification.md |
| PROG-045 | contract testing | two-sided σ boundary check — each side verifies independently; one side passing is an unclosed loop | spum-testing-and-formal-verification.md |
| PROG-046 | hardware subgraph G_hardware | physical components = nodes, buses/traces = edges — the L0 hardware layer of the G_prog three-layer stack | spum-hardware-reduction.md |
| PROG-047 | CPU clock frame engine | the clock is the frame tick τ, an instruction cycle is a frame; the clock ceiling is the physical lock on per-frame relation change | spum-hardware-reduction.md |
| PROG-048 | storage hierarchy | registers / L1 / L2 / RAM / disk = a σ gradient of decreasing deg; a cache hit = neighbour sampling | spum-hardware-reduction.md |
| PROG-049 | bus and interrupt | the bus is shared-edge bandwidth contention; an interrupt is an asynchronous V⁻ forced into the current frame | spum-hardware-reduction.md |
| PROG-050 | instruction set architecture | instructions = a frozen set of atomic V⁺/V⁻ operators; CISC/RISC = operator granularity choice | spum-hardware-reduction.md |
| PROG-051 | multicore parallelism | a hardware instance of parallel frames; MESI = a cache-coherence σ-isomorphism protocol | spum-hardware-reduction.md |
| PROG-052 | hardware imperfection theorem | skew / metastability / power wall = the physical form of R5 | spum-hardware-reduction.md |
| PROG-053 | clock wall and the speed of light | τ_min = 4κ/c — the physical lower bound of the frame tick | spum-hardware-reduction.md |
| PROG-054 | Landauer limit | V⁻ erasure = kT·ln2 of entropy per bit; the power wall = the V⁻ event rate hitting the heat-dissipation edge | spum-hardware-reduction.md |
| PROG-055 | quantum tunnelling limit | gate oxide below κ: A2 exclusive occupation fails — the axiomatic endpoint of Moore's law | spum-hardware-reduction.md |
| PROG-056 | computation rate limit | event rate ≤ min(T0 frame rate, N008 energy budget) — two axiomatic sources | spum-hardware-reduction.md |
| PROG-057 | computation heat = node-conflict dissipation | heat originates in failed A2 exclusive contention; the Landauer account is the settlement floor | spum-hardware-reduction.md |
| PROG-058 | agent memory layering and forgetting | a cognitive-side σ-layered anchor pool (institutional / working / summary / persistent) + dual path + deliberate forgetting; poisoning = cross-session σ drift | spum-agent-engineering.md |
| PROG-059 | internalized evaluation edges | evaluation edges hung outside turn an anchor into a target (teaching to the test); endogenized evaluation advances along internal constraints; integrate rather than rank | spum-agent-engineering.md |
| PROG-060 | context anchor reachability | σ reach = existence vs anchor = usability; anchor rate = \|traceable tokens\|/\|read tokens\| | spum-agent-engineering.md |
| PROG-061 | sparse activation and σ reach | σ total \|P\| decoupled from σ reach \|ε_act\|; the router = intra-model subgraph selection; shared experts = a constant-deg base | spum-model-topology-and-sparse-architecture.md |
| PROG-062 | hybrid state-space architecture | recurrent layers (constant O(1) occupancy) + a few attention layers; O(1) occupancy ≠ O(1) recall | spum-model-topology-and-sparse-architecture.md |
| PROG-063 | quantization = σ edge-weight resolution downgrade | INT4/FP8 = fewer levels, topology unchanged; topology-preserving ≪ topology-breaking lossy compression | spum-model-topology-and-sparse-architecture.md |
| PROG-064 | inference-time frame reuse and batched advancement | prefix cache = σ anchor reuse; speculative decoding = batch creation + batch validation of candidate frames; MTP = many anchors per frame | spum-model-topology-and-sparse-architecture.md |
| PROG-065 | language-runtime evolution | never type = compile-time admission that "this path yields no value"; dependency cooling = a timing gate before a σ edge is established | spum-model-topology-and-sparse-architecture.md |
| PROG-066 | benchmark saturation and loss of discriminative power | the benchmark subgraph is covered by pretrained σ → the reading degenerates into memory replay; at saturation discriminative power is zero | spum-model-topology-and-sparse-architecture.md |
| PROG-067 | search-space constraints for reverse engineering | computing f:A→B must cost O(size(B)); search simple before complex (O(n) transform chain → hash → AES); minimal-implementation principle | skill.md §3.16 (ITER-043), source repository only |

---

## R1–R9 mapping for programming

> **R1–R9 are defined only in the source edition** (`.trae/rules/spum-root-nodes.md`). The "programming mapping" column below is this module's application mapping.

| No. | Root node | Programming mapping |
|-----|-----------|---------------------|
| R1 | ⟨P, ε⟩ | G_prog — the program subgraph: code nodes + control-flow edges + data-dependency edges; G_prog ⊂ G_cognition ⊂ ⟨P, ε⟩ |
| R2 | V⁺/V⁻ | assignment = state edge-weight update; function call = subgraph isomorphism; object creation = V⁺; GC = V⁻ |
| R3 | discrete frame τ | CPU instruction cycle / execution step — advancing frame by frame, no interpolation (pipelining = parallel frames) |
| R4 | dv/dt ≤ const | the per-instruction relation-change ceiling; stack-depth limit; recursion-depth ceiling |
| R5 | imperfection theorem | bugs are unavoidable: graph (design) → sequence (instructions) → graph (runtime), plus non-alignable concurrency topology |
| R6 | S vector | program health vector — σ_prog distribution / control-flow stability / memory health / dependency-graph health |
| R7 | health polyhedron H | H_prog — the admissible range of bug rate / resource use / response time |
| R8 | ΔS | refactoring and optimization = ΔS, pushing the program back inside H |
| R9 | σ | σ_prog = instruction count / control-flow edge count — a measure of program density |

---

## Cross-module links

| Module | Relation |
|--------|----------|
| Linguistics | programming = an artificial-language → machine-cognition protocol; syntax is the same graph→sequence rule; recursion shares the self-referential V⁺ (LING-013 ↔ PROG-019) |
| Mathematics | V⁺/V⁻ primitives (MATH-003); MATH-010 dS/dC<0 = the complexity–stability paradox; category-theory functor = API mapping (MATH-016) |
| Graph theory | GT-001 connection precedes attribute, GT-003 frame snapshot, GT-005 dangling-end density δ, the FrameGraph implementation (GT-017) |
| Sociology | open-source communities = G_social × G_prog; SOC-022 technological change; version control = a multi-frame rollback protocol |
| Physics | the hardware subgraph is a physical ⟨P,ε⟩ realization; semiconductors = κ-network topology engineering; energy = V⁺/V⁻ frequency |
| Five phases | water = data-flow pipes; wood = closed module skeleton; earth = memory and cache pools; metal = GC and resource reclamation; fire = load gradient |

---

## Milestones

| Version | Date | Content |
|---------|------|---------|
| v1.0 | 2026-09-18 | 25 nodes across eight subdomains: program network, data structures, control flow, functions and types, concurrency and state, algorithmic complexity, software evolution, blockchain |
| v1.1 | 2026-09-23 | cross-region edges to linguistics / mathematics / graph theory |
| **v1.2** | **2026-09-27** | **iteration write-back (ITER-001~013) — from building the Qingnang app and modelling pulse diagnosis** |
| **v1.3** | **2026-09-29** | **LLM and AI subdomain created: PROG-026~029 (LLM / pretraining / fine-tuning / inference) + ITER-014~017 (four LoRA dimensions: vocabulary-pruning boundary, the physical bound on LoRA rank, overfitting as a σ signal, a pragmatic system-prompt scheme)** |
| **v1.4** | **2026-10-16** | **multi-end architecture and AI ops subdomain: PROG-030~037 + ITER-018~025 (from the qingnang-app-core migration: systemd WorkingDirectory, nginx .bak, asymmetric chat_stream, generate.py duty separation, hardcoded server IP, doc bloat, hallucinated scripts/, missing logs)** |
| **v1.5** | **2026-10-21** | **testing and formal verification subdomain: PROG-038~045, with the domain boundaries against PROG-004/013/022 drawn in advance; PROG-026~037 also registered into the network graph + ITER-021** |
| **v1.6** | **2026-10-25** | **iteration write-back (ITER-022~024) — the final ruling of the EXP-SPN-001 three-round drift experiment (540-turn long-dialogue control) plus user adjudication: sensitivity layering of worldview injection (spec layer ≠ worldview; a 7B model carries the spec layer, only 70B may undergo qualitative change; deep fine-tuning = two incommensurable σ topologies fighting over the weights → collapse); worldview as post-closure emergence rather than concept accumulation (correcting the "derivation tree" phrasing: a one-sentence axiom is an isolated node, meaning is confirmed by network-wide edges); closed-loop checking > open-loop injection (signal A9); three pitfalls of reading design. PROG-026/028/029/039 refined; new §4 added to spum-llm-and-ai.md** |
| **v1.7** | **2026-11-22** | **frontier reduction (ITER-025~031) — 2026-11 harvest across computing / programming / LLMs: 2 new subdomains (agent engineering PROG-058~060 + model topology and sparse architecture PROG-061~066, 9 nodes) + 40 edges (33 cross-module refines + 5 internal chained refines + 2 PROG-065 Rust-runtime refines). Core reductions: σ total / σ reach decoupling, quantization = edge-weight resolution downgrade, internalized evaluation edges, context anchoring (reach ≠ anchor), benchmark saturation = zero discriminative power. Also fixed the "45 nodes" drift in README and cheat card (registry actually 57). Subnetwork edge numbering corrected: two research files had the whole edge diagram shifted by +2; now reverted to the right node IDs** |
| v2.0 | planned | an SPUM kernel for AI programming assistants — code generation / review / refactoring built on PROG nodes |

---

## Iteration interface

> This module is alive. Experience from every future programming task flows back through 迭代协议.md (source repository only), so that SPUM programming science grows with real practice instead of being frozen as a static document.

- **Trigger**: a new concept that will not reduce to an existing PROG node / a definition that contradicts practice / a new "SPUM intuition → programming action" insight / a reduction that falls into one of the eight anti-patterns.
- **Five-step pipeline**: collect → reduce → nodify → register → index.
- **New nodes**: allocate sequentially from `PROG-068`; experience items from `ITER-001`.
- **Acceptance**: reducibility / paradigm compliance / two-way AI insight / uniqueness / no contradiction / consistency in three places.
- **Registration sites**: `computer-science/skill.md` + this README + `programming-quick-reference.md` + the node registry (source repository only).

---

## Citation discipline

- **Internal**: `PROG-001` or `[PROG-001]`.
- **Cross-module**: `LING-013` → `PROG-019` (linguistic recursion → programming recursion).
- **Root nodes**: `R1, R2, R5, R9` (globally shared).
- **Signalling classical theory**: mark it `[classical]` and state "the following is the [L1] cognitive-projection layer — see §X for the substrate".
- **AI-programming insight tagging**: name the nodes before each intuition→practice mapping, e.g. `[PROG-010] loop = self-referential V⁺ → insight: …`.
