# SPUM Economics

> A topological formalization of the economic-exchange subgraph. Every object of economics — markets, money, prices, supply and demand, labour, capital, growth, cycles, crises — is reduced to a graph-theoretic expression in terms of ⟨P, ε⟩ + the σ gradient + V⁺/V⁻.
>
> **Core stance**: economics is not "the study of allocating scarce resources". It is **the topological dynamics of how the resource σ distribution is reconfigured by V⁺/V⁻ operations inside an exchange subgraph**. Adam Smith's invisible hand = the ∇σ gradient. Marx's relations of production = asymmetry in the degree distribution. Keynes's deficiency of effective demand = a ∇σ communication break.
>
> **Navigation**: skill.md (source repository only) — 22 nodes

---

## Directory layout

```
economics/
├── README.md                    # this file — master index
├── module-roadmap.md            # execution master plan (Phases E0~E5, opened 2026-10-21)
├── skill.md                     # the economics subnetwork research-paradigm skill (37 nodes)
├── spum-economic-network.md     # economics as an exchange subgraph (4 nodes)
├── spum-money-and-value.md      # money = standardized V⁺/V⁻ token, value = a ∇σ signal (3 nodes)
├── spum-markets-and-prices.md   # market = highly connected subgraph, price = instantaneous σ exchange ratio (3 nodes)
├── spum-supply-demand-and-distribution.md # demand = σ deficit vs σ surplus, distribution = σ snapshot (3 nodes)
├── spum-labor-and-capital.md    # labour = deg expenditure (flow), capital = accumulated V⁺ capacity (stock) (3 nodes)
├── spum-growth-and-cycles.md    # growth = net V⁺ accumulation, cycles = damped σ oscillation (3 nodes)
├── spum-economic-crisis.md      # crisis = a V⁻ cascade, restructuring = σ reset (3 nodes)
├── spum-institutions-and-policy.md # institutional edges = meta-constraints, policy = V⁺/V⁻ injection, regulation = firewall (3 nodes, 2026-10-21)
├── spum-financial-intermediation.md # credit = endogenous money V⁺, interest = cross-frame discount layering (3 nodes, 2026-10-21)
├── spum-firms-and-organizations.md # the firm = internal V⁺ replacing market V⁺, transaction cost, principal–agent (3 nodes, 2026-10-21)
├── spum-information-and-games.md   # information = σ sampling, games = same-frame strategic interaction, reputation = edge history (3 nodes, 2026-10-21)
└── spum-trade-and-exchange-rates.md # trade = cross-subgraph trade edges, FX = σ_money exchange ratio, currency hierarchy = nested subgraphs (3 nodes, 2026-10-21)
```

---

## File index

