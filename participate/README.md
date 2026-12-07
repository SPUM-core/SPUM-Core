# participate/ — archive of feedback and verification manuscripts

> This directory is the filing area that accompanies the [SPUM Participation Guide](../SPUM_Participation_Guide.md).
> **Source of truth**: participants submit through Gitee Issues / PRs (entries and walkthroughs in §4/§5 of the participation guide);
> maintainers periodically transcribe qualifying content into this directory, while the original Issue/PR thread is kept permanently as the review trace.

## Directory layout

```
participate/
├── README.md              # this file — the filing rules
├── feedback/              # tier one · reading feedback archive
│   └── FR-0001-<nickname>.md
└── review/                # tier two · verification manuscript archive
    └── RV-0001-<nickname>-<topic>.md
```

## Numbering rules

| Prefix | Purpose | Format | Example |
|------|------|------|------|
| FR | reading feedback (Feedback Record) | `FR-<four-digit number>-<nickname>` | FR-0001-Xinghai |
| RV | verification manuscript (Review/Verification) | `RV-<four-digit number>-<nickname>-<topic>` | RV-0001-Xinghai-redshift-check |

- numbers increase sequentially and are **never reused** (the same rule as ITER numbers)
- use the Gitee nickname or the nickname the submitter gives; topic ≤ 8 characters
- on transcription, maintainers copy the content from the Issue/PR and **append archive metadata at the end** (source Issue/PR link, transcription date, verdict)

## Transcription flow

```
Issue/PR submitted → verdict (in the comment thread, ✅/↩️ + reason)
  ├─ ✅ acceptable → maintainers transcribe into this directory (keeping the original thread link)
  └─ ↩️ returned → the original thread is kept with a concrete reason for revision; resubmission allowed
```

- transcription cadence: manual, on arrival, at first; batched weekly once Issues exceed 20
- archived files **are never edited in the body** — later corrections are appended as a new numbered version (RV-0002 may be marked "revised from RV-0001"), preserving the historical integrity of the archive

## Templates

### FR (reading feedback)

```markdown
# FR-XXXX-<nickname>

> Date: YYYY-MM-DD | Source: Issue #N | Verdict:

## 1. One core axiom as I understand it
## 2. One point of doubt / contradiction / open question I found
## 3. One key divergence from the theory I previously held

---
Archive metadata: transcribed YYYY-MM-DD | verdict ✅ acceptable / ↩️ returned (reason)
```

### RV (verification manuscript)

```markdown
# RV-XXXX-<nickname>-<topic>

> Date: YYYY-MM-DD | Source: Issue #N / PR #N | Direction: physics and astronomy / philosophy / engineering
> Self-check: score_calculator verdict = (PASS/WARN/ROLLBACK, with score)

## 1. Object of verification (axiom chain / observational fact / document)
## 2. The derivation
## 3. Conclusion: absorbable anomaly / unbridgeable rift / model boundary

---
Archive metadata: transcribed YYYY-MM-DD | review conclusion: (filled in after collective review)
```

## Privacy

- archived content is public by default (the repository is open source); check before submitting that it contains no phone numbers or other sensitive information
- contact details are registered as nickname + channel code only
- if a submitter asks for withdrawal: the body is replaced with "(withdrawn at the author's request, YYYY-MM-DD)" while the metadata is kept — the body is withdrawn, the number is not
