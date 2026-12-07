# SPUM Participation Guide

> Applies to: everyone who wishes to join, take part in, or co-build the discussion, verification and construction of the SPUM discrete unified theory
> Version: V1.1 (finalised 2026-11-19) | Basis: original draft V1.0 + revision from central review (channel scheme: the Gitee two-channel layered submission system)
> Location: root of the Gitee spum-core repository; this English edition is mirrored here as the public façade
> **Entry declaration**: the current participation entry point = the source repository (Gitee). The spum.cn website is under construction; once online this section will be updated — the source of truth is always the source repository, and the website only mirrors the entry.

## Preface

SPUM takes "relations define existence" as its single axiomatic root. It is neither a mere philosophical conjecture nor a corrected physics that simply swaps continuous spacetime for a discrete one.
Spacetime is an emergent result of the relational network, not a background container that carries matter; the theory must simultaneously complete three lines: axiomatic self-consistency, verification against observational counterexamples, and engineering implementation (MCP, the Qingnang system).

**Sympathy of ideas alone does not amount to co-building.** "I agree with relational ontology" is an isolated node — it carries no worldview. The comprehensibility of this theory lies not in a definitional sentence but in the mutual association and mutual confirmation between concepts: having read the documents does not mean having entered the network; only being able to point out a break in the network (a doubt) and state the divergence between your own network and this one (alignment verification) counts as having actually connected an edge.

SPUM has no hierarchy, no disciples, no followers — only three participation tiers: reader, verifier, co-builder. All participation is voluntary and can be withdrawn at any time. The framework itself has no "final version" either — by the imperfection theorem, anchors never lock and global perfect closure is unreachable; open co-building is not a posture but a structural consequence of this theory.

This system sets no threshold to keep people out, but it does set laddered tasks that filter slogan-style agreement, reserving energy for collaborators willing to settle down, examine, find holes and do derivations.

## 1. Participation tiers and admission rules

### Tier one: reader (free and open, entry level)

**Goal**: understand the basic axioms, distinguish SPUM's core differences from other relational theories and discrete-spacetime theories, and move beyond shallow resonance.

1. **Get the material** (all of it really exists in the repository):
   - stable authoritative text: [SPUM_System_Outline.md](SPUM_System_Outline.md) (the sole authoritative outline, v5.2)
   - terminology quick reference: Appendix A of [SPUM_2027_Whitepaper.md](SPUM_2027_Whitepaper.md) and the glossary chapter of [SPUM2611.md](SPUM2611.md)
   - common theoretical difficulties: [faq/](faq/README.md)
   - popular introduction: [physics/teaching/water-and-the-star.md](physics/teaching/water-and-the-star.md) (illustrated, the first-layer projection)
2. **Deliverable** (mandatory, no flattery required) — after reading the documents, submit a reading feedback containing three points:
   - one core axiom as you understand it (in your own words, not copied)
   - one point of doubt, contradiction or open question you found in the text or the logic
   - one key point of divergence between this and the theory you previously held

   > These three things are not formalities: **pointing out a doubt = walking along concept edges to a broken link; writing a divergence = running an edge-alignment check between your old network and this one**. Whether you can complete them is precisely the test of whether you have really entered this network.

3. **Verdict**:
   - ✅ acceptable: enters the lightweight communication channel and may join basic discussion
   - ❌ not acceptable: no denial, no blacklisting; you are advised to study again and may resubmit later (the reason for return is written out concretely, aimed at the content and never at the person)

> **The most common misconception**:
> SPUM ≠ discrete-spacetime relativity; SPUM is not "cutting continuous spacetime into discrete chunks" — spacetime itself is an emergence of relations. This is the pitfall almost every newcomer falls into.

### Tier two: verifier (advanced, in-depth discussion)

**Prerequisite**: having passed the tier-one reading feedback.

Choose one direction and complete one verifiable, landable task:

- **physics and astronomy**: pick one observational astronomical fact, derive it with the SPUM axiom chain, mark the differences from mainstream physical conclusions, and distinguish: absorbable anomaly / unbridgeable rift / model boundary
- **philosophy**: compare entity theory and other relational-ontology ideas, write a short analytical essay and clarify the uniqueness of SPUM's relational position
- **engineering**: read the documents of spum-core and spum-node (the MCP inference node, a separate repository) and propose one landable interface, derivation requirement or optimisation scheme

**Self-check before submitting (tool guidance)**: run the anti-pattern self-check over your derivation manuscript —
- local: `python engine/tools/score_calculator.py <your manuscript>.md theory` (verdict PASS/WARN/ROLLBACK)
- or the public MCP node: call the `spum_validate` tool to scan for residues of the old paradigm (container thinking / force-driven / continuum / probabilisation of the noumenon / start and end points / mathematisation of physics / entity priority / vague wording)
- a full score is not required, but manuscripts at ROLLBACK (red-line) level are best self-repaired before submission — this gate already exists in the repository, so use it first and the review burden halves