| File | Central claim | Nodes |
|------|---------------|-------|
| [spum-economic-network.md](spum-economic-network.md) | G_econ ⊂ G_social ⊂ ⟨P,ε⟩; a transaction = two-way V⁺/V⁻; σ_econ; the economic imperfection theorem | ECON-001~004 |
| [spum-money-and-value.md](spum-money-and-value.md) | value = a topological ∇σ_resource signal; money = a standardized V⁺/V⁻ dual token; price = the exchange ratio of money edge to resource edge | ECON-005~007 |
| [spum-markets-and-prices.md](spum-markets-and-prices.md) | market = a subgraph with many substitutable paths; competition = substitutable paths exist; equilibrium = ∇σ → 0; law of one price = small-world convergence | ECON-008~010 |
| [spum-supply-demand-and-distribution.md](spum-supply-demand-and-distribution.md) | demand = σ deficit; supply = σ surplus; distribution = σ snapshot; market clearing = residual ∇σ below transport cost | ECON-011~013 |
| [spum-labor-and-capital.md](spum-labor-and-capital.md) | labour = deg expenditure (flow); capital = accumulated V⁺ capacity (stock); wage = deg pricing; interest = cross-frame discount rate | ECON-014~016 |
| [spum-growth-and-cycles.md](spum-growth-and-cycles.md) | growth = net V⁺ accumulation; GDP = sum of trade-edge weights; cycles = damped σ oscillation; steady state = topological saturation | ECON-017~019 |
| [spum-economic-crisis.md](spum-economic-crisis.md) | crisis = a V⁻ cascade; systemic risk = full connectivity with no firewall; σ restructuring = clear bad edges, then rebuild | ECON-020~022 |
| [spum-institutions-and-policy.md](spum-institutions-and-policy.md) | institutional edges = meta-constraints (property rights / contract / entry); policy = V⁺/V⁻ injection (ΔS, META-T7); regulatory firewall = subgraph isolation edges | ECON-023~025 |
| [spum-financial-intermediation.md](spum-financial-intermediation.md) | financial intermediation = a subgraph that creates money edges; credit = endogenous money V⁺; interest = cross-frame discount layering (L0→L1→L2) | ECON-026~028 |
| [spum-firms-and-organizations.md](spum-firms-and-organizations.md) | the firm = a closed subgraph where internal V⁺ replaces market V⁺; transaction cost = the overhead of market edges; principal–agent = asymmetric deg on internal edges | ECON-029~031 |
| [spum-information-and-games.md](spum-information-and-games.md) | information = σ sampling; information asymmetry = nested sampling neighbourhoods; games = same-frame strategic interaction; reputation = edge-history statistics | ECON-032~034 |
| [spum-trade-and-exchange-rates.md](spum-trade-and-exchange-rates.md) | trade = cross-subgraph trade edges; FX = cross-subgraph σ_money exchange ratio; international currency hierarchy = nested subgraphs | ECON-035~037 |

---

## The 37 nodes at a glance

