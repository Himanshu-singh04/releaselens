# T1: adopted synthetic-demo timeout policy

2026-12-02; GPT-6 Astra (`gpt-6-astra`, OpenAI) / OpenCode, original persistent worker.
Status: **founder adopted T1 on 2026-11-23; this documentation reconciliation awaits review**.
[Issue #40](https://github.com/Himanshu-singh04/releaselens/issues/40) fixes A1–A6 and authorizes
one documentation-only PR from `46d2fa3a2ac24e7d9e8bf819bc49f0ffa2abed18` (merged B4 PR39).

## Authority and scope

The founder replied **“Approve T1”** to the sole concrete
[decision briefing](https://github.com/Himanshu-singh04/releaselens/pull/39#issuecomment-7095985197).
The [adoption record](https://github.com/Himanshu-singh04/releaselens/pull/39#issuecomment-7097389603)
adopts its exact clause and verification impact. Briefing UTF-8 SHA256:
`e29baabc62548e69382cd0012a09d8202257ac264f38cb91d6b6f611e3ab4066`.
Its original “proposed, not adopted” language records the pre-assent state. The later explicit
adoption controls; it authorizes neither terminal implementation nor approval of this PR.

T1 applies only to the fixed, bundled, synthetic terminal demo. It gives up that demo's
guaranteed completion within 60 seconds. Customer hard-deadline, privacy, continuous binding,
fatal-marker and storage requirements remain unchanged and unmet. D1–D3 and customer-product
D4 remain unadopted. No customer evidence may enter the current noowners storage. T1 permits
no customer/path import, Store, persisted Report or publication. M0/M1–M4 remain incomplete.

## Exact adopted T1 clause

The following clause is copied verbatim from the approved briefing:

For the fixed, bundled, synthetic-only terminal demo:

> Start one60-second monotonic elapsed-time budget at the earliest demo application entry,
> before loading/validating the bundled inputs, comparison, Result hashing or rendering.
> Interpreter startup before application entry is outside that measured interval and must
> be disclosed. Never reset or extend the budget between stages. Check for expiry before
> and after each potentially blocking stage and between bounded computation/output chunks.
> The clock and its suspend behavior must be documented and tested on the retained runtime;
> monotonic budget accounting is not a guarantee of real elapsed time across system suspension.
>
> Once expiry is observed, initiate no further normal comparison,rendering,table,Result or
> completion-footer output. Discard any not-yet-emitted normal output; report a fixed E_LIMIT
> diagnostic and return operational exit4 when control permits. Error reporting and cleanup
> are best effort and may themselves be delayed. A step that returns after expiry is a
> timeout even if it produced apparently complete visible output. Never convert timeout or
> resource failure into pass,unknown or a normal comparison exit.
>
> An operation initiated before observed expiry may complete later. Already emitted bytes
> cannot be retracted. A terminal table/footer alone does not establish successful completion;
> the caller must also observe the process outcome. Checks do not make the final check-to-write
> or check-to-exit interval atomic. Cancellation/watchdog signalling is best effort, not a
> guaranteed syscall-return,process-exit,stdout/stderr-delivery or cleanup deadline.
>
> Record measured elapsed time,expiry observation,output acceptance/partial-output state,
> process exit and any overshoot/cleanup latency during verification. Distinguish observed
> events from unknown ones. Do not claim a successful60-second run based only on timer firing,
> a kill request or bytes that precede a later operational error.

For a successful ordinary demo run, normal comparison semantics/exit mapping still apply;
observed elapsed times must be reported. This policy changes timeout semantics,not evaluation,
expected coverage,case eligibility,Result identity or the eight-row oracle. Ten-repeat and
independent explanation requirements remain. Successful later tests establish only their
observed scope; no universal hard-completion or customer-readiness claim.

## Retained counterexamples and lost guarantee

The briefing returns the [B0d deadline conflict](005-adopted-policy-reconciliation.md#retained-guarantees-and-next-gates)
to review using the existing [B0a C4/G8 and interruption analysis](002-storage-protocol.md).
These are reasoned counterexamples, not new executed faults:

1. A process descheduled or suspended before expiry cannot run its timer, observer or signal
   handler until scheduled again, possibly after 60 seconds. A separate watchdog also needs
   scheduling. A kill request does not prove that termination completed by the deadline.
2. A terminal/pipe write can start before expiry and return afterward. A pre-write check
   cannot prevent late delivery, and a post-write check cannot retract accepted bytes.
   Buffering the full table reduces writes but does not make delivery atomic. Nonblocking
   output can address sink blocking; it does not bound scheduling or process exit.

The demo therefore loses the former hard 60-second completion guarantee, including terminal
I/O. T1 requires observed-expiry decisions and honest measurements under the clause above;
it promises no maximum syscall-return, termination, output-delivery or cleanup time.
Finite watchdog tests cannot establish an unconditional hard real-time bound on this host.
B3/B4 suite timings and 300s development supervision did not prove that guarantee and do
not implement T1. This reconciliation adds no platform experiment or external-source claim.

## Old-to-new clause and file trace

Old line numbers below refer to approved base `46d2fa3a2ac24e7d9e8bf819bc49f0ffa2abed18`.
The adopted replacement is the full clause above, not an abbreviated rule in this table.

| Old active clause / historical source | Reconciled location and effect |
| --- | --- |
| Product L61–62: “The original 60-second deadline remains” for the demo | [Product workflow](../product.md#narrow-workflow-and-acceptance-scenarios) links T1's one-budget/observed-expiry rule, lost hard completion and separate customer obligation. |
| Contract L215–216 extends the original deadline to the demo; L283–284 requires independent 60-second enforcement | [Report scope](../evidence-contract.md#proposed-report-shape-and-persistence) and [bounds](../evidence-contract.md#versioning-and-bounds) distinguish T1 from the unchanged customer deadline. Numeric ceilings, schema tables and Result identity stay intact. |
| Testing L86–88 retains all deadline obligations; L148–151 prohibits a demo waiver | [Demo acceptance](../testing.md#synthetic-terminal-demo-acceptance-unperformed) records the complete prospective control set below; [measurement gates](../testing.md#proposed-measurements-and-gates) retain the customer hard deadline and label T1 unperformed. |
| Operations L19–21 retains the demo hard deadline and calls for review | [Synthetic boundary](../operations.md#adopted-synthetic-terminal-boundary) records the adopted outcome of that review, required process/output observations and best-effort limits; customer startup/recovery/storage duties remain unchanged. |
| Roadmap L30–31 retains the demo deadline blocker | [Ordered milestones](../roadmap.md#ordered-milestones) records T1 adoption and the remaining implementation/verification gate; customer milestone exits stay unchanged. |
| SDD L98 denies a waiver; L317–319 applies the original deadline to both scopes; L422 retains the conflict | [Boundaries](../specs/001-mvp/solution-design.md#implementation-boundaries), [runtime/errors](../specs/001-mvp/solution-design.md#error-handling) and [decisions](../specs/001-mvp/solution-design.md#architecture-decisions) distinguish the adopted demo rule from the customer hard deadline. Quality/acceptance text retains customer Q4 and adds unperformed T1 controls. SDD headings and schema tables stay intact. |
| B0d L55–71 retains the demo obligation; B0a L62/L98–106/L153–164/L273/L330 explains G8/C4 and interruption limits | Historical bodies and verification claims remain unchanged. This decision supersedes only their demo-policy status; their counterexamples and unmet customer requirements remain valid. B0–B4 and B1 fixture-specification records describe their original review-time policy/evidence, not a T1 implementation result. |
| README planning navigation | Adds a link to this adopted decision; no broad status rewrite. |

## Prospective verification, all unperformed

The later separately authorized terminal scope must specify independent expectations for
each control below before execution. **No T1 control has been performed by this task.**

- Expiry before load, validate, compare, Result hashing, render and write; between bounded
  computation/output chunks; and after each potentially blocking stage returns. Observe
  fixed E_LIMIT/exit4 when control permits, discard un-emitted output, initiate no further
  normal work/output after observed expiry, and never return partial semantic success.
- Slow/blocked output returning after expiry: retain exact accepted-byte and partial-output
  state, detect timeout on return, suppress remaining normal output even if a full table or
  footer is visible. Exercise the check-to-write race without asserting that pre-expiry
  writes cannot arrive later; retain the non-atomic final check-to-exit limit.
- Full-buffer, partial-write, error and closed-output controls, including best-effort
  diagnostic failure/delay and cleanup/cancellation latency. A footer alone cannot prove
  success. Separate deterministic fake-clock/writer tests from any later authorized real
  pipe/process test. No suspend or kernel-block experiment is authorized here.
- One unchanged deadline across all stages, starting at earliest application entry before
  input loading/validation, comparison, Result hashing and rendering. Disclose excluded
  interpreter startup; document and test the selected retained-runtime clock and suspend
  behavior. Do not infer real elapsed-time guarantees across suspension from monotonicity.
- Independent elapsed/process/output observations: record measured elapsed time, expiry
  observation, output acceptance/partial state, actual exit and overshoot/cleanup latency.
  Distinguish unknown from observed events, including unobserved termination or delivery.
  Timer firing, a kill request or bytes before a later operational error cannot prove a
  successful 60-second run. Report elapsed time for successful ordinary runs too.
- Preserve all eight reviewed rows, including missing/changed cases, both outcomes/deltas/
  reasons, exact namespace-qualified citations, counts, expected-suite coverage and visible
  coverage loss; escape terminal controls. Ten identical comparisons must retain the same
  Result hash, and an independent reviewer must explain regression/coverage loss without
  author interpretation. Record failed explanations. Timeout controls replace none of these.

These controls test only T1's observed behavior. They cannot pass the former hard-completion
oracle, full customer T-08/09 or establish customer readiness. Exact terminal API, output
grammar, chunk bounds, process control and executable tests need a later approved scope.
This documentation assignment grants no runnable command, renderer, local product execution,
installation/repair, native/storage experiment, packaging, service/auth change, outreach or AI.

## Delivery boundary

Host repository/policy checks, cached actionlint, whitespace and full commit/body attribution
verify the documentation delivery. Unchanged required hosted CI may run existing B2/B3/B4
suites; those hosted results are separate from local evidence and do not verify T1. Historical
manifests/raw/runtime evidence and refs remain preserved with exact tracked-doc-only Git
bindings where needed, never a fallback for altered raw/cache files.

The [first T1 admission](https://github.com/Himanshu-singh04/releaselens/issues/40#issuecomment-7307899143)
failed with provider.auth401 before any assistant/tool/edit, actual 2.490372s, charged 1800s
and closed. The separately dispatched final session on 2026-12-02 has its own 1800s clock;
no further correction session remains. Prior B4/earlier clocks stay closed. The PR handoff
records exact checks, source/evidence identities, allocation, actual provider/history events,
cutoff and unaudited closing interval. Stop for independent coordinator review after delivery.
