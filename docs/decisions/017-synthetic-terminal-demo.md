# T2: fixed synthetic terminal implementation

2026-12-02; GPT-6 Astra (`gpt-6-astra`, OpenAI, high) / OpenCode.
Status: implemented and worker-tested; independent acceptance pending.

## Authority

Founder **“Approve T2”** authorizes [issue42](https://github.com/Himanshu-singh04/releaselens/issues/42)
and the complete [A1–A6 briefing](https://github.com/Himanshu-singh04/releaselens/pull/41#issuecomment-7349283042),
SHA256 `c4894068cf272c5308a55040edb412f55ddeb390e0bbf711e86dd7b9ceacbaf1`.
[Authorization](https://github.com/Himanshu-singh04/releaselens/pull/41#issuecomment-7349380939)
is implementation permission, not approval of the resulting PR. Base is merged
T1 `25ee7e82c7ac3eb26d01897d02318adaa6aa735d`.

[Decision016's full clause](016-synthetic-demo-timeout.md#exact-adopted-t1-clause)
still governs. T1 was documentation-only; its historical records are unchanged.
T2 supplies the separately approved executable controls, not a new timeout policy.

## Implementation choice

One no-argument [entry](../../scripts/synthetic_demo.py), one private
[terminal adapter](../../releaselens/terminal.py), standard library and retained
rfc8785 only. Contract/evaluator/comparison, four B2 JSON files, encoder and 59
existing product tests are byte-identical. No alternative evaluation or Result
schema. The adapter calls Contract then comparison with explicit `b4-test-v1`.

The [guide](../synthetic-demo.md) freezes command, grammar, diagnostics, exact
bounds, clock granularity and normal/fatal exits. Result identity and each
determinate citation's actual run observation/entity selectors are checked before
writing. Equal-content aliases are not observed references. Context is distinct.
One immutable deadline includes initialization after earliest clock acquisition;
expiry checks wrap successful and exceptional returns. Pure fixed-input stages
remain indivisible. The output is prepared before unbuffered bounded writes.

## Observed evidence and unobserved limits

Oracles in [terminal tests](../../tests/test_terminal.py) were written before
implementation execution, using the unchanged independent B4 paper oracle and
B2 encoding recipe. Full output is compared, not only printed hash equality.
`artifacts/t2/` retains all attempt snapshots, commands, sanitized environments,
streams, inventories and process records outside Git. Hosted controls use the
existing pinned toolchain; hosted results do not qualify the exact Mac runtime.

First real process suite: ten ordinary exit1 runs, parent elapsed
0.120673708–0.122648750 seconds; each received 17178 bytes and no stderr.
Partial drain also completed; closed reader returned E_IO/exit4.
Delayed-return child: release/drain at parent 61.01313575 seconds, reaped at
61.044248459 seconds, expiry observed 0.975580958 seconds past its immutable
deadline. It accepted/parent received exactly the 80-byte heading and discarded
all later normal lines; E_LIMIT/exit4 was observed, with no cleanup signal.
Measured cleanup interval was 78292 ns. Ordinary accepted-byte counts are unknown
separately from parent receipt; child adapter-return accounting exists for the
delayed experiment. These measurements do not bound all future scheduling/I/O.

Retained clock: `mach_absolute_time()`, monotonic true, adjustable false,
resolution `4.166666666666666e-08` seconds. Nondecreasing samples and an ordinary
wait passed; only a disposable child was stopped/resumed, observed interval
0.205568083 seconds. Fake-clock tests separately cover frozen sleep accounting
and overshoot. **System sleep remains unobserved.**

Primary sources (bytes/hashes retained under `artifacts/t2/clock-sources/`):

- [Python3.14 time](https://docs.python.org/3.14/library/time.html): macOS monotonic
  uses `mach_absolute_time` and `mach_timebase_info`.
- [CPython v3.14.10 pytime.c](https://github.com/python/cpython/blob/v3.14.10/Python/pytime.c):
  actual clock implementation and resolution conversion.
- [Apple clock_gettime manual](https://github.com/apple-oss-distributions/Libc/blob/main/gen/clock_gettime.3):
  `CLOCK_UPTIME_RAW` is equivalent after conversion to `mach_absolute_time` and
  does not increment during system sleep. Thus no elapsed wall-time-across-sleep
  guarantee follows; the unobserved control remains explicit for coordinator review.

The initial host-Python source-retention request failed certificate verification;
the existing system curl then fetched with default TLS verification. No trust,
runtime or authentication configuration changed. This source-fetch failure is
retained separately from successful target tests.

## Delivery and remaining gates

The draft PR handoff binds exact head/base, complete checks and failures, A1–A6,
source/runtime identities, evidence seal, preservation mappings, allocation and
provider-history cutoff. First session is charged 3600 seconds from
14:58:40.501621Z, absolute deadline 15:58:40.501621Z, delivery reserve from
15:53:40.501621Z. Any correction needs separate coordinator dispatch within the
reserved single 3600-second session. Historical clocks remain closed.

Independent coordinator Standards/Spec/runtime verification and blind read-only
output triage are pending, not author self-acceptance. Stop for that review.
No customer/path import, Store, persisted Report, native-storage qualification,
package, outreach, AI or next task follows. Customer hard-deadline/privacy/binding/
fatal-marker obligations stay unmet; D1–D3/customer D4 remain unadopted and
M0/M1–M4 incomplete. No new hosting, inference, dependency or service spend.