| Node | Concept | One-line definition | File |
|------|---------|--------------------|------|
| ECON-001 | G_econ | the economic subgraph — directed, weighted trade edges | spum-economic-network.md |
| ECON-002 | transaction V⁺/V⁻ | two-way edge creation — V⁻_resource + V⁺_money | spum-economic-network.md |
| ECON-003 | σ_econ | economic density = \|V\|/\|E_econ\| | spum-economic-network.md |
| ECON-004 | economic imperfection | deg_econ < 2 and ∇σ ≠ 0 always exist | spum-economic-network.md |
| ECON-005 | value | ∇σ_resource — the scarcity-gradient signal | spum-money-and-value.md |
| ECON-006 | money | a standardized V⁺/V⁻ dual token | spum-money-and-value.md |
| ECON-007 | price | money edge / resource edge — a σ compression signal | spum-money-and-value.md |
| ECON-008 | market | a highly connected subgraph with substitutable paths | spum-markets-and-prices.md |
| ECON-009 | competition | at least two substitutable trade paths | spum-markets-and-prices.md |
| ECON-010 | equilibrium | ∇σ_resource = 0 (never perfectly attained) | spum-markets-and-prices.md |
| ECON-011 | demand | a σ_resource deficit | spum-supply-demand-and-distribution.md |
| ECON-012 | supply | a σ_resource surplus | spum-supply-demand-and-distribution.md |
| ECON-013 | distribution | the current snapshot of the σ_resource distribution | spum-supply-demand-and-distribution.md |
| ECON-014 | labour | a deg-expenditure flow — spent on V⁺_resource | spum-labor-and-capital.md |
| ECON-015 | capital | cross-frame accumulated V⁺ capacity — a stock | spum-labor-and-capital.md |
| ECON-016 | wage and profit | wage = deg pricing; profit = capital V⁺ increment | spum-labor-and-capital.md |
| ECON-017 | economic growth | sustained accumulation with net V⁺ > V⁻ | spum-growth-and-cycles.md |
| ECON-018 | business cycle | damped oscillation of the σ_econ distribution | spum-growth-and-cycles.md |
| ECON-019 | growth limit | dv/dt approaching the ceiling — steady state | spum-growth-and-cycles.md |
| ECON-020 | economic crisis | a V⁻ cascade — key nodes trigger chained edge deletion | spum-economic-crisis.md |
| ECON-021 | systemic risk | the subgraph is fully connected — no firewall isolation | spum-economic-crisis.md |
| ECON-022 | σ restructuring | after a crisis, clear bad edges and rebuild trade edges | spum-economic-crisis.md |
| ECON-023 | institutional edge | a meta-edge constraining the feasible region of trade edges — property-rights / contract / entry | spum-institutions-and-policy.md |
| ECON-024 | policy V⁺ injection | directed V⁺/V⁻ event sequences from the government subgraph (ΔS intervention) | spum-institutions-and-policy.md |
| ECON-025 | regulatory firewall | low-weight, high-cost edges — block V⁻ cascades at the price of fewer substitutable paths | spum-institutions-and-policy.md |
| ECON-026 | financial intermediation | a cluster of high-deg, high-betweenness money-edge nodes — maturity transformation + credit creation | spum-financial-intermediation.md |
| ECON-027 | credit creation | endogenous money V⁺ — a loan creates an asset edge and a deposit edge as a pair | spum-financial-intermediation.md |
| ECON-028 | interest-rate structure | cross-frame discount layering L0 policy → L1 benchmark → L2 credit | spum-financial-intermediation.md |
| ECON-029 | firm subgraph | a closed region where internal V⁺ replaces market V⁺ — C_internal < C_market | spum-firms-and-organizations.md |
| ECON-030 | transaction cost | the cost of creating and maintaining a market edge — search ∝ L_econ + negotiation + guarantee + adaptation | spum-firms-and-organizations.md |
| ECON-031 | principal–agent | asymmetric deg on internal edges — governance = sampling edges + re-injecting substitutable paths | spum-firms-and-organizations.md |
| ECON-032 | information asymmetry | nested sampling neighbourhoods — the buyer's σ sample ⊂ the seller's; the lemons market = adverse selection | spum-information-and-games.md |
| ECON-033 | game frame state | same-frame strategic interaction across subgraphs — Nash equilibrium = a frame state with no one-sided profitable V⁺ | spum-information-and-games.md |
| ECON-034 | reputation edge | cross-frame statistics of trade-edge history — cross-frame information compression | spum-information-and-games.md |
| ECON-035 | cross-subgraph trade edge | a transnational V⁺/V⁻ bridge plus transport / tariff / FX surcharges; comparative advantage = a difference in conversion ratios | spum-trade-and-exchange-rates.md |
| ECON-036 | exchange rate | the σ_money exchange ratio between two currency subgraphs — ECON-007 projected across subgraphs | spum-trade-and-exchange-rates.md |
| ECON-037 | international currency hierarchy | reserve ⊃ regional ⊃ national currency subgraphs, nested — path-dependent lock-in | spum-trade-and-exchange-rates.md |

---

## R1–R9 mapping for economics

| No. | Root node | SPUM definition | Economic mapping |
|-----|-----------|-----------------|------------------|
| R1 | **⟨P, ε⟩** | node set + edge set | G_econ — the economic exchange subgraph: people are nodes, transactions are directed weighted edges |
| R2 | **V⁺/V⁻** | creation / annihilation events | a transaction — two-way V⁺/V⁻: goods flow out, money flows in |
| R3 | **discrete frame τ** | number of evolution steps | economic change accumulates frame by frame — there is no "trend", only transaction by transaction |
| R4 | **dv/dt ≤ const** | per-frame change ceiling | the transaction-capacity ceiling — one person can complete only so many transactions per frame |
| R5 | **imperfection theorem** | every frame leaves dangling ends | economic isolates (deg_econ < 2) and resource scarcity (∇σ ≠ 0) always exist |
| R6 | **S vector** | five-dimensional structural health vector | the economic health vector — σ distribution, ∇σ magnitude, deg distribution |
| R7 | **health polyhedron H** | the stable region of the S vector | H_econ — the healthy range where cycle amplitude stays tolerable |
| R8 | **ΔS** | per-frame change of S | ΔS_econ — GDP change plus σ-distribution change within one frame |
| R9 | **σ** | spatial density = \|P\|/\|ε\| | σ_resource — resource distribution density; ∇σ is the economic drive |

