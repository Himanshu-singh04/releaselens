# Fixed synthetic terminal demo

**An ordinary complete run exits 1: the bundled candidate fails. Exit 4 is an
operational failure, including observed timeout. Always inspect the process exit.**

From the reviewed checkout, with the already retained runtime:

```sh
/Volumes/AIWorkspace/caches/releaselens/b1e-offline-validation/venv/bin/python -I -B scripts/synthetic_demo.py
```

No arguments, install, credentials, network or input selection. The three fixed
`fixtures/b2/{suite,baseline,candidate}.json` files are located relative to the
checkout, independently of cwd. Their exact bytes are pinned before Contract
validation. This command is the approved synthetic exception, not a customer
importer, Report writer, package or business-effect verifier.

## Reading the output

The ASCII/LF display contains a synthetic heading, `SUMMARY`, two `COUNTS` lines,
the eight-row `CASES` table, `SIDE`/`ASSERTION`/`CITATION` details, separately labelled
`CONTEXT`, then `OUTCOME`. Detail and summary payloads are JSON objects. Dynamic
table fields are JSON strings; literal pipes become `\u007c`. Controls, Unicode,
quotes and backslashes remain visibly JSON-escaped; retrieved text is inert.

- Baseline: 7 pass, 1 fail, 0 unknown; candidate: 2 pass, 1 fail, 5 unknown.
- Evaluated case/assertion coverage: 8/8 versus 3/8. Six aligned pairs, one
  regression, one improvement, one unchanged, five incomparable rows.
- C01 is unchanged; C02 regresses; C03 improves. C04–C08 explicitly show **COVERAGE LOSS**, including
  missing C07 and changed-definition C08. Unknown is not pass.
- Each determinate assertion retains its exact observed references and values,
  full hashes, operator and expected value. Unknown citation lists stay empty.
  C08 hostile text and current/old policy are context, never invented citations.
- Full Result identity uses unchanged `b4-test-v1`, a synthetic evaluation version,
  not a released package version. Elapsed sample is outside that identity.

Normal exits: candidate fail **1**, otherwise unknown **3**, otherwise pass **0**.
Invalid arguments and input/integrity failures use **2**; operational failures use
**4**. Existing Contract/comparison diagnostics retain their fixed contents.
New diagnostics have `code`, `location` and fixed `message`:

| Code | Message |
| --- | --- |
| E_USAGE | Demo accepts no arguments. |
| E_IDENTITY | Bundled input identity mismatch. |
| E_LIMIT | Demo resource or time limit exceeded. |
| E_IO | Demo I/O failed. |
| E_INTERNAL | Demo failed. |

Clock failure uses `Demo clock failed.`; bootstrap failure uses
`Demo initialization or clock failed.`. Usage identifies the first zero-based
argument index without echoing it. Identity identifies the fixed input/root;
new operational errors use null location. No exception text or traceback is emitted.

## Bounds and timeout meaning

Reads are at most 4096 bytes; each input is capped at 65536 bytes plus a one-byte
overrun probe. Normal prepared output is at most 65536 bytes, each line/write at
most 4096. Rendering validates all citations and Result identity before output.

One `monotonic_ns()` start is taken immediately after the minimal clock import.
Interpreter bootstrap and acquisition of that first clock reading are outside
the measurable interval. All subsequent initialization uses the same deadline,
`start + 60_000_000_000`; `now >= deadline` expires it. Pure Contract calls and the
single comparison (including its hash) are indivisible checked units for these
small pinned inputs. Expiry inside them is observed on return, including an
exceptional return. Separate identity hashing, rendering, reads and writes also
have checks; rendering checks between bounded units. Bootstrap checks before/after
each import, path initialization and entry to normal work, including exceptional
returns, against the original deadline. Its best-effort diagnostic is attempted
once; a successful or exceptional late return latches expiry without repeating or
replacing bytes already accepted by the writer.

Observed expiry latches E_LIMIT/exit4 and suppresses pending normal output.
Unbuffered partial writes continue only from accepted offsets. Zero, invalid or
EAGAIN returns fail rather than busy-loop. A write started before observation may
finish late. Already emitted bytes cannot be retracted; even a complete footer
can precede exit4. Diagnostics and cleanup are best effort. No atomic final
check/write/exit or hard syscall, delivery, cleanup or process-exit bound exists.

On the retained Mac, the clock reports `mach_absolute_time()`, monotonic true,
adjustable false, resolution approximately 41.667 ns. CPython and Apple sources
identify uptime semantics excluding system sleep. **Actual system sleep was not
tested.** Disposable-child stop/resume is not a sleep test or a wall-time guarantee.
See [Decision017](decisions/017-synthetic-terminal-demo.md) for observed controls
and source links. Customer hard-deadline/storage requirements remain unchanged.

## Verification and limits

`tests/test_terminal.py` contains clause-authored grammar/paper oracles, fault and
fake-clock controls; `tests/terminal_processes.py` is a private disposable-child
harness, not a public demo option. `experiments/t2/check.py` is the fresh bounded
host supervisor tied to the authorized T2 clock and retained inventories; an
expired task allowance is not a reproduction authorization.

Ten separately launched ordinary runs produced the independently recomputed
Result hash `sha256:4b2fa360ec5ea33eae2bdb9c37636b643f176b832c20dc5ec8d8e45366c1b1d5`,
each with 17178 stdout bytes, empty stderr and exit1. The first-session handoff
retains exact elapsed samples and raw streams outside Git. A controlled sink
returned after the real 60-second deadline: 80 received/adapter-accepted bytes,
then E_LIMIT/exit4; parent elapsed 61.044248459 seconds. This is a delayed-return
adapter using actual anonymous pipes, not a forced kernel stall.

First-revision coordinator review identified bootstrap, boundary-test and guide
corrections; independent verification of those corrections remains pending. Its
blind reader correctly explained regression, improvement and coverage loss. The
first response retains exit-code, C05/C06 deeper-cause, count/alignment and verbosity
uncertainties. These finite controls are not a human pilot, customer readiness,
native storage qualification, B5 report publication or completion of M0/M1–M4.
