---
title: "Session 6 - Learnings"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-23T12:58:08.215Z"
tags: []
word_count: 773
---
Here's the conceptual recap, grouped by theme.
  
  1. Prompt engineering is iterative, not one-shot

  You write a prompt, grade it on objective axes, find gaps, patch it, re-grade. Don't expect the first draft to
  score 9/9.

  We graded both prompts on a 9-axis rubric (explicit reasoning, self-checks, fallbacks, etc.) and patched them
  until every axis was true.

  2. Schema is a backstop for the prompt
  
  The prompt asks the model to behave; the schema forces it. When the LLM drifts, Pydantic + JSON schema reject
  the bad output before it can do damage.

  - extra="forbid" — extra fields blow up at parse time
  - XOR validator — Pydantic refuses a DecisionOutput with both answer AND tool_call, or neither
  - response_format={"strict": True} — the gateway itself rejects malformed JSON

  Lesson: anything you can express in the schema, do. Don't trust the prompt alone.

  3. Loop-side safety nets vs prompt-side rules
  
  Same goal, two enforcement layers:

  - Prompt-side: "Don't forget to attach the artifact." (LLM might forget anyway.)
  - Loop-side (force-attach): code automatically attaches the artifact when the goal text matches synthesis
  verbs. Works even if Perception's prompt drifts.

  S7 moved force-attach into the prompt → cleaner code, weaker defense.
  Agent6 keeps it in the loop → more code, stronger defense.

  4. Three classes of LLM failure we saw

  ┌─────────────────┬─────────────────────────────────────────────────────┬──────────────────────────────────┐
  │     Failure     │                       Symptom                       │               Fix                │
  ├─────────────────┼─────────────────────────────────────────────────────┼──────────────────────────────────┤
  │ Duplicate-call  │ Decision repeats fetch_url(same URL, timeout=20)    │ Pre-emit check (Rule 8) — "not   │
  │ loop            │ then timeout='20' forever                           │ identical to last two calls"     │
  ├─────────────────┼─────────────────────────────────────────────────────┼──────────────────────────────────┤
  │ Atomic-goal     │ "Fetch top 3 results" stays open forever because    │ Discovery-driven decomposition — │
  │ trap            │ Decision can only call one tool/turn                │  expand into 3 per-URL goals     │
  ├─────────────────┼─────────────────────────────────────────────────────┼──────────────────────────────────┤
  │                 │ Perception marks a goal done on iter 1 because      │ "Only RECENT HISTORY satisfies   │
  │ Premature done  │ memory has the answer — but Decision never ran, so  │ goals; memory hits don't count"  │
  │                 │ no answer event exists                              │                                  │
  └─────────────────┴─────────────────────────────────────────────────────┴──────────────────────────────────┘
  
  5. Overfitting risk in prompts
  
  If your prompt examples look like the test queries ("three key features" / "Create reminder" / "Find 5 
  highly-rated options"), the grader will penalize. Examples should exercise the pattern without echoing the
  content.
  
  6. Prompt caching is free money for static system prompts

  If the system prompt is identical every iteration, set cache_system=True. The provider stores tokenized prompt
  server-side; subsequent calls only re-bill the changing parts. ~10× cheaper input tokens on the cached portion.

  7. Discovery-driven decomposition

  Perception's first decomposition can't know what the search will return. After web_search returns 5 URLs or
  list_dir returns 5 files, Perception should append per-item goals to the end of the list (and dedupe, because
  temperature=1.0 sometimes appends the same goal twice).
  
  This is what S7 does explicitly and agent6 doesn't — exactly why agent6 looped on Q1 (asyncio).

  8. Memory: keyword vs vector
  
  ┌────────────────────────┬─────────────────────────────────────────────────────────────────────────────────┐
  │        Approach        │                                    Wins when                                    │
  ├────────────────────────┼─────────────────────────────────────────────────────────────────────────────────┤
  │ Keyword overlap        │ The query text overlaps with the stored item's words ("birthday" hits           │
  │ (agent6)               │ "birthday")                                                                     │
  ├────────────────────────┼─────────────────────────────────────────────────────────────────────────────────┤
  │ Vector / FAISS (S7)    │ The query is paraphrased ("when is mom's birthday" vs stored "mom's birthday is │
  │                        │  May 15")                                                                       │
  └────────────────────────┴─────────────────────────────────────────────────────────────────────────────────┘

  Vector retrieval is the bigger functional upgrade in S7 — handles semantic similarity, not just lexical
  overlap.

  9. Cross-run memory is special
  
  Most state is per-run (history, prior_goals, attached). Only state/memory.json and state/artifacts/ survive
  across runs.

  Query 2b ("When is mom's birthday?") works only because Run 1 wrote a fact item to memory.json that Run 2 reads
   back. Everything else is born and dies inside one run().

  10. Persistent tracelog beats print()

  Stdout logs vanish when the next run starts. A dedicated tracelog module writes state/runs/<run_id>.log files
  you can grep and cat later. Every diagnosis we did this session was possible because of those log files.

  11. Force-attach + XOR validator + strict schema = "defense in depth"

  The same idea repeated at multiple layers:
  - Prompt says "attach this"
  - Loop code force-attaches if prompt was ignored
  - Schema rejects malformed outputs
  - Final-answer fallback synthesizes "Done. " if nothing else worked
  
  No single layer is trusted to be perfect. Each layer protects against the one above failing.

  12. Audit-friendly = external .md prompts

  Agent6 keeps prompts as prompts/perception.md and prompts/decision.md — gradeable, version-controllable,
  comparable across attempts. S7 inlines them as Python SYSTEM strings — fine for production, painful for
  grading.
  
  ---
  One-sentence takeaway: a good agent is not a great prompt — it's a great prompt + strict schemas + loop-side
  safety nets + persistent logs, where each layer assumes the others can fail.