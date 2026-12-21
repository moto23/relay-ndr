# Recovery evaluation

Run from the repository root using Python 3.12 and a local PostgreSQL development database. The runner creates a uniquely named schema, replays each conversation with the shared conversation service and write ledger, then drops that schema. The database role needs schema creation permission. The default classifier and TMS adapter are offline fixtures.

```sh
python -m evals.replay
python -m evals.replay inputs/dellivery_pack_v1.zip
python -m evals.replay inputs/sample_conversations.jsonl --as-of 2026-01-05
```

The official ZIP path validates the published SHA-256 and requires 300 unique cases. A standalone JSONL file is labeled user-supplied. Each line needs `conversation_id`, `brand`, `reason_code`, `language`, ordered `customer_turns` and a `gold` object with an `action`. An empty turn list advances the reminder and handoff timers. The runner never supplies missing confirmations. The date anchor, one-minute simulated timers, permissive fixture brand policy and serviceable pincode set are test inputs. Supply the correct date and repeat `--serviceable-pin` for each authorized fixture pincode when available. The default fixture set contains 411001.

## Scoring and cost

- Action accuracy compares the final observed action with the gold label. Exact accuracy also checks every supplied gold field. Verified address snapshots expose line, landmark and pincode for comparison inside the runner. Re-attempts expose ISO day, relative day offset and slot. Unrecognized gold fields count as failures.
- The JSON report gives numerators and denominators by language and reason, action and field mismatches, unsupported gold fields and execution errors. Timing is median and nearest-rank p95 wall time per case, including database and provider work. Failures remain in the denominator.
- Reported token counts come from provider usage metadata. Output tokens are total less prompt tokens, including metered reasoning where applicable. For estimated USD, pass `--rates path/to/rates.json` with a JSON object keyed by `provider/model` and values of `[input_usd_per_million, output_usd_per_million]`. Missing usage or a missing rate makes the cost estimate null. The rescue proxy counts gold-correct re-attempt, address and prepaid outcomes verified by the fixture. Cost per fixture rescue is null for an empty denominator. Actual delivery rescue and freight savings require downstream evidence.
- The bundled synthetic set exercises workflow plumbing. The classifier reads masked turns and stage without gold labels. `--use-configured-provider` enables inference for a separately authorized run and may incur charges. The TMS remains simulated in either mode. Keep customer files in ignored `inputs/`.

## Phase 5 evidence

The official release asset download returned HTTP 404. **Zero official cases were evaluated.** All 12 bundled synthetic cases matched their exact expected outcome, covering all nine observed outcome labels. English scored 6/6, Hindi 2/2, Hinglish 2/2 and Tamil 2/2. By reason, unreachable scored 4/4, address 3/3, future delivery 2/2, cash unavailable 2/2 and refusal 1/1. Six cases met the fixture rescue definition. The replay used zero external tokens and had zero inference cost. These scores measure deterministic fixture behavior. Live model accuracy and production rescue cost remain unmeasured. [Official pilot release](https://github.com/neeraj0786/aiopen-r2-datasets/releases/tag/dellivery-v1)

## Provider configuration

Pydantic reads the `RELAY_`-prefixed settings from the process environment and the current working directory's `.env`. Run host commands from the repository root. Compose explicitly passes the Gemini and Groq settings into the API service. Verify service configuration using `docker compose config --quiet`; unrestricted configuration output can contain secret values.

Gemini Flash-Lite remains primary. For an authorized two-attempt workflow, set `RELAY_AGENT_ATTEMPTS=2`, `RELAY_GROQ_FALLBACK=true`, and configure `RELAY_GROQ_API_KEY` locally. The default fallback model is `openai/gpt-oss-20b`; choose a strict-schema-capable model through `RELAY_GROQ_MODEL`. With fallback active, the budget is one Gemini attempt and at most one Groq attempt. Quota, timeouts and transient failures qualify. Billing errors, authorization failures and invalid output end the turn through the normal failure path. Both adapters use the same masked input, validated interpretation schema, timeouts and 256-token output cap. [Groq structured outputs](https://console.groq.com/docs/structured-outputs)

The single authorized Gemini smoke used a synthetic masked turn, the selected primary model, no fallback and no retries. The local settings loaded the key and the resolved Compose API value matched it. The provider returned HTTP 402 without a validated classification. No usage or charge was established for this attempt.
