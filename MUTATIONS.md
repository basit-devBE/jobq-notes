# jobq mutation catalogue

Each row is a bug to plant in a clean copy of jobq, one at a time. Run `make test` (or `mutate.py`) and record which tests fail. A good suite fails on every one. The last column names the spec question (Q) or step test that should catch it.

| ID | Mutation | Should be caught by |
|---|---|---|
| J1 | Drop `FOR UPDATE SKIP LOCKED` AND the UPDATE `state = available` re-check (either alone is masked by the other) | Q3 race test |
| J2 | Complete without the `lease_token` guard | Q5 fencing test, crashtest |
| J3 | Reaper ignores `lease_until` (reaps every running job) | Q3, crashtest |
| J4 | Heartbeat never extends the lease | 2b lease test |
| J5 | Off-by-one: discard at `attempt > max_attempts` | Q7 |
| J6 | Backoff without the cap (or exponent off by one) | backoff unit test |
| J7 | NOTIFY outside the transaction (fires before commit) | Q6 |
| J8 | Fetch ignores `run_at` | Q4 |
| J9 | Fetch orders by id only (no priority) | Q11 |
| J10 | Unique done by SELECT then INSERT instead of ON CONFLICT | Q8 concurrent test |
| J11 | Periodic tick without the `last_tick < $t` guard | Q9 |
| J12 | Producer fetches `LIMIT n` ignoring busy slots | Q10 |
| J13 | Shutdown leaves cancelled jobs `running` | Q12 |
| J14 | Panic not recovered | 1c panic test |
| J15 | Heartbeat not fenced on lease_token (or never cancels lost jobs) | Q5 context-cancel test |
| J16 | Lease expiry does not count as an attempt | Q7 |
| J17 | Shutdown release counts the attempt | Q12 |
| J18 | Advisory lock taken on a pooled connection | Q9 with leader killed |

## Phase 2 (spec v3, e7eda05)

| ID | Mutation | Should be caught by |
|---|---|---|
| J19 | Finisher batch not fenced per row (one stale token blocks or overwrites the batch) | Q13 mixed-token test |
| J20 | Finisher drops results when a batch write fails (no retry) | Q13 outage test |
| J21 | Slot freed before the result is written | Q10 / slot test with batching |
| J22 | Heartbeat cancels a job whose result is queued (false lease lost) | 5a warning test |
| J23 | Token bucket refill uses now() not clock_timestamp(), or no greatest(0, ...) | 6a refill unit test (refilled_at later than t) |
| J24 | Tokens subtracted before claiming (not the number claimed) | Q14 lower bound |
| J25 | Rate-limit fetch not locking the queue row (two producers both spend the same tokens) | Q14 upper bound with 3 clients |
| J26 | Fetch does not skip expired rows | Q15 |
| J27 | Snooze / lease-expiry retry past expires_at not discarded | Q15 retry cases |
| J28 | SetProgress not fenced on lease token | Q16 |
| J29 | Attempt span not parented to the stored traceparent | 8a exporter test |
| J30 | Dependent released by reading dependency states in the same statement (snapshot bug) instead of pending_deps | 9b diamond-in-one-batch test |
| J31 | pending_deps decremented without locking/ordering | 9b concurrent completions |
| J32 | Insert counts open deps without FOR KEY SHARE and no promotion safety net | 9b insert-races-completion test |
| J33 | Cascade cancel missing on reaper/expiry paths | 9c cascade tests |
| J34 | JobRetry of a job with deps goes to available | 9c retry test / Q17 |

## Phase 3 (spec v4, section 10)

| ID | Mutation | Should be caught by |
|---|---|---|
| J35 | Global-limit fetch counts running jobs without the queue row lock (two fetches share the spare capacity) | Q19 / two-clients-at-once test |
| J36 | Global limit ignores jobs claimed in the same fetch (claims free slots, not global_max - running) | Q19 |
| J37 | Key limit checks each key's running count but not the jobs claimed for that key in the same fetch | 10b single-fetch test |
| J38 | Key-aware fetch takes LIMIT n oldest jobs then filters (head-of-line blocking) | Q21 |
| J39 | Fair mode orders by job age instead of key last_started_at | Q22 order A,B,C |
| J40 | Fair mode lets fairness beat priority | Q22 priority part |
| J41 | Long-poll fetch does not release claimed jobs when the client disconnects | 11a disconnect test |
| J42 | Remote result not fenced on lease_token (or skips the finisher's row match) | Q23 |
| J43 | result_lease_token set by the reaper/release paths (reaped token gets already_done) or not set on retry/snooze outcomes | Q23 |
| J44 | Worker token compared with == / missing on one route | Q25 (per-route 401 test) |
| J45 | COPY path skips jobq_insert notify or sends it outside the transaction | Q26 |
| J46 | COPY path returns ids out of input order | Q26 |
| J47 | COPY path used for a batch containing a unique key | 12a fallback test |
| J48 | Archive DELETE does not repeat the state/age predicate (a job revived by JobRetry gets archived) | Q27 hook test |
| J49 | Archive moves a final job that a pending job still depends on | 12b cleaner guard test |
| J50 | Partition dropped by its start bound instead of its end bound (drops a partition with young rows) | Q28 |
| J51 | Plain fetch has no limited-queue guard (stale producer ignores a new global/key limit) | 10a limit-set-while-running test |
| J52 | Running count taken inside the locking SELECT (pre-lock snapshot) | Q19 deterministic race test |
| J53 | JobGet checks archive then live in two statements | Q27 |
