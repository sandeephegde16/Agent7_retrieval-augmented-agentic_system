---
title: "Session 6 - Learnings"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-23T13:22:58.262Z"
tags: []
word_count: 1166
---
The math first
  
  0.1% × 1,000,000 = 1,000 failures/day. That's ~42/hour. ~1 every 90 seconds.

  But agents don't make single calls — they chain them. If a "run" averages 6 LLM calls and each has 0.1%
  independent failure:

  P(success of full run) = 0.999⁶ ≈ 99.4%
  P(any failure in a run) = 0.6%

  At 1M sessions/day, you have 6,000 broken sessions per day. Each one is a user who paid (or your boss's
  customer) and didn't get an answer.

  The failure taxonomy (this is where most people get blindsided)

  When people say "LLM call failed" they usually mean a 500. The actual failure surface is wider:
  
  ┌─────────────────────┬─────────────────────────────────────────┬──────────────────────────────────────────┐
  │    Failure mode     │               Looks like                │         What you saw in our work         │
  ├─────────────────────┼─────────────────────────────────────────┼──────────────────────────────────────────┤
  │ Transient provider   │ 429, 500, 502, 503, connection reset,  │ The Cerebras queue_exceeded we built    │
  │ error                │ timeout                                │ failover for                            │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Schema violation     │ Malformed JSON, missing required       │ Why every Pydantic model has            │
  │                      │ field, wrong type                      │ extra="forbid" + XOR validator          │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Refusal              │ Model returns "I can't help with that" │ Common with safety-trained models on    │
  │                      │  on a benign request                   │ niche content                           │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Truncation           │ finish_reason: length, answer cut off  │ The reason we set max_tokens=2048 not   │
  │                      │ mid-sentence                           │ 256                                     │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Wrong tool call      │ Made-up tool name, wrong arg types,    │ The exact bug Action's art: guard       │
  │                      │ passes art:abc as URL                  │ catches                                 │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Hallucination        │ Syntactically valid JSON, semantically │ Hardest to catch — needs                │
  │                      │  wrong content                         │ eval/grounding, not validation          │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Stale prompt cache   │ Cache hit on old system prompt after   │ Why prompt cache invalidation is a real │
  │                      │ deploy                                 │  concern                                │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Quota exhaustion     │ Provider runs out of capacity mid-day  │ The RouterPool failover ring exists for │
  │                      │                                        │  this                                   │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Silent model swap    │ Provider deprecates a model underneath │ The Cerebras May-27 deprecation in      │
  │                      │  you                                   │ memory                                  │
  ├──────────────────────┼────────────────────────────────────────┼─────────────────────────────────────────┤
  │ Provider-specific    │ Gemini 3 loops at temperature=0        │ Why agent6 pins temperature=1.0         │
  │ gotcha               │                                        │                                         │
  └──────────────────────┴────────────────────────────────────────┴─────────────────────────────────────────┘

  Each of these has a different fix. Retrying a schema violation is wrong — the model will produce the same
  broken JSON. Retrying a 429 is right — wait and try again. Retrying a refusal is dangerous — you might burn
  quota looping on something the model will never answer. You need to classify the error before you retry.
  
  How each failure compounds in agents

  The thing that makes this worse than a normal API call is that agents have state and loops:

  1. A failed call corrupts downstream state. If record_outcome() writes a malformed tool_outcome to memory,
  every future iteration reads the bad memory hit and acts on it. The bug propagates.
  2. A failed call wastes the iteration budget. MAX_ITERATIONS=14. If three iterations fail to schema-validate,
  you have eleven left to actually solve the user's problem.
  3. A failed call still costs tokens. You paid for input tokens on a request that returned nothing useful. At
  scale, your bill is mostly failed calls.
  4. A failed call adds latency. Retry with backoff = +2s, +4s, +8s. Three retries = 14 extra seconds the user is
   watching a spinner.
  5. Failures cascade non-obviously. A truncation in iter 1 means iter 2 sees a partial action result, picks the
  wrong next step, calls a tool with bad args, the tool errors, iter 3 starts over. The original truncation is 2
  iterations behind the visible problem.

  This is the hallmark of agentic systems. In a single LLM call, failures are local. In an agent, failures
  travel.

  What "solving" it actually looks like

  There's no single library. It's a stack:
  
  1. Error classification before retry. Retry transient errors, not schema/refusal errors. Treat schema errors as
   "ask the model to repair its output" (one extra call) rather than "give up."
  2. Provider failover. Multiple providers in a ring, automatic skip on cooldown. The RouterPool in V3 is this
  primitive.
  3. Circuit breakers. If Provider X has 5 failures in 30 seconds, stop sending requests to it for 60 seconds.
  Otherwise you DDoS your own provider during their incident.
  4. Idempotency keys. If a tool with a side effect (write file, send email, charge card) might be retried, you
  need an idempotency key so the retry is a no-op when the original actually succeeded. Agents without 
  idempotency send the same email twice when a 504 happens.
  5. Observability first, fixes second. Per-call logs with status, latency, provider, error class, tokens,
  prompt_hash. SLO dashboards. Failure-budget burn alerts. You cannot fix what you cannot see. This is exactly
  why agent6's tracelog discipline matters.
  6. Failure replay. Record every failed call's exact input. When you fix the prompt, replay the failures against
   the new prompt to verify it actually got better. Without this, you're guessing.
  7. Eval gates in CI. Before a prompt change ships, run it against a frozen eval set of past failures + happy
  paths. Catch regression before users do.
  8. Canary deploys. Roll a new prompt to 1% of traffic for an hour. Watch SLO dashboards. If failure rate
  spikes, auto-rollback. Then 10%. Then 100%.
  9. Graceful degradation. When the LLM is down, can you serve a cached answer? A simpler heuristic? An honest
  "we're having trouble" that doesn't melt your retry queue?
  10. Runbooks and oncall. When the pager goes off at 3 AM, what should the engineer do? Write it down before the
   incident, not during.

  Why this is undersupplied
  
  Most agent tutorials end at "I built a working demo." The demo runs ten times in a notebook with no errors and
  ships to GitHub.

  The gap between working demo and production system is exactly the work above — and almost nothing in current
  frameworks does it for you. LangGraph gives you the orchestration plumbing but not the SRE story. Anthropic's
  Agent SDK is improving but doesn't solve failover, eval, or idempotency. You build that yourself.
  
  This is structurally similar to the gap between "I wrote a Flask app" and "I run a web service at scale." The
  web world figured that out over 20 years (Kubernetes, Datadog, PagerDuty, chaos engineering, SRE books). The
  agent world hasn't. It's roughly where backend engineering was in 2008 — full of people who know the demo and
  very few people who know production.
  
  That gap is what I meant by "the problem to solve." It's specific, technical, expensive when ignored, and
  underserved by tooling. People who learn it now will be very employable in 2027–2030 because everyone deploying
   agents at scale will need them.
  
  The good news: every concept on the list above is a concrete, learnable skill. None of it requires you to train
   a foundation model. It requires you to understand distributed systems, observability, and SRE — applied to a
  new failure surface.