**Permissions**:
- may read iteration drafts, take part in counterexample review and discussion of model rifts
- may submit your own derivation manuscripts for collective review

**Removal rule**: 60 consecutive days of opinions only with no verification deliverable; or forcing another theory into the SPUM framework without verification — returned to the reader tier.

### Tier three: co-builder (core collaboration, advancing SPUM's closure together)

**Prerequisite**: sustained, stable output of valid verification content, after a period of observation and alignment.

**Alignment consensus (all must be accepted)**:
1. the SPUM framework is still iterating; local conclusions may be overturned and rewritten at any time, and there is no absolutely fixed "standard answer"
2. all discussion is based preferentially on the axiom chain and observational facts; emotional argument and side-taking are refused
3. work is claimed voluntarily, with these directions available: astronomical verification, philosophy popularisation, Gitee open-source maintenance, MCP service development, Qingnang app iteration, popular-science writing, and narrative fantasy writing (note: narrative writing must anchor to five-form nodes, under the same rule as the eastern image-numerology module — pure fantasy that is not anchored does not go through the verification channel)
4. every version change and derivation record is kept, and versions are archived uniformly in the repository

**Permissions**:
- may read and write unpublished drafts, take part in version review, submit code/manuscripts into the repository
- takes part in planning the commercial loop (the knowledge community, MCP commissions, Qingnang-related projects)

> Note: co-builders are peer collaborators. Conflicts over the trunk version of the theory go through the repository's existing process — divergences are written into the hold-for-ruling register (source repository only) and decided by the founder according to the adjudication mechanism; adjudication is a protocol node, not a privilege of status.

## 2. Communication rules

1. No large group at the start. One-to-one communication first; once verifiers accumulate to a suitable size, a small discussion group is set up. Large groups breed slogan-slingers and contrarians and consume energy.
2. **Material grading**: the public Gitee repository holds the stable authoritative texts; drafts and unfinalised derivation manuscripts are open only to verifiers and co-builders.
3. **Bottom line of discussion**: you may question axioms, question derivations and look for counterexamples; personal attacks and label-sticking are not allowed. Verdicts and review opinions address the content, never the person, and any return must give a concrete reason.
4. **Ownership of output**: content formally merged into the trunk inside the spum-core repository follows the repository's open-source licence (theory documents CC BY-SA 4.0 / tool code MIT, see the licence section of the root README); independent derivative articles and secondary creations by individuals belong to their authors.
5. **Privacy**: submitted content is public and archived by default (this repository is open source). Do not attach phone numbers, home addresses or other sensitive personal information to feedback and manuscripts; contact details are limited to a nickname plus a channel code.

## 3. Common questions

**Q: I am only interested; I do not want to write feedback or do verification. May I read the documents?**
A: Yes — anyone may freely read the public documents. But you cannot enter the in-depth communication channel, and you are not an SPUM collaborator.

**Q: I have a theory of my own. Can it be merged in?**
A: You may compare, contrast and analyse it. Only content that passes axiom-chain verification and conforms to SPUM's underlying rules can possibly enter the trunk; two systems cannot be sewn together by force.

**Q: Is there remuneration after joining?**
A: There is no fixed salary at this stage. If the commercial loop (MCP commissions, the knowledge community, etc.) later generates revenue, co-builders share it under rules agreed in advance.

**Q: I cannot use Git. Can I still take part?**
A: Tier one uses a Gitee Issue — a few clicks on the web page, no Git needed. Tier two may also use the Issue channel. Only tier-three co-builders must master fork/PR — the tutorial is in the appendix, or an existing co-builder will walk you through it.

**Q: Will my feedback be made public?**
A: Yes (see the privacy clause). Public archiving is part of the trace-keeping principle: returns are recorded, resubmissions have a basis, and everyone's growth is visible online.

## 4. Submission entries (the Gitee two-channel system)

> The source of truth is in this repository, and everything leaves a trace. Choose the channel by tier:

| Tier | Channel | Action |
|------|------|------|
| tier one, reader | **Gitee Issue** | open an Issue in the [spum-core repository Issues](https://gitee.com/space-particle-universe-model/spum-core/issues), choose the "reading feedback" template and submit |
| tier two, verifier | Issue or **fork + PR** | short manuscripts via Issue (the "verification manuscript" template); formal manuscripts via PR into `participate/review/` (procedure in the appendix) |
| tier three, co-builder | **PR** | every change goes through a PR; start after aligning the claimed direction with the maintainers |

**Title format**: `[SPUM participation application - reader/verifier]` + your nickname
**Filing rule**: qualifying feedback and manuscripts are periodically transcribed by maintainers into the [`participate/`](participate/README.md) directory (numbering rules in that directory's README); your Issue/PR thread is kept permanently as the review trace.

## 5. Appendix: a Gitee feedback walkthrough

### 5.1 The Issue channel (tier one, five minutes to start)

1. Register / sign in to [Gitee](https://gitee.com) (phone number or email is enough)
2. Open the repository: `https://gitee.com/space-particle-universe-model/spum-core`
3. Click **"+ New Issue"** at the top (under the Issues tab)
4. Title: `[SPUM participation application - reader] + your nickname`
5. Copy the template below into the body and fill it in:

```
[Tier one · reading feedback]
Nickname: (your Gitee nickname is fine)
Channel code: (optional, e.g. "saw it on Zhihu")

1. One core axiom as I understand it (in my own words):
(3-5 sentences)

2. One point of doubt / contradiction / open question I found:
(name the section + your question)

3. One key divergence from the theory I previously held:
(how you saw it before, what SPUM says, where the divergence lies)
```

6. Submit and wait for the verdict (answered in the Issue comment thread, ✅/↩️ + concrete reason)

### 5.2 The PR channel (tiers two and three)

1. Fork the repository to your own space (Fork at the top right of the repository page)
2. In your fork, go into `participate/review/` and create a manuscript named `RV-<number>-<nickname>-<topic>.md` (template in [participate/README.md](participate/README.md))
3. Commit to your own fork, then open a Pull Request (target: spum-core master)
4. PR title: `[verification manuscript] RV-<topic>-<nickname>`
5. Review happens in the PR thread; merging is archiving

### 5.3 Self-check before submitting (recommended)

```bash
# local (needs Python 3.8+; the scorer lives in the OpenSPUM code repository)
python engine/tools/score_calculator.py your-manuscript.md theory
```

Or call `spum_validate` through the public MCP node. If the verdict is ROLLBACK, it is recommended to self-repair against the eight-pattern checklist (container thinking / force-driven / continuum / probabilisation of the noumenon / start and end points / mathematisation of physics / entity priority / vague wording) before submitting.

### 5.4 The beginner channel (one-click with an AI IDE, zero programming background)

Suitable for: computer novices who have never used a command line or Git. The AI coding tool (Trae) does the work for you; you only make decisions.

**Step 1: install the AI coding tool Trae**

Download: [Trae invitation link (both sides get credits on sign-up)](https://www.trae.cn/events/code-fission/QVU3Q4UJUYVG?utm_source=copy_link&utm_medium=code_fission)
Install, register, sign in and open Trae.

**Step 2: one command to download the repository**

Open a terminal inside Trae (top menu: Terminal → New Terminal), copy the whole line, paste it and press Enter (Windows):

```powershell
winget install --id Git.Git -e --accept-source-agreements --accept-package-agreements; $env:Path=[Environment]::GetEnvironmentVariable("Path","Machine")+";"+[Environment]::GetEnvironmentVariable("Path","User"); git clone https://gitee.com/space-particle-universe-model/spum-core.git; cd spum-core; echo download complete - return to the Trae dialogue
```

This command does three things: install Git → refresh the path → clone this repository. Seeing "download complete" means success.
(macOS users: `git clone https://gitee.com/space-particle-universe-model/spum-core.git && cd spum-core`; the first run prompts you to install Git — click install.)

**Step 3: paste the "AI mentor prompt" and start learning**

Paste this into the Trae dialogue (the AI reads with you; the feedback must be your own real thoughts):

```
Please read "SPUM_Participation_Guide.md" and "physics/teaching/water-and-the-star.md"
and act as my reading guide: explain chapter by chapter, one chapter at a time,
and ask me one checking question after each chapter.
When everything is read, guide me through the three-part feedback required by tier one
of the participation guide.
Note: the doubts and divergences in the feedback must come from my own real thoughts;
you may not invent them for me. You are only responsible for helping me say them clearly.
```

**Step 4: submit feedback (choose one of two routes)**

- **recommended (no push permission required)**: take the three-part feedback the AI helped you organise and file a Gitee Issue as in §5.1 — outside participants **have no write permission to this repository and cannot push to it directly**, and an Issue needs no Git push at all
- **advanced (to leave a trace in your own fork)**: on the Gitee web page click Fork → your Gitee avatar → Settings → Private token → Generate (tick `projects`, copy and save it, it is shown once) → ask Trae's AI to run `git add/commit/push` for you, entering your Gitee username as the user and the token as the password → open a PR to the main repository from the web page

> No pushing is needed while learning. Only tier-three co-builders really use the fork/PR workflow; the tutorial is in §5.2, or let Trae's AI do it all — you just click confirm before each operation.

## 6. Closing

Agreeing with relational ontology is only the first threshold; what is truly hard is continuing to look for counterexamples, facing model rifts directly, patiently polishing the chain of self-consistency, and at the same time landing abstract relational axioms in a system that can be observed and called by code.

This path is not sustained by enthusiasm but by deliverables. All who are willing to settle down and examine are welcome.
