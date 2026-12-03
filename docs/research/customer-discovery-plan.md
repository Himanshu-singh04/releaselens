# CD1 buyer-discovery preparation

**Prepared proposal, 2026-12-03. No participants contacted or evidence collected.**
[Issue44](https://github.com/Himanshu-singh04/releaselens/issues/44),
[approved scope A1–A7](https://github.com/Himanshu-singh04/releaselens/pull/43#issuecomment-7367949826)
and [preparation authorization](https://github.com/Himanshu-singh04/releaselens/pull/43#issuecomment-7368065662)
bound this packet. All screening, decision rules and execution limits below are proposals
for separate approval. Merging this document adopts neither a price nor pilot criteria.

Question: after using their current tools, does a team still face a recurring support-agent
release decision that this comparison could change, and can it prepare the evidence at
a cost it accepts?

## A1. What we know and what we need to learn

Use three evidence labels: **O** = directly observed behavior within the stated setting;
**S** = participant self-report, including recollections and estimates; **I** = facilitator
inference with its supporting O/S entry and competing explanation. A participant's account
of a past release is S, even when specific. Watching someone interpret synthetic output
is O about that exercise, not observation of their release workflow. Unknown stays unknown.

| Claim | Current evidence and source | What a later round could establish; remaining gap |
| --- | --- | --- |
| User: support-automation engineer; decision partner: support/policy lead | Hypothesis in [PRD problem/customer](../product.md#problem-and-first-customer). No established interviews. | S: who did the latest review, what each role did. Role titles alone do not establish the job. |
| Buyer: a lead with budget authority | Unvalidated in PRD; user, release owner and budget owner may differ. | S: role responsible for approval, evaluation and procurement steps. A later authorized purchase would be separate evidence. |
| Job: decide whether a policy/prompt/model/tool/retrieval change can ship | Intended workflow in [PRD scenarios](../product.md#narrow-workflow-and-acceptance-scenarios). | S: a recent decision, unresolved uncertainty and action taken. O during later authorized use would be needed for actual decision value. |
| Current alternative: manual transcript/backend comparison | Explicit hypothesis in PRD, not a documented customer practice. | S: actual tool names or categories, manual steps, native evaluations, satisfactory alternatives, or no review. Do not assume manual work. |
| Recurring cost or consequence | No measured customer frequency, review time, delay or incident cost. | S: last-event effort, range and recurrence; separate logged values recalled by the participant from guesses. Later measurement needs its own scope. |
| Preparation burden: reviewed cases plus baseline/candidate exports | [PRD export cost](../product.md#agreed-constraints-and-proposed-scope) and [success hypotheses](../product.md#meaning-of-success). No customer export-effort measurement. | S: availability, permissions, owner and estimated effort. Estimates cannot establish a workable importer or net time savings. |
| Price: $29–$99/team/month or one-time paid setup | Unselected planning hypotheses in PRD. No established payment, repeat use, buyer or procurement path. | S: current spending, buying process and evaluation conditions before price reaction. Interest is not willingness demonstrated by payment. |
| Fixed synthetic comparison works within its reviewed bounds | O, synthetic setting: [PR43 acceptance/R1–R3 resolution](https://github.com/Himanshu-singh04/releaselens/pull/43#issuecomment-7352058008), [merge](https://github.com/Himanshu-singh04/releaselens/commit/cef1135f37286d2d7934023f02a81e9cf07187dd), [main CI](https://github.com/Himanshu-singh04/releaselens/actions/runs/47036338104). Coordinator verified 80 tests, ten processes and real delayed return. | Software evidence only. No customer imports, report publication, package or qualified customer workflow follows. |
| A blind agent reader could explain regression and coverage loss | O, agent/synthetic setting, in the linked PR43 acceptance record. Exit semantics and deeper C05/C06 causes remained unclear; count/alignment and verbosity concerns remain. | Human uncoached interpretation may test comprehension. Neither agent nor participant comprehension proves decision value or demand. |

The [approved CD1 basis](https://github.com/Himanshu-singh04/releaselens/pull/43#issuecomment-7367949826)
summarizes the existing readiness/research records: interviews, repeat customer use and payment
are not established. This packet adds no market survey or prospect research. Public signals,
positive answers and proposed numerical thresholds cannot fill those gaps.

**Historical status:** PRD statements that runtime/tests and T1 enforcement are unperformed
predate the completed synthetic work linked above. The [merged guide](../synthetic-demo.md)
also retains its earlier pending-review wording; PR43's later acceptance controls that status.
Customer requirements, M0/storage/runtime gates and historical ADRs retain their meaning.
This packet tests the commercial question before proposing another feature slice.

## A2. Proposed screening for three unrelated teams

For a later authorized round, seek at most **three completed interviews, one per unrelated
team**. Unrelated means distinct organizations with separate release decisions and budgets;
two teams under one organization or consultant describing the same client count as one.
The founder would check this privately without putting identities in this packet.

Proposed eligibility: hands-on engineer maintaining a support agent, or support/policy lead
who directly participated in a release decision about a policy, prompt, model, retrieval
corpus or tool change within the last 90 days. Ask for a general description; no proof files.
The 90-day window is a recall aid, not a validated market segmentation rule.

Proposed screening questions, only after contact authorization:

1. What is your role in reviewing changes to a support agent?
2. When did you last help decide whether such a change could ship? What kind of change?
3. What do you use to make that decision? How well does that process work for your team?
4. Is your release decision and budget independent of the other team(s) in this round?
   The founder checks overlap privately; do not disclose other participants' identities.
5. Can you discuss the process in general terms without customer or confidential material?

Include **at least one team that says its current tools/process work well**. Satisfaction
is useful counterevidence, not an exclusion. Seek variation in existing evaluation methods;
do not recruit only people who already like the concept or share a known complaint.

Ineligible: no direct role in a recent relevant decision, only hypothetical interest,
duplicate organization, or discussion requires confidential records. If no eligible recent
event emerges, end politely rather than demonstrate the concept to create interest.
Inconclusive: consent withdrawn, insufficient recall, shortened interview, unknown overlap,
or inability to discuss the decision safely. Missing a satisfied team or filling fewer than
three slots makes the intended comparison incomplete; report the gap, do not silently replace
the criterion or expand the cap. Three teams cannot represent a market.

## A3–A5. Facilitator's 25-minute script

Read only the prompts; use the notes to keep the conversation neutral. Record negative
answers and uncertainty with the same care as positive answers. Skip optional probes when
time runs short; mark skipped fields unknown. Do not compress the uncoached exercise into
an explanation. Screen eligibility before the interview under the later approval.

### 00:00–02:00 | Consent and most recent event

Use the approved, completed consent language in A7. Ask permission before taking notes.
Then: “Think of the most recent change to your support agent where you helped decide
whether it could ship. What changed, and what decision did you make?”

If no concrete event is available, mark inconclusive and end. Do not show the demo first.
Ask for descriptions only. Interrupt and redirect if names, order identifiers, transcripts,
screenshots, exports, credentials or other customer records enter the discussion.

### 02:00–07:00 | Reconstruct the decision and current alternative

- “Walk me through what you did, from the proposed change to the release decision.”
- “What tools, checks or people did you rely on? What did each tell you?”
- “What worked well? What, if anything, was still uncertain when you decided?”
- “What happened next? Was the decision revisited, or did it hold?”

Probe the participant's words. Do not supply a missing workflow or suggest that their
evaluation tools must be insufficient. Ask about backend checks only if their account
raises action verification; do not presume transcript comparison.

### 07:00–10:00 | Frequency, cost and ownership

- “How often have you made a similar decision recently? What period are you counting?”
- “Roughly how much effort did this last review take, and by whom? How did you estimate it?”
- “What consequence, if any, came from that effort or remaining uncertainty?”
- “Who made the final release decision? Who could approve spending on a different process?”

Do not convert a recalled delay into lost revenue or multiply an uncertain estimate into
an annual savings claim. Note “no meaningful cost” and satisfactory existing checks.

### 10:00–14:00 | Uncoached synthetic exercise

Share **only** the [participant exercise](cd1-participant-exercise.md) and its linked static
capture. Keep this facilitator document and the demo guide out of the participant's view.
Read the short opening on that page, then allow about one minute to inspect the capture.
Ask its three questions. Do not identify case IDs, explain unknown, define exits or point
to an answer until the first response is complete. Avoid praise that cues a correct answer.

Record the initial explanation, confusion, search behavior and inability to answer as O
within this synthetic exercise. Distinguish a verbatim permitted note from a paraphrase.
If asked for help: “Please say what you can tell from this output and what you cannot.”
If explanation is needed to continue, mark the remaining responses **coached**, with the
intervention and time. Do not overwrite the first response or score coached answers as initial.

### 14:00–16:00 | Explanation and decision relevance

Use the facilitator key below, including the exit contract, after preserving the first
response. Ask: “Thinking back to your recent decision, would any information here have
changed what you did, or would your existing checks already cover it? What action, if any,
would change? What else would you need before trusting that action?”

This answer is S about a hypothetical application of synthetic information, not observed
decision change. Ask what would make the output irrelevant or misleading. Keep comprehension
and decision relevance in separate fields; do not infer the latter from correct case labels.

### 16:00–19:00 | Evidence preparation and effort

- “How do you obtain the evidence used in your current review? Who prepares it?”
- “For comparable baseline and candidate cases, what is already available and what is missing?”
- “Who could permit exports? What privacy, policy or access restrictions would apply?”
- “What work would be needed to prepare reviewed cases and comparable evidence? Who would do
  it, and what effort range would you estimate? What part is unknown?”
- “What result would make a trial worth that preparation? What would make it not worth it?”

Descriptions only; do not request or accept an export, sample, upload or account access.
Separate estimates from work measured in a later authorized study. The current synthetic
tool cannot ingest their evidence; do not imply that a customer trial is available.

### 19:00–23:00 | Existing spend, evaluation, then optional price hypothesis

First: “What does your team already pay for to evaluate or review these changes, if anything?
You can give a category or range, or decline. Is that spend part of another tool?”
Then: “How would your team evaluate a different approach? Who would decide, what would they
need to see, and what budget or procurement steps would apply? What would it replace, if anything?”

Only after those questions, if time and context permit: “We have an untested planning
hypothesis of $29–$99 per team per month for a supported local tool, or a one-time paid
setup whose amount has not been set. These are not offers or selected prices. How, if at all,
would your team evaluate those possibilities? What would rule them out?”

Do not ask for a promise, sale, payment or preferred tier. Mark whether the price prompt was
shown, skipped or declined. A favorable answer is a price reaction, not payment evidence.

### 23:00–25:00 | Counterevidence and close

“What have I misunderstood? What is the strongest reason to keep your current approach?
What question should we resolve before considering more work?”
Summarize the participant's account neutrally and invite corrections. Reconfirm the approved
note/deletion arrangement. Do not schedule a trial, seek referrals or request materials.

## A4. Facilitator-only key and static provenance

Reveal after the initial response:

- C01 unchanged; **C02 regression**, C03 improvement. Candidate: 2 pass, 1 fail, 5 unknown;
  evaluated case/assertion coverage **3/8**, versus baseline 8/8. C04–C08 show coverage loss,
  including missing C07 and changed-definition C08. Unknown is not pass.
- A request or a success claim does not verify a business effect. Empty unknown citations
  do not provide deeper causes; do not invent them. Context is not observed assertion evidence.
- The retained process **exited 1**: a complete ordinary comparison whose candidate failed.
  **Exit 4 means operational failure**, including observed expiry. Even visible output or a
  complete footer does not establish successful completion; inspect the actual process exit.
  No exit4 capture is being presented as this ordinary run. [Guide contract](../synthetic-demo.md)
  covers the other exits and best-effort/partial-output limits. No hard deadline follows.

The prior blind agent reader understood regression/improvement/coverage loss but could not
infer exit1 semantics from output alone or C05/C06 deeper causes from empty citations.
Count/alignment and verbosity concerns remain. Preserve similar confusion rather than
coaching it away or claiming perfect usability. Human comprehension would still not establish
whether this would change a real decision, reduce effort, attract repeat use or earn payment.

[Static capture](assets/cd1-ordinary-1.txt) is a **verbatim retained synthetic stdout example**,
not a newly run demo, customer evidence or persisted application Report. No new rendering,
truncation, elapsed-time normalization or corpus change produced it. Source:
`artifacts/t2/session2/processes-1/children/ordinary-1/` (review evidence outside Git).

| Bound item | Bytes | SHA256 |
| --- | --- | --- |
| stdout and committed static copy | 17178 | `c8d0e5ebedd78fbe99e2609d62b1529c5a16c7d903bc1dc9ba5d9981b9e50376` |
| stderr, retained empty | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| result.json, retained process record | 3510 | `caf6eb25b327a58b03ed2e7a3291d8d031624a3f2357f05d856c5964bb01d7ec` |
| merged demo guide | 6442 | `e1bb921ea076836e8ff38737c110dc79a7d64ac894e5694901f603f048bcbef2` |

Source head `abfcd6a509f881826370561b3b3865bed0bb1264`; merged base
`cef1135f37286d2d7934023f02a81e9cf07187dd`, identical tree
`e956d8f91b5c41e9f527643e3e892066fe36de46`. Retained process: stdout17178B, stderr0B,
exit1, parent elapsed121676500ns, no cleanup signals. These are historical observations.
The source record binds input/source hashes; T2 correction seal SHA256
`a66b2c235bbf5e34d5e9ca39798c799b539dd949e9278d4b366d3b4bfffafc81` binds that record.
Public [T2 handoff](https://github.com/Himanshu-singh04/releaselens/pull/43#issuecomment-7351852235)
and later acceptance above provide review context. Do not execute commands from the guide
for this discovery preparation or the proposed static-only round.

## A6. Blank evidence template

This blank form may be committed. **Never fill it with real participant/customer material
in this checkout, on the noowners pendrive, in GitHub or a public PR.** A future founder uses
only the separately qualified, approved private route. Participant codes reduce identifiers;
they do not make notes anonymous. Do not retain company/person/contact names in this form.

```text
Participant code:
Consent status (notes permitted / declined / withdrawn); approved consent version:
Eligibility and unrelated-team check (yes / no / unknown):
Role category; direct involvement:
Satisfied with current approach (yes / no / mixed / unknown):
Recent event (general change category, approximate recency; no identifiers):
Current alternative and what works well:
Frequency and period counted:
Last-event effort/consequence; estimate basis and uncertainty:
Unresolved gap, or explicit absence of a gap:
Release decision owner role; actual decision taken:
Initial uncoached explanation; observed confusion or negative reaction:
Facilitator intervention/time; coached response kept separately:
Exit contract explained; remaining uncertainty:
Decision that might change, or none; extra evidence needed (self-report):
Evidence availability and export-permission role/restrictions:
Estimated export/preparation effort range, owner and unknowns:
Measured preparation work (not measured in this round):
Current spending/category (may decline):
Buyer role, evaluation condition and procurement steps:
Price prompt shown/skipped/declined; reaction (not a commitment):
Counterevidence / strongest reason to keep current tools:
Unresolved questions; skipped prompts; eligibility/consent interruptions:

Evidence entries (repeat as needed):
  Entry ID:
  Label O / S / I:
  Setting: initial synthetic exercise / coached exercise / past-event account / other:
  Observation or account; quote/paraphrase marker:
  For I: supporting O/S entry IDs, uncertainty and competing explanation:

Proposed disposition: continue / narrow / stop / inconclusive:
Supporting and contradicting entry IDs; rationale:
Approved records route identifier (no credentials or access links):
Retention deadline, deletion owner and deletion/withdrawal completion status:
```

### Proposed decision rules, frozen before contact

Apply only to whether to **request another bounded learning step**. No rule approves a
build, pilot, price or outreach extension. Write team-level evidence and counterevidence
before counting; mixed or missing fields are unknown, not positive.

- **Continue to a request:** among three eligible unrelated teams, at least two independently
  describe a recent unresolved release decision despite existing tools, a concrete action
  that comparable evidence might change, and preparation they judge feasible. At least one
  identifies a budget-owner role and concrete evaluation condition. Report satisfaction and
  contrary accounts alongside this result. This is a proposed self-report filter, not demand proof.
- **Narrow:** specific counterevidence limits the plausible job, role, evidence type or change
  category, or preparation seems greater than benefit. Document the narrower hypothesis and
  its contradictory cases; request review before a new round. Do not build an adapter to rescue it.
- **Stop this hypothesis:** after a complete eligible round, existing approaches leave no
  concrete unresolved decision, no participant describes a plausible action change, or all
  describe unacceptable/impermissible preparation. Good comprehension or polite praise cannot
  override this. A finding against this small sample is not proof about the whole market.
- **Inconclusive:** fewer than three eligible unrelated teams, missing satisfied-user inclusion,
  absent consent, poor recall, skipped key sections or conflicting evidence that cannot support
  the other dispositions. Stop at the cap/end date; do not count missing answers or recruit more
  without approval. Explain what remains unresolved.

Apply consent/eligibility/completeness first, then stop conditions, then continue, then narrow
only with a specific supported revision; otherwise inconclusive. A single negative case may
still expose a critical permission or effort barrier; preserve it even if counts favor continue.
Three conversations and the proposed 2/3 and 1/3 cutoffs cannot establish market fit, repeat
use, time savings or payment. Those require separately authorized observed use and commercial
evidence. PRD's later two-revision/two-week pilot and usability targets remain unadopted proposals.

## A7. Later execution request, to be completed and approved separately

**Current status: not authorized.** Coordinator must return a completed request to the founder;
unfilled fields are blockers. Do not select a records location merely because it is available.

| Required decision | Proposed bound / field to complete before approval |
| --- | --- |
| Named recipients and channel | Founder supplies a private, approved list and exact channel; no names/contact details in this packet or public PR. Coordinator verifies the approved list binding without copying personal data here. |
| Contact/interview cap | At most 6 distinct eligible-team invitations, one initial message each, no follow-ups/referral requests; at most 3 completed 25-minute interviews, one per unrelated team, including at least one satisfied team. Declines/nonresponses do not permit exceeding the cap. |
| Calendar window | Proposed maximum 14 calendar days from approved start. Founder/coordinator must fill exact start and end date/time/timezone before approval. No automatic extension. |
| Responsibilities | Proposed: founder selects recipients, sends approved invitation, handles consent, facilitates and keeps/deletes notes. Coordinator reviews this packet and seeks approval. Agent receives no accounts, sends no messages, schedules nothing and receives no participant records under this proposal. Any expanded agent access needs explicit new scope. |
| Materials | This script, isolated participant page and verbatim static capture; descriptions only, no recordings, customer artifacts, live demos, installs or trials. |
| Records qualification | Name a private route, access list, custodian, confidentiality/access controls, backup treatment and deletion method. Verify suitability before approval. Actual participant/customer records stay off the noowners pendrive, GitHub and public PRs. None is selected here. |
| Retention/deletion | Propose deletion of raw notes and identity mapping within 14 days after the round ends, sooner on withdrawal. Complete an exact deadline, owner, withdrawal contact route and verified deletion method including backups; if that cannot be honored, revise the request before consent. |
| Reporting | Founder may request a separately reviewed, non-identifying aggregate summary only after records handling is approved. Participant-code notes and quotes do not belong in GitHub by default. No publication consent is presumed. |
| Stop and return | End at cap/end date; stop a conversation on refusal/withdrawal or confidential disclosure. Founder uses the approved handling/deletion route for accidental material; do not forward it to an agent or repository. Coordinator requests any further step separately. |

Draft consent language, **complete bracketed fields after route qualification, before use**:

> We are learning how teams decide whether support-agent changes can ship. This optional
> conversation lasts up to 25 minutes and includes a fixed synthetic example. It is not a
> product trial or sales offer. Please describe your process without names, customer records
> or confidential details. We will not record audio, video or screenshots. With your permission,
> [named founder/custodian] will take brief participant-code notes for [approved purpose],
> accessible only to [approved people] through [qualified private route], and delete them by
> [exact date and method, including backup treatment]. We will not place your notes or customer
> material on the development pendrive, GitHub or public PRs. You may skip questions or stop.
> To withdraw notes before deletion, use [approved private contact route]. Is it okay to
> proceed and take those notes?

If consent is declined, do not take interview notes or proceed with the exercise. The founder
can track only the minimal consent/cap administration allowed by the separately approved route.
Approval of CD1 preparation and any documentation merge does not authorize any of these actions.
