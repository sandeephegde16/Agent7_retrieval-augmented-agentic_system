---
title: "Building Agentic Systems with LLMs - The four-roles"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-19T10:07:30.209Z"
tags: []
word_count: 2592
---
Notes on Building Agentic Systems with LLMs
  
  1. The four-role decomposition

  When you build an agent that does multi-step work, the same shape appears regardless of the task. Four
  responsibilities:
  
  ┌────────────┬───────────────────────────────────┬─────────────────────────────────────────────────────────┐
  │    Role    │      The question it answers      │                          LLM?                           │
  ├────────────┼───────────────────────────────────┼─────────────────────────────────────────────────────────┤
  │ Memory     │ What is true?                     │ Mostly no (keyword reads). LLM only when classifying    │
  │            │                                   │ new free-form input.                                    │
  ├────────────┼───────────────────────────────────┼─────────────────────────────────────────────────────────┤
  │ Perception │ What do I want to do, and what's  │ Yes — every iteration.                                  │
  │            │ still open?                       │                                                         │
  ├────────────┼───────────────────────────────────┼─────────────────────────────────────────────────────────┤
  │ Decision   │ What's the next move?             │ Yes — when a goal is open.                              │
  ├────────────┼───────────────────────────────────┼─────────────────────────────────────────────────────────┤
  │ Action     │ Do it.                            │ No — pure dispatch.                                     │
  └────────────┴───────────────────────────────────┴─────────────────────────────────────────────────────────┘

  These aren't framework names; they're the recurring shape that falls out when you trace any non-trivial task.
  If your problem doesn't need one (e.g. stateless tasks don't need Memory), drop it. Don't force the pattern,
  recognise it.
  
  Why decompose at all? Because asking one LLM call to do all four jobs at once degrades fast as task complexity
  grows. The model conflates goals, hallucinates state, or pours a long system prompt into a too-small context.
  Splitting the work into four narrower asks keeps each call inside the size and complexity envelope where the
  model is reliable.
  
  2. Typed contracts at every boundary

  The single biggest determinant of whether an agent works: every arrow between roles is a typed Pydantic v2 
  model, not a free-form dict.

  Why this matters:
  - Pydantic validates at construction → bad outputs from one role fail loudly, not silently.
  - Pydantic emits JSON Schema → you hand it to the LLM as response_format and the model is constrained at
  generation time. 
  - Pydantic serialises → you persist state with .model_dump_json() and reload with .model_validate_json().
  - Pydantic types serve as documentation → reading the schema tells you exactly what flows across the boundary.
  
  ▎ Rule: if you find yourself doing result.get("foo", {}).get("bar"), you skipped the contract. Go back and 
  ▎ define it.

  A related rule: never regex over LLM output. If you need to extract structure from a model response, ask the
  model for structured output and validate the parsed dict against a schema. Regex on model text is a sign the
  contract isn't tight enough.
  
  3. The shape of one iteration

              ┌─ memory.remember(user_query)            (LLM, classifier)
              │       writes a durable fact/preference
              ▼
      ┌── for iter in 1..MAX ──────────────────────────────────────┐
      │                                                            │
      │   ① hits          = memory.read(query, history)            │  (no LLM)
      │   ② observation   = perception.observe(query, hits,        │
      │                          history, prior_goals)             │  (LLM)
      │   ③ if all_done  → exit                                    │
      │   ④ goal          = obs.next_unfinished()                  │
      │       attached    = ArtifactStore.get_bytes(...) if attach │
      │   ⑤ output        = decision.next_step(goal, hits,         │
      │                          attached, history, tools)         │  (LLM)
      │   ⑥ if answer    → history += answer-event; continue       │
      │       else       → run action, record outcome              │  (no LLM)
      │   ⑦ history.append(event); prior_goals = obs.goals         │
      │                                                            │
      └────────────────────────────────────────────────────────────┘
              │
              ▼
          final_answer_from(history)

  Key properties worth internalising:
  
  - Memory is read at the top of every iteration, not lazily inside roles. It's a service called by the loop.
  - History grows monotonically. Every iteration appends one event (answer or action). Perception reads history
  at the top of the next iteration to decide which goals became done.
  - Decision returns exactly one of two things: a final answer or a tool_call. Never both. Never narration. A
  validator on the contract enforces this.
  - Action has no LLM. It dispatches the tool call, handles size thresholds, and returns a descriptor. If you
  find yourself adding "intelligence" to Action, it belongs in Decision.

  4. Memory as a typed service
  
  Memory isn't a list of strings. It's a service with explicit read and write methods, each with different cost.

  Reads — three flavors, increasing cost

  ┌───────────────────────────────┬────────────────────────────────────────────────┬────────────────────────┐
  │            Method             │                  What it does                  │          Cost          │
  ├───────────────────────────────┼────────────────────────────────────────────────┼────────────────────────┤
  │ read(query, history, top_k=8) │ Keyword overlap on stored keywords +           │ None                   │
  │                               │ descriptor tokens                              │                        │
  ├───────────────────────────────┼────────────────────────────────────────────────┼────────────────────────┤
  │ filter(kinds=, goal_id=,      │ Structured filter                              │ None                   │
  │ recent=)                      │                                                │                        │
  ├───────────────────────────────┼────────────────────────────────────────────────┼────────────────────────┤
  │ relevant(query, top_k=5)      │ LLM-scored relevance                           │ One LLM call (used     │
  │                               │                                                │ rarely)                │
  └───────────────────────────────┴────────────────────────────────────────────────┴────────────────────────┘
  
  Pure-Python keyword search is enough for most agents at student scale. Hybrid retrieval (BM25 + vector +
  reciprocal rank fusion) is a later upgrade behind the same interface.

  Writes — two flavors
  
  ┌──────────────────────────────────────┬───────────────────────────┬───────────────────────────────────────┐
  │                Method                │           When            │                 Cost                  │
  ├──────────────────────────────────────┼───────────────────────────┼───────────────────────────────────────┤
  │ remember(text, source, run_id)       │ Free-form input from the  │ One classification LLM call (pinned   │
  │                                      │ user or world             │ to a reliable model)                  │
  ├──────────────────────────────────────┼───────────────────────────┼───────────────────────────────────────┤
  │ record_outcome(tool_call, result,    │ After every tool dispatch │ None — the kind is tool_outcome by    │
  │ artifact_id)                         │                           │ construction                          │
  └──────────────────────────────────────┴───────────────────────────┴───────────────────────────────────────┘

  The asymmetry is load-bearing. Spending an LLM call at write time (classify, extract keywords, structure the
  value) makes all future reads cheap and deterministic. Without it you'd be doing LLM-scored retrieval on every
  iteration — slow and expensive.
  
  Kinds of memory items

  - fact — durable observed truth ("X's birthday is 2026-05-15")
  - preference — user-stated or inferred preference ("prefers morning meetings")
  - tool_outcome — record of one tool dispatch
  - scratchpad — run-scoped working note (often unused; small fiction)

  These map cleanly to later three-tier memory architectures (factual / preference / episodic stores). The
  interface stays the same when the backend grows.

  5. Artifacts: a parallel store for raw bytes

  When a tool produces a large payload (web page, downloaded file, video frame), the bytes don't go into a memory
   item — they go into a content-addressable artifact store. Memory holds only a handle (art:<sha256-prefix>).

  ┌─────────────────────────────────────────────────────────────────┐
  │  MEMORY                  ◄── holds handles ("art:09ff...")      │
  │  PERCEPTION              ◄── sees handles in memory hits        │
  │  DECISION                ◄── sees bytes only when attached      │
  │  ACTION                  ─►  writes bytes via ArtifactStore.put │
  └─────────────────────────────────────────────────────────────────┘

  Why this split:

  - Context economics. A 250 KB page in every prompt is a budget killer. Most iterations don't need the bytes;
  the descriptor is enough.
  - Deduplication. Identical fetches hash to the same art: handle. No duplicate storage.
  - Auditability. Bytes are persisted on disk and can be inspected post-hoc independently of agent state.

  A size threshold (e.g. 4 KB) decides inline-vs-store. Below threshold → return text directly. Above → write to
  artifacts, return a short descriptor.

  6. State: durable vs transient
  
  ┌───────────────────┬────────────────┬───────────────┐
  │       Thing       │ Where it lives │   Lifetime    │
  ├───────────────────┼────────────────┼───────────────┤
  │ state/memory.json │ disk           │ forever       │
  ├───────────────────┼────────────────┼───────────────┤
  │ state/artifacts/  │ disk           │ forever       │
  ├───────────────────┼────────────────┼───────────────┤
  │ hits              │ RAM            │ one iteration │
  ├───────────────────┼────────────────┼───────────────┤
  │ prior_goals       │ RAM            │ one run       │
  ├───────────────────┼────────────────┼───────────────┤
  │ history           │ RAM            │ one run       │
  ├───────────────────┼────────────────┼───────────────┤
  │ attached          │ RAM            │ one iteration │
  ├───────────────────┼────────────────┼───────────────┤
  │ run_id            │ RAM            │ one run       │
  └───────────────────┴────────────────┴───────────────┘

  ▎ Rule: if it lives in state/, it survives across runs. If not, it dies when the function returns.

  This split is what makes "persistent memory across runs" actually work. The Python objects of the previous run
  are gone, but the JSON on disk is still there for the next read().

  7. The architectural safety nets (and the principles behind them)

  The loop wraps the LLM's output in code-level guards. Each guard exists because LLMs misbehave in a specific,
  predictable way.

  Positional identity for stable references

  When something must remain stable across multiple LLM calls (goal IDs, artifact handles, run IDs), the loop 
  owns the namespace, not the LLM. The LLM emits content; the loop assigns identifiers.

  ▎ Principle: the LLM is great at content; it's unreliable at identity. Separate the two.

  Concretely: Perception emits goals without IDs; the loop assigns IDs by list position. Artifacts get integer
  indices in the prompt; the loop maps them back to art: handles. The LLM has no field where it could invent a
  stale identifier.
  
  Sticky state transitions

  Once something becomes true in the agent's view (a goal becomes done), the loop enforces that it stays true on
  subsequent iterations, regardless of what the LLM emits. The LLM is asked for an update; the loop arbitrates.

  ▎ Principle: monotonic state transitions are enforced by the controlling code, not trusted from the LLM.

  Internal-handle guards at the dispatch layer
  
  If you have internal identifiers (art:abc..., run IDs, internal keys), the dispatcher must validate that the
  LLM hasn't accidentally passed one of them to a tool expecting an external resource (URL, file path).

  LLM says:  fetch_url(url="art:09ff")     ← model confused internal handle for URL
  Guard:     "art:" prefix? refuse, return clear error
  History:   error recorded, next iteration recovers

  ▎ Principle: defense in depth — prompt instruction + code-level guard + history-as-feedback are three layers. 
  ▎ Each is cheap; together they're robust.

  Stopword list for keyword matching

  When the keyword search powers Memory recall, the stopword list determines whether short conversational queries
   find the right item. Critical interrogative words (when, is, what, how) and articles (the, a, my) must be
  filtered, or matching scores get polluted by noise.
  
  ▎ Principle: the stopword list is a load-bearing piece of search code. Make it visible at module level so 
  ▎ readers can audit it.

  Size thresholds
  
  Hard thresholds (e.g. 4 KB inline / artifact store) prevent context-window blowups silently. Pick a number,
  document it, enforce it once at the boundary.

  Pinned providers for fragile roles

  Some roles (e.g. Perception, classifier writes) need a reliable model — smaller workers hallucinate the
  multi-step procedure. For these, override the routing and pin the role to a known-good provider. Document the
  empirical reason.
  
  ▎ Principle: routing should be opt-out, not load-bearing. A role that must work picks its provider; everything 
  ▎ else flows through the router pool.

  Pre-loop durable writes
  
  For durable-memory contracts ("remember this for next run"), the classifier write happens before the iteration
  loop starts. If you wait for the loop to "decide" whether to remember, the iteration might end without writing
  — and the next run won't recall.
  
  8. Routing cognitive layers across model tiers

  Different roles want different model tiers:
  - Perception is multi-step procedural reasoning → pin a capable model
  - Decision varies wildly in payload size → route by tier (token count → tier)
  - Memory classification is short and structured → small fast model is fine
  - Action has no LLM
  
  A router pool of small/fast models that classifies "TINY / 