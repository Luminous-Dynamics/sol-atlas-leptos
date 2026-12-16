# CITY-EDUCATION-FACILITY-PRAXIS-ADAPTER-001

**Status:** Research-stage integration contract  
**Version:** 0.1  
**CityMaker work item:** sol-atlas-leptos #1010 / draft PR #1011  
**Praxis work item:** Mycelix #6916  
**Capability assurance dependency:** Mycelix PR #6899 and issues #6902, #6903, #6907, #6912, #6913, #6914  
**Evidence ceiling:** Schema mapping and assessment design only. No learner study, credential issuance, school qualification or professional authority is established.

## 1. Design rule: compose, do not duplicate

The education facility profile does not define another Evidence-Carrying Learning Unit (ECLU), assessment contract, evidence manifest, credential, learner profile, evidence graph or credential verifier.

Reuse the versioned Capability Assurance schemas and Rust decision model being developed in the workspace-integrated Praxis tree:

- assessment contract;
- evidence manifest;
- learner-authorized challenge request;
- criterion-level capability outcomes;
- assessor independence and scheme authority;
- explicit AI/tool-use mode and tool permissions;
- non-compensatory critical criteria;
- purpose-limited evidence and learner-authorized disclosure.

The schemas in PR #6899 are still under review. Treat their current version as a dependency under development, not a stable production contract. Any schema gap must be raised with Praxis owners before a versioned schema amendment is proposed.

## 2. Owner boundaries

| Owner | Responsibility | Must not claim |
|---|---|---|
| CityMaker / Sol-Atlas | School services, spaces, assets, site/scope, interventions, physical service availability | Learner capability or professional certification |
| Symtropy | Deterministic physical models, subsystem balance, calibration/validation and model-to-measurement residuals | Student work, measured truth from simulation, statutory approval |
| Symthaea | Advisory exploration and hypothesis/experiment suggestions | Self-authorization, learner identity, assessment adjudication |
| Praxis | Curriculum mapping, scenario contracts, rubric, learning activity, assessment manifest and scoped capability decisions | Building safety, water quality, occupancy or engineering approval |
| Mycelix identity/authority/provenance | Identity, consent, issuer/assessor authority, custody, signature, status, correction and revocation | Competence from an identity signature or consensus |
| Craft | Voluntary mentorship and future productive opportunities | Mandatory school work or employability rank |

A physical measurement may be an environment_record in an assessment manifest when relevant. It does not by itself show that a learner collected, understood or correctly interpreted it. A learner demonstration may show a specific skill; it does not approve the physical system.

## 3. Permitted school-based learning contexts

All activities must be age-appropriate, curriculum-aligned, accessible, voluntary where applicable, supervised and safe.

### A. Water literacy

- Routine: calculate demand and storage from a synthetic or safe tabletop rainwater model.
- Fault: inspect a simulated contamination or supply-interruption scenario; identify potable/non-potable separation and explain why unverified water is not usable.
- Transfer: apply the method to a new catchment/demand/outage scenario with unfamiliar but bounded parameters.

Evidence may include a work product, candidate explanation, safe tabletop observation, test result and the versioned synthetic scenario. A learner is not asked to sample, treat, certify or distribute school drinking water.

### B. Environmental measurement and data quality

- Routine: inspect a room-level synthetic or professionally collected dataset and its calibration receipt.
- Fault: identify stale calibration, clock mismatch, missing samples, unit mismatch or out-of-range instrument status.
- Transfer: evaluate a new sensor/context and state which conclusions remain unsupported.

Evidence may include a calculation, documented method, synthetic data output and assessor observation. Do not attach personal health measurements, occupancy traces, audio, video or identifiable learner behavior.

### C. Passive-design and building-physics investigation

- Routine: compare safe classroom-scale shading or ventilation mock-ups.
- Fault: identify a model/measurement residual or a confounded experiment.
- Transfer: design a fair comparison for a different orientation, season or climate case.

Physical test conditions, instruments and safety boundaries must be declared. Simulation and measurement remain separate evidence classes.

### D. Ecology and regenerative campus stewardship

- Routine: conduct a bounded, repeatable soil or biodiversity observation.
- Fault: identify a flawed sample, biased transect or missing context.
- Transfer: apply the protocol to a new microhabitat and discuss uncertainty.

Avoid collecting sensitive location data about children or protected species. Follow relevant site and environmental permissions.

### E. Accessibility and inclusive design reasoning

- Routine: assess a physical or digital mock-up against an explicit access brief.
- Fault: identify a route, reach, sensory, communication or usability barrier.
- Transfer: propose a context-appropriate alternative and justify trade-offs.

Never require a learner to disclose disability or health information. Use universal-design tasks and optional accommodations.

### F. Maintenance literacy and safe escalation

- Routine: read a mock asset record and maintenance schedule.
- Fault: identify a simulated leak, electrical isolation issue, unsafe structure or failed pump in a tabletop scenario.
- Transfer: choose a safe stop/escalation path for a different fault.

Learners may observe approved demonstrations and report concerns. They must not be assigned hazardous electrical, plumbing, structural, roof, plant-room or drinking-water-system work.

## 4. Assessment contract mapping

Reuse Praxis's existing contract fields:

- competencyClaims: bounded, age-appropriate claims with explicit performance conditions.
- scenarioFamilies: routine, fault and transfer. Hold out complete scenario families for transfer evaluation; a parameter-randomized copy is not automatically an equivalent form.
- rubricCriteria: criterion-level descriptors, four performance anchors, and separately declared critical gates.
- aiPolicy: explicit independent-demonstration or AI-collaboration mode, candidate notice and per-tool permissions. Never infer AI use from writing style or a detector.
- identityAssurance and executionControl: proportionate to educational stakes, with limitations explicit. Do not use invasive surveillance to compensate for weak task design.
- assessorRequirements: qualified, conflict-aware assessment. A teacher's instructional role and a high-assurance independent assessor role are not automatically interchangeable.
- decisionRule: non-compensatory criteria and appeal path.

A single classroom project is normally formative or low-stakes evidence unless a separate assurance design justifies more. Do not automatically issue portable high-assurance credentials to minors.

## 5. Evidence manifest mapping

Use only existing manifest evidence kinds supported by the reviewed schema:

- work_product: sanitized learner-created model, calculation or design.
- observed_demonstration: supervised task performance, with scope and assessor context.
- candidate_explanation: learner's explanation of choices, limitations and uncertainty.
- test_result: safe, reproducible result from the declared task or simulator.
- assessor_observation: criterion-linked assessor record.
- environment_record: relevant room/instrument context, only when truly needed.
- authorization_record: consent or authority reference, not the consent artifact itself if it contains sensitive information.

Raw evidence remains in learner-private or issuer/custodian-restricted storage. The public DHT/repository must not contain raw learner submissions, identity documents, biometrics, video/audio, accommodation details, prompts, detailed progress histories or personal environmental/health observations. Use digests and purpose-limited references; a digest proves only integrity against a reference, not truth, authorship or competence.

The evidence manifest can establish that an artifact is referenced and a criterion was assessed. It cannot infer that a child personally performed the task simply because a sensor record exists. The task design and assessor observation must establish the relevant link, with identity assurance limitations disclosed.

## 6. Three separate outcome classes

Keep these separate:

1. **Formative learning state:** optional feedback and learning-path suggestions. Existing Proof of Learning trajectory, error-pattern, time-on-task and retention signals must not be treated as authorship, misconduct or independent credential authority.
2. **Demonstrated capability:** a criterion-level result under a named assessment contract, scenario family, declared assistance/tools and assessor conditions. Use insufficient evidence where the evidence is missing or indeterminate.
3. **Facility/engineering qualification:** a professional/site-level decision made by competent authorities and professionals under CityMaker/Symtropy and statutory processes. It is never inferred from a student project.

Independent demonstration and AI-augmented performance are different constructs and must remain separate. A learner who does not use AI is not penalized. AI interaction logs and detector outputs cannot be the sole basis for a high-stakes decision.

## 7. Privacy, safeguarding and equity requirements

- No facial recognition, biometrics, emotion inference, continuous learner tracking, audio capture, keystroke logging or behavior profiling as default school instrumentation.
- No learner record or assessment artifact is placed on a public or replicated DHT as raw content.
- Learner/guardian authorization, purpose, recipient, scope, expiry and withdrawal are explicit where applicable under law and policy.
- Keep facility sensor telemetry separate from learner identity and individual progress.
- Use universal design and accessible alternatives; lack of devices, transport, internet, materials or adult support must not be misread as lack of capability.
- Make the task and assessment process free to the learner; do not condition access to education on project output, credential participation or economic productivity.
- No hazardous work and no child labour. Community projects are supervised learning, not a substitute for paid adults or professional maintenance.

## 8. SOTA and empirical validation

Praxis already has a Capability Assurance benchmark protocol in PR #6899 and psychometric work in #6907. This school adapter should extend those studies rather than create an independent assessment-validity standard.

Compare matched scenarios against:
- conventional written/knowledge assessment;
- practical project assessment without evidence-manifest integration;
- a strong criterion-referenced practical assessment;
- Praxis Capability Assurance using explicit scenario, criterion, evidence and assessor contracts.

Measure separately:
- delayed retention and transfer on held-out scenario families;
- criterion-level false awards and false rejections, with confidence intervals;
- assessor agreement, generalizability and decision consistency;
- language/accessibility/accommodation effects;
- candidate/teacher burden and cost;
- independent versus AI-augmented task performance;
- evidence completeness, provenance and disclosure correctness.

Pre-register outcomes and sampling. A single school pilot establishes feasibility, not causal learning improvement or general validity. Do not optimize cut scores to achieve a desired pass rate.

## 9. Release gates

1. PR #6899 reviewed and its schemas stabilized or explicitly version-pinned.
2. School task maps validate against existing contracts/manifests without new competing schemas.
3. Native Rust decision semantics from #6913 are implemented and tests cover school-specific scenarios.
4. Credential proof binding, authority and status issues #6902/#6909/#6912 remain fully fail-closed until resolved.
5. Formative PoL separation issue #6903 is resolved before any consequential use.
6. Psychometric design and held-out transfer plan in #6907 are reviewed.
7. School safeguarding, consent, privacy, accessibility and ethics approvals are in place before learner data collection.
8. No school physical system or educational outcome is represented as qualified without the corresponding independent evidence.

## 10. Current status

Research adapter only. CityMaker school facility profile: issue #1010, draft PR #1011. Praxis integration work: issue #6916. Praxis Capability Assurance: draft PR #6899 and open implementation/research issues #6902/#6903/#6907/#6912/#6913/#6914.

No Praxis runtime code, existing schemas, credential behavior or Holochain entry types are changed here. No real learner study, credential issuance, school professional approval or physical performance is claimed.
