# AGENTS.md — using the NeoMundi Runtime Measurement API as an agent

NeoMundi measures AI executions at runtime. This file states what an agent needs to
know before calling, and what it must not assume. The authoritative contract is the
[OpenAPI document](https://dossier.neomundi.io/api/openapi.json); where this file and that document differ,
the OpenAPI document is right.

Verified 2026-12-27.

## What this API does, in one line

You give it a prompt/response pair your caller already produced; it gives you back a
structured observation of that pair — measured signals, the measurement status and its
coverage, provenance, and an advisory decision.

## Three things that will cost you if you assume otherwise

1. **The decision is advisory.** `governance.decision` is `ALLOW`, `FLAG`, `REROUTE`,
   `HUMAN_REVIEW` or `STOP`. None of these does anything. The API never blocks,
   reroutes or modifies a flow, and a measurement neither certifies an answer nor
   authorises an action. If your orchestration treats `STOP` as an instruction, that is
   your policy, not this API's.
2. **A `null` signal is a measurement outcome, not a zero.** When a signal could not be
   measured it comes back as `null` and its cause is named in `unmeasured_signals` or in
   `measurement.failed_checks`. Do not coalesce it to `0`. Do not average over it.
   `measurement.aggregates_publishable` tells you whether the aggregate may be used at
   all.
3. **`measurement_version` decides comparability.** Two observations produced under
   different measurement versions are not comparable. Read it from `audit` on every
   observation, or from `GET /v1/health` before a run.

## Authentication

Send `X-API-Key`. Keys are self-service at <https://controltower.neomundi.io/welcome>;
the trial includes 500 observations. The key is bound to the integration, **not** to an
end user: there is no delegated-user-identity flow, so you cannot obtain a token scoped
to the human you are acting for. Keys are never accepted in the query string.

The public verification surface needs no key at all: `/v1/rgc/verify/{request_id}`,
`/v1/rgc/schema`, `/v1/rgc/jwks`, `/v1/contracts/{name}`, `/v1/audit/verify/...` and
`/v1/health`.

## Which operations act, and which only read

Every operation in the OpenAPI document carries an `x-agentic-access` block naming its
action class, its consequence, whether it needs a subject, and whether a human should be
in the loop. Read it rather than guessing from the HTTP method.

Two operations deserve care before you run them unattended:

- `POST /v1/govern` consumes one unit of quota and may transmit the submitted texts to
  configured evaluation providers.
- `POST /v1/govern/stream` **delegates your caller's provider credential** and causes a
  billable call at that provider. Do not perform it with a credential you were not
  explicitly granted for the purpose.

Everything else either reads, or — in the case of evidence emission — is idempotent.

## Retrying safely

`POST /v1/rgc/contracts/{request_id}` is idempotent, keyed on `request_id`. Re-emitting
for the same observation with the same payload returns the contract already on record.
Re-emitting with a *different* payload is refused with `409` and the recorded contract is
preserved untouched — the refusal body names both hashes and the URL that retrieves the
preserved one.

For everything else, retry on `429` and `5xx` only:

| you got | do |
|---|---|
| `429 rate_limit_exceeded` | honour `Retry-After`; wait substantially longer than for a `5xx` (60 s is NeoMundi's own production cadence) |
| `5xx` | linear backoff, around 10 s per attempt, up to about 5 attempts |
| any other `4xx` | do not retry — fix the request or the key |

The [error catalogue](https://dossier.neomundi.io/api/errors.json) is the closed set of nine codes, with the
single envelope (`error`, `detail`, `request_id`, `timestamp`) every error uses.

## The two identifiers that are not the same identifier

`POST /v1/govern/stream` returns a **stream** `request_id`. `POST /v1/govern` returns an
**observation** `request_id`. Only the second one works with the evidence and export
operations. Passing the first yields `404 not_found`, and nothing will tell you why.

## Field names are exact

An unknown field is ignored without error. `prompt` sent in place of `llm_prompt` does
not fail — it silently costs you the coherence signal and the aggregate on every request.

Omit `token_count` and `latency_ms` when you did not perform the execution yourself.
There is no honest value for either, and the response reports the omission in
`measurement.absent_runtime_metrics` rather than substituting anything.

## Isolating a campaign

`delta_g` and `baseline.esi_q` depend on the account's previous requests. Send the same
`measurement_context_id` across one campaign and a different one per campaign. Isolation
is requested, never inferred: two campaigns that both omit it share one history.

## Model Context Protocol

The `measure_execution` tool is published as a local MCP connector, listed in the
official registry as `io.github.neomundi-io/measurement`
([repository](https://github.com/neomundi-io/neomundi-measurement-mcp)). NeoMundi does
**not** operate a public hosted MCP endpoint: install the published package, or run the
authenticated HTTP server yourself.

## Everything machine-readable, in one place

[`https://dossier.neomundi.io/.well-known/api-catalog`](https://dossier.neomundi.io/.well-known/api-catalog) — RFC 9727 linkset.
[`https://dossier.neomundi.io/llms.txt`](https://dossier.neomundi.io/llms.txt) — the same ground, as prose.
