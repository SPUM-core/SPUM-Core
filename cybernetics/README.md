# SPUM Cybernetics · module map

> **Position**: cybernetics is the science of directed intervention on ⟨P, ε⟩ frame sequences — within the SPUM system it is the unified theory of agent governance, MCP channels and policy design.
>
> **Single source of definition**: `cybernetics/skill.md` (registry of CTL-001~014), source repository only
>
> **Current version**: M3 (2026-10-22, 14 nodes)

---

## File index

| File | Content | Nodes |
|------|---------|-------|
| `skill.md` | module registry — source repository only | CTL-001~014 |
| `spum-control-loops.md` | ✅ the working definition source: feedback / controller / three-question decision / PID / optimal control / live mapping onto agent-governance loops | CTL-001~008 |
| `spum-modern-control.md` | ✅ deep reduction M2: state estimation (Kalman) / adaptive / robust control | CTL-009~011 |
| `spum-multi-agent-control.md` | ✅ deep reduction M3: consensus / games / collective emergence | CTL-012~014 |
| `归约计划.md` | the M1→M3 roadmap (all complete) — source repository only | — |

## Three questions to ask of any intervention

| Question | Node | Criterion |
|----------|------|-----------|
| Can it be changed? | CTL-003 controllability | a control path exists (LOG-003) |
| Can it be seen? | CTL-004 observability | the target state lies inside the sampled neighbourhood (ECON-032) |
| Will it stay stable after the change? | CTL-005 stability | damping (ECON-018) rather than divergence (ECON-020) |

## Three questions of imperfect information (M2/M3)

| Question | Node | Criterion |
|----------|------|-----------|
| How to fill what cannot be seen? | CTL-009 state estimation | predict–correct in two stages (LOG-008 sampling fills the blind spot) |
| What if the plant drifts? | CTL-010 adaptivity | controller edge weights evolve with the frames (isomorphic to BIO-006) |
| How do several controllers cooperate? | CTL-012/013/014 | σ alignment / equilibrium locking / local emergence |
