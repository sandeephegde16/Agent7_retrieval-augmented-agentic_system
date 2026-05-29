LARGE / HUGE" lets your worker pool select the right
   size for the actual prompt. The router never sees the worker's system, tools, or schemas — it sees only a
  size-bounded sample. This separation-of-concerns wall (router ≠ worker) is what keeps routing logic from
  leaking into agent logic.
  
  ▎ Principle: the router classifies; the worker executes. Information flow from router to worker is one-way and 
  ▎ only the tier label.

  A worker call that attaches large bytes should bypass the router and pin to a long-context model — the router
  would correctly classify it as too-big and reject. Bypass via explicit provider= override.

  9. Reading honest signals from the system
  
  A well-built substrate tells you the truth about what happened upstream, even when the truth is "the upstream
  model ignored your knob." Expect:

  - reasoning_applied: false — you asked for reasoning, the worker didn't honor it
  - cache_read_input_tokens: 0 — you asked for caching, the free tier doesn't support it
  - fallback_used: true — the smart router was rate-limited, the deterministic rule fired

  These aren't bugs. They're observability. A system that hides them lies; a system that surfaces them lets you
  debug honestly.

  10. Building methodology: spine-first
  
  For a non-trivial agent, neither pure top-down nor pure bottom-up works. Spine-first is the synthesis:

  1. Contracts first. Pydantic models in one file. Each arrow has a type.
  2. Loop with mocks. Stub every role to return canned data. The loop runs end-to-end with hardcoded outputs and
  terminates. This proves the integration works before any real LLM call.
  3. Replace mocks in order of risk. Leaves first (Action — no LLM, deterministic), then Memory (mostly no LLM),
  then Decision (one LLM call), then Perception (hardest, most prompt-sensitive).
  4. Run the simplest end-to-end query. Tune. Run the next. Tune.

  ▎ Principle: integration risk is harder than role risk. Get integration working with stubs early; perfect each 
  ▎ role against a known-working spine.

  11. Discovering an architecture when you have no spec
  
  For a vague requirement ("build me an agent that does X"), don't start with a framework. Start with data.

  1. Write 3–5 example queries with expected outputs. Concrete in/out, no architecture talk.
  2. Hand-trace each query as a numbered narrative. "1. Parse the question. 2. Look up X. 3. ..."
  3. Spot recurring shapes across queries. A recurring step → a role. A recurring data shape → a contract. A
  persistent need → a store. A repeated decision → a loop.
  4. Name the roles after what they do for your problem, not after framework conventions.
  5. Define typed boundaries. Each arrow gets an in-shape, an out-shape, and an LLM-or-not flag. That's your
  schemas file.
  6. Build spine-first. Same as above.
  7. The first failure when running is your missing documentation. Capture it as a safety net.

  ▎ Principle: the architecture emerges from the data, not from a framework. The four-role decomposition is a 
  ▎ consequence of asking "what is true / what do I want / what next / how" — not a starting axiom.

  12. Working with small coding models effectively

  Small/mid models (7B–30B) are capable for narrow, well-specified tasks. They fail at sprawling multi-file
  generation. Five rules:

  1. Paste the relevant contract before every request. Small models forget structure between turns. Re-paste.
  2. One function per ask. Never "write the module." Always "implement this signature with this test."
  3. Give the test before the code. Concrete input → concrete output. The test is the spec.
  4. Constrain length. A line cap (<80 lines) prevents over-engineering and surfaces "this needs decomposing"
  early.
  5. Verify by running, not by reading. Trust pytest, not the model's claim of correctness.

  One-shot generation of an entire agent is not a small task. Cross-file coherence degrades; integration
  constraints leak across roles; tribal knowledge in the substrate doesn't reach the model. Expect ~80%
  correctness from one shot, then hours of debugging code you didn't write. Iterative function-by-function asks
  land sooner and teach you the architecture as it assembles.
  
  ▎ Principle: delegate the typing-heavy work; keep the architectural decisions. The decisions are the skill.

  13. General design principles distilled
  
  A working list to keep in mind:

  1. Every boundary is a contract. Free-form dicts are technical debt with interest.
  2. The LLM owns content; the loop owns identity, transitions, and resources. When something must be stable, you
   assign it.
  3. Defense in depth. Prompt + code guard + history-as-feedback. Each is cheap; together they're robust.
  4. Cheap reads, expensive writes. Pay for structure at ingest so retrieval stays fast.
  5. Bytes live separately from metadata. Handles in memory, payloads in a store.
  6. Routing is opt-in. Roles that must work bypass routing and pin a provider.
  7. The substrate tells the truth. Don't hide upstream behavior; surface it as observability.
  8. State lives in two places: durable or transient. Be explicit about which is which.
  9. Build the spine before the limbs. Mocked integration first, real implementations second.
  10. Architecture emerges from data. Trace example queries before drawing boxes.
  11. Small models are typists, not architects. Decompose the work into asks small enough to verify.

  These principles compose. If you reach for any of them and ask "is this true of agent X I'm building?" — and
  the answer is no — you've found either a missing structure or a deliberate exception worth documenting.