# jobq: mutation testing

Tools for checking that the test suite of jobq, a Postgres-backed job queue in Go, actually catches bugs. Each tool plants a known bug, runs the tests, records whether they failed, and puts the code back.

| File | What it is |
|---|---|
| [`MUTATIONS.md`](MUTATIONS.md) | 53 planted bugs (J1 to J53): locking, lease fencing, the reaper, retries and backoff, NOTIFY timing, unique jobs, periodic jobs, rate and concurrency limits, fair scheduling, job dependencies, the HTTP worker API, COPY inserts and archiving. Each row names the test that should catch it |
| `mutate.py` | Plants one bug by exact text replacement, runs `go test`, prints `CAUGHT` with the failing tests or `MISSED`, then restores the file |
| `crash-mutate.py` | Plants one or more bugs, builds the `crashtest` binary, runs it for 30 s against Postgres while killing workers, and reports whether the invariant checks failed |
| `examples/crashtest-10m-run.txt` | Output of a 10-minute crashtest run (6 workers, 60,000 jobs, 2 s leases) on a heavily loaded machine: 13,369 jobs were still unfinished after the 2-minute drain, so the run failed check Q1 |

## Usage

Both scripts read `.env.test` from the jobq checkout for the test database URL. Use a clean copy, not your working tree: the file is restored afterwards, but a killed run can leave the bug in place.

```bash
# J28: progress updates not fenced on the lease token
python3 mutate.py ../jobq J28 jobq/progress.go \
  "progress = \$3::jsonb WHERE id = \$1 AND state = 'running' AND lease_token = \$2::uuid" \
  "progress = \$3::jsonb WHERE id = \$1 AND state = 'running'"
# fetch without SKIP LOCKED, under crashtest
python3 crash-mutate.py ../jobq nolock 20261118 jobq/lease.go "FOR UPDATE SKIP LOCKED" "FOR UPDATE"
```

`PKG=./internal/store/...` limits `mutate.py` to one package. A replacement that doesn't match exactly once is skipped, not guessed.