---

## Link to the sociology module

Economics inherits from and extends sociology:

| Sociological base | Economic extension |
|-------------------|--------------------|
| SOC-001 G_social | ECON-001 G_econ ⊂ G_social |
| SOC-002 social V⁺/V⁻ | ECON-002 transaction V⁺/V⁻ — a subset of social V⁺ |
| SOC-008 power | ECON-014/015 labour and capital — the economic source of power |
| SOC-011 inequality | ECON-013 distribution — inequality projected onto the resource σ |
| SOC-020~022 social change | ECON-020~022 economic crisis — fast change as seen on the economic subgraph |

---

## Applying the five phases to equity markets

The five-phase phase theory is applied to the A-share market: away from "fitting the price curve" and towards "identifying the phase of the real entity". The engine itself (`daily_phase.py`, phase detection with adaptive percentiles, direction prediction and grid calibration) lives in a separate subproject and is not part of this repository (source repository only). The theory it implements is the seven `spum-*.md` files in this directory, which are the sole authority.

Verified results are written back under the parent-repository feedback protocol as **[SPUM_stock-prediction-findings-and-code-summary.md](SPUM_stock-prediction-findings-and-code-summary.md)** (v1.2, 2026-08-13).

```
financial data → industry mapping → phase detection → coupling chain → price projection
                (configurable)     (phase dominance ≠ health) (fire→metal→earth→fire→water→wood) (phase transition → monetary projection)
```

---

## Milestones

> **Execution master plan**: [module-roadmap.md](module-roadmap.md) (opened 2026-10-21, Phases E0~E5). The status column below rolls forward with that plan.

| Version | Date | Content |
|---------|------|---------|
| v1.0 | 2026-06-16 | 22 nodes, seven subdomains established |
| v1.1 | 2026-07-09 | **equity analysis tooling**: five-phase identification + industry-adaptive mapping + coupling-chain transition prediction |
| v1.2 | 2026-08-13 | **engine verification and calibration**: synthetic semantics 8/8 pass; fixed the percentile tied-extremum bug and a flaw in the earth formula; prediction rules v3 calibrated on data (fire excess = momentum continuation ↗, metal excess = breakout ↗, fire + water = overheating reversal ↘); cross-stock backtest accuracy 50.5%, with ↘ signals at 53.0% the strongest direction |
| v1.2.x | 2026-10-21 | **debt clean-up (Phase E0)**: code migrated out and written back (README and the stock summary now point at the separate engine subproject), dangling cross-module references fixed, skill.md version aligned |
| v1.2.1 | 2026-10-21 | **E5 verification loop**: the spum_cycle market path 40/40 structurally valid; the daily→quarterly lead test is negative (26.7% vs 78.9% persistence, p = 0.62, recorded as is); measured A-share σ distribution G = 0.7438 / HHI ≈ 190 (5,097 stocks, 2026-10-21) — see [SPUM_economics-module_E5-verification-record_20261021.md](SPUM_economics-module_E5-verification-record_20261021.md) |
| v1.3 | ✅ 2026-10-21 | institutions and finance (ECON-023~028) + firms and information (ECON-029~034) + cross-module edges (Phases E1~E3) |
| v1.4 | ✅ 2026-10-21 | SPUM formalization of economic policy (monetary / fiscal / industrial) — merged into Phase E1, `spum-institutions-and-policy.md` |
| v2.0 | ✅ 2026-10-21 | the global economic subgraph — trade networks, exchange rates, the international financial system (Phase E4, `spum-trade-and-exchange-rates.md`, ECON-035~037) |

---

## Citation discipline

- **Internal**: `ECON-001` or `[ECON-001]`.
- **Cross-module**: `SOC-001` → `ECON-001` (the economic subgraph is a subgraph of the social one).
- **Root nodes**: `R1, R2, R5, R9` (globally shared).
- **Signalling classical theory**: mark it `[classical]` and state "the following is the [L1] cognitive-projection layer — see §X for the substrate".
