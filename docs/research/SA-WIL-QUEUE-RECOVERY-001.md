# SA-WIL-QUEUE-RECOVERY-001 — Multi-cohort placement queues and event-driven recovery v0.1

**Tracking:** [Sol Atlas #1036](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1036)  
**Domain owner:** Sol Atlas, aggregate WIL pipeline planning.  
**Employer source:** [Mycelix Craft #7032 / draft PR #7033](https://github.com/Luminous-Dynamics/mycelix/pull/7033).  
**Aggregate input:** [Sol Atlas #1034 / draft PR #1035](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1035).  
**Status:** synthetic benchmark contract and fixture only.

## 1. Purpose

This benchmark extends the training-stage model (#1026) and WIL supply/demand composition model (#1032) with the time-dependent behavior between placement readiness, employer capacity, actual starts, active WIL, completion, interruption and recovery.

It is an aggregate planning/evaluation contract. It is not a learner matcher, placement allocator, employer offer registry, training-admissions system or job-creation mechanism.

## 2. Paradigm shift: slot counts → temporal capacity and realized transitions

A placement slot has a time window, an issuer, a task/qualification scope, supervision, equipment, support and safety prerequisites. Once occupied, a WIL placement consumes capacity for its full duration. A slot is not immediately reusable after the start event.

The benchmark tracks the path:

```text
placement-ready cohort
  → waiting queue
  → reservation / accepted agreement
  → actual start
  → active supervised placement
  → completion or interruption
  → assessment / qualification decision
  → paid-work start
  → retention observation
```

These states remain distinct. An interruption is not completion, completion is not a qualification, and a qualification is not a paid job.

## 3. Canonical ownership

- **Sol Atlas #1026:** aggregate training-stage and cohort-flow semantics.
- **Sol Atlas #1030:** synthetic employer-offer qualification/analysis reference, not the source registry.
- **Sol Atlas #1032:** scope/time/denominator comparison and gap receipt.
- **Sol Atlas #1034 / PR #1035:** read-only, privacy-minimized aggregate projection from Mycelix Craft.
- **Mycelix Craft #7032 / PR #7033:** employer offers, capacity commitments, one-learner agreements and placement lifecycle events.
- **Sol Atlas #214:** sole shared budget/workforce/resource portfolio allocator. This benchmark consumes resource-allocation receipts; it must not add a second allocator.
- **Sol Atlas #267:** bottleneck diagnosis. Do not diagnose every waiting queue as a skills shortage.
- **Mycelix Craft #6694:** individual advisory opportunity matching. This benchmark has no person-level assignment or ranking.
- **Symtropy #2731:** observed-history rolling-horizon recovery, event-prefix replay and non-anticipativity. Reuse the existing generic recovery/replay method.
- **Symtropy #2710:** dynamic job-shop dispatch-policy research. Reuse its baseline discipline only when workload semantics match; factory tardiness is not a WIL metric.
- **Identity, Praxis, Finance, DHET, QCTO, NAMB, SAQA, SETAs and providers:** retain their identity, learner-progress, payment, funding and qualification authority.

## 4. Aggregate state and conservation

Only anonymous cohort aggregates are represented. A cohort line binds task scope, qualification route, geography, readiness period, initial queue count, arrival counts, and required WIL duration. It contains no learner IDs, candidate profiles, credentials or personal employment history.

Keep these stocks distinct:

1. ready-and-waiting for placement;
2. reserved but not started;
3. accepted agreement;
4. started / active WIL;
5. interrupted and awaiting permitted recovery; record restarts separately from first starts; a restart is recorded separately from a first start;
6. completed WIL;
7. assessed;
8. qualified by a competent authority;
9. paid-work started;
10. retained at a declared follow-up horizon.

The core conservation checks are separate:

- waiting queue: previous waiting + new ready arrivals + eligible interruption re-entry − starts − withdrawals/releases = ending waiting;
- active placements: previous active + starts − completions − interruptions = ending active;
- duration occupancy: each start consumes supervision/equipment capacity for every period in the declared duration;
- completed WIL, assessment, qualification, paid-work and retention are separate outcome stocks/events.

If evidence does not determine a transition, its value is null/indeterminate, not zero.

## 5. Capacity and protection gates

Each time bucket carries:
- current committed new-start capacity from Craft's projection;
- already reserved slots;
- active supervision/mentor ceiling and equipment ceiling;
- support/funding status and safety status;
- offer/source currentness (current, stale, expired, revoked, unknown or conflicting);
- shared-resource status and the #214 allocation receipt where required.

No new start may be counted when the source is stale/revoked/expired, when required support funding is pending/unknown/failed, when safety/induction/PPE/insurance evidence is not qualified, or when a shared supervisor/equipment pool remains unresolved.

This is consistent with the quality dimensions in ILO Recommendation No. 208: qualified supervision, appropriate apprentice-to-worker balance, adequate remuneration/financial compensation, occupational safety and health, written agreements, complaint/dispute channels and personal-data protection. Recommendation 208 is a quality-design reference, not a substitute for South African law or sector-specific rules.

## 6. Event-time and non-anticipative recovery

Each event carries both:
- **effective time:** when the disruption or capacity change applies;
- **observed time:** when the policy could know about it.

A policy at decision time t sees only the event prefix observed by t. A future, not-yet-observed shock must not change an earlier decision. The same event prefix, policy version and input digests must produce the same decision receipt.

Candidate recovery must preserve completed/frozen work. Only future/unreleased decisions can be changed under the declared recourse rules. Keep budget exceeded, incomplete, invalid, indeterminate, infeasible and not-run as distinct outcomes.

Sol Atlas owns the WIL-specific data contract and evaluation metrics. Symtropy #2731 is the existing candidate owner for generic rolling-horizon recovery semantics; no new generic scheduler is proposed here.

## 7. Baselines and SOTA discipline

Use the same frozen scenario, visible event prefix, resource limits and compute budget for each policy:

- **B0:** incumbent provider/employer process, only when a real process baseline is permissioned and observed;
- **B1:** annual headcount / advertised-slot comparison (negative control);
- **B2:** stage-only pipeline from #1026, without queue-age or active-duration occupancy;
- **B3:** FIFO / first-come aggregate service;
- **B4:** age-aware aggregate service with explicit service floors;
- **B5:** static qualified-capacity sum from #1032;
- **B6:** exact exhaustive/dynamic-programming oracle on tiny time-expanded cases;
- **B7:** Symtropy #2731 observed-history rolling-horizon recovery, adapted without leaking future information;
- **B8:** MILP/CP-SAT only when it encodes the same cohort, duration, capacity and event semantics;
- **B9:** periodic dispatch-rule selection only after a WIL-specific observation/action contract is justified.

Symtropy #2710 cites a 2025 dynamic job-shop study in which periodic and real-time dispatch-rule selection outperformed the best individual dispatching rule by over 10% on that paper's tardiness benchmark; periodic selection was more robust. This is a method to examine, not a WIL improvement target. Do not transfer the reported number to apprenticeships or compare factory tardiness with WIL completion.

Aptem already provides apprenticeship administration capabilities such as enrolment, learner engagement, eLearning/ePortfolio, progress, compliance, funding, reporting, employer dashboards and integrations. The intended complement is cross-system, evidence-bounded capacity and queue/outcome accounting—not a replacement LMS.

## 8. Benchmark metrics

Report a vector, not a universal score:
- placement-ready → actual-start median/p90/p95 wait;
- waiting count by period and aggregate age bucket;
- reservations that never start, committed capacity expiring unused, cancellations and interruptions;
- active placement duration and supervision/equipment utilization across the full period;
- completion, assessment, qualification, paid-work start and 6/12-month retention with separate denominators;
- stipend/support delay, safety/access holds, recovery time and interruption causes;
- service-floor coverage by task/route/region and worst-served aggregate cohort;
- plan churn, decision latency, memory, exact-oracle gap and regret;
- confidence/interval coverage only when permissioned, representative held-out data justify calibration.

Do not collapse worker protection, safe supervision, paid support, completion, qualification, earnings or equity into a throughput score. Do not optimize starts at the expense of quality or completion.

## 9. Hard correctness targets

- 0 queue/active stock-flow conservation violations;
- 0 start without current authorized commitment, accepted agreement and applicable prerequisites;
- 0 active-duration supervisor/equipment capacity overruns;
- 0 shared-resource double booking;
- 0 stale/expired/revoked capacity counted as current;
- 0 starts under failed/unknown safety or required support status;
- 0 future-information leakage in event-prefix controls;
- 100% exact agreement with independent tiny-instance oracles;
- 100% deterministic replay for identical canonical event order;
- 100% invariance to input row permutation;
- 0 learner-level PII or candidate-ranking fields in aggregate inputs/outputs.

## 10. Synthetic fixtures

`docs/research/fixtures/sa_wil_queue_recovery_v0_1.json` contains 11 synthetic cases:
1. queue carry-over and new arrivals;
2. multi-period WIL duration consumes supervisor capacity;
3. expired offer cannot start placements;
4. delayed stipend/support blocks starts until resolved;
5. shared supervisor pool conflict defers to #214;
6. observed capacity shock and subsequent recovery;
7. interrupted placements re-enter the recovery queue without being marked completed;
8. unknown source/currentness remains indeterminate;
9. age-aware aggregate service prevents an older cohort being bypassed by a newer one;
10–11. paired event-prefix cases prove a future unseen shock does not change the earlier decision.

## 11. Claim ceiling

All fixtures are synthetic. This contract does not establish real queue lengths, available employer placements, learner readiness, legal compliance, safe workplaces, actual qualifications, job creation, causal impact or SOTA superiority. Any live evaluation needs employer/provider consent, lawful data access, privacy safeguards, worker/student protections, a pre-registered baseline and independent outcome verification.
