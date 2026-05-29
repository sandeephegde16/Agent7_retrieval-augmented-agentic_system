---
title: "Session 6 - Agentic Architecture"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmp6xq3ac000407qprp0wyl7o/lesson?zen=1"
brain: "AI"
source_type: "article"
captured_at: "2026-05-17T02:47:55.513Z"
tags: []
word_count: 7443
images: 4
---
## Session 6 - Agentic Architecture

![singeAgent.png](images/e17dc571-38fc-4c5c-8f46-0ccc8523dd6b-17d47865.webp)

![multi-agent.png](images/d3ce391c-3d17-4372-871d-94a03a71076e-cfd25f5a.webp)

This session moves the agent from one file to four named cognitive roles. The agent that emerged in Session 5 as `agent5.py` carried perception, planning, dispatch, and verification inside a single monolithic loop. The loop worked. It is also the limit of what a single LLM call can be asked to do reliably as queries grow more complex. Session 6 redesigns the agent around typed contracts between four roles: **Memory**, **Perception**, **Decision**, and **Action**. The four roles communicate through Pydantic models, and the substrate underneath them is the LLM gateway built in Session 5 (now upgraded to **V3**).

The thesis of this session is structural. A loop becomes an architecture when each role has a typed input, a typed output, and one job. The architectural payoff appears later in the course: **Session 7** expands Memory into a three-tier system, **Session 8** replaces the loop with a **DAG**, and later sessions promote Perception into a fully fledged **Planner Agent**. The four roles defined here are the vocabulary that survives all of those upgrades. The composition changes; the role names persist.

The architectural lessons in this session are exercised by four target queries that you will implement and verify in your assignment. Those four queries appear at the end of this document with worked traces. The agent in `agent5.py` cannot answer them reliably. The agent built here can.

## Where the course stands

**Session 3** introduced the Python skills required to debug agentic systems. We built a small calling loop, walked through `pdb` and `code.interact`, and saw how asyncio enables non-blocking work.

**Session 4** introduced the Model Context Protocol. We wrote MCP servers and clients, registered tools, and saw the FastMCP framework dispatch typed calls over stdio. The session culminated in a hand-rolled agent loop that parsed `FUNCTION_CALL: tool|arg=val` strings out of LLM output and called the matching MCP tool.

**Session 5** graduated the loop to a 2026 shape. We learned Pydantic v2 in depth, retired the string-based protocol in favour of native tool-use APIs, and built `agent5.py`. That program calls the mcp\_server with a tool list, receives canonical `tool_calls[]` back, dispatches via MCP through `asyncio.TaskGroup`, and verifies its answer with a structured-output `Verdict` Pydantic model. The whole thing fits in one file.

`agent5.py` works. It demonstrates the modern primitives. It is also the wrong place to add a fifth feature. Every new capability becomes a longer system prompt, a more complex parser, or another branch in the inner loop. The point of Session 6 is to define the boundary contracts so that future features land in the right module rather than in a single growing file.

## A motivating example

Consider the following user request, used as a recurring example in this session.

```
"Hey assistant, remind me to wish John on his birthday next week
 and also book a table for 2 near his office at 7 PM."
```

A single LLM call cannot handle this reliably. The query contains two independent goals, each with its own slots and ambiguities. "Next week" is a fuzzy date. "Near his office" assumes the agent knows John's office address. The booking has an exact time and party size. The reminder has a relative date and a recipient.

Run this through `agent5.py` and one of three failure modes appears. The planner solves the booking and forgets the reminder. The planner fuses both into a single calendar entry titled "John's birthday dinner at 7 PM." The planner takes three turns ping-ponging between the two goals because it cannot maintain state across them. Each failure is architectural rather than a debugging matter. The work the LLM is being asked to do at each step is too coarse for a single call to handle well.

The Session 6 architecture decomposes the work explicitly. **Perception** reads the query and emits a list of bounded goals with typed slots and surfaced ambiguities. **Decision** works on one goal at a time and never sees the other goals. **Memory** carries facts and outcomes across goals. **Action** runs MCP dispatches. The agent's main loop iterates over the goal list until Perception marks them all done.

The same architecture handles four broader query types in the assignment at the end of this session: extracting structured facts from a fetched web page, planning a weekend with weather as a constraint, persisting a preference across two separate runs, and synthesising findings from multiple sources.

## The four cognitive roles

The agent has **four** named roles. Each role is a responsibility, invoked in a specific order during each iteration of the main loop. The framing as responsibilities rather than as pipeline stages matters because the same role is invoked repeatedly across iterations and may be skipped within an iteration depending on what the prior role emitted.

Role

Responsibility

Invoked per iteration

LLM call?

**Memory**

A typed service that stores facts, preferences, tool outcomes, and scratchpad entries. Exposes `read(query, history)` and write methods.

Always called for `read`. Called by Action for `record_outcome`.

Only for the ambiguous classifying write. The keyword search read uses no LLM.

**Perception**

The orchestrator. Reads the query, the memory hits, and the history, and emits the current goal list with done flags and optional artifact attachments.

Yes, every iteration.

One LLM call routed via `auto_route="perception"` (pinned to Gemini in this session).

**Decision**

Picks the next action for one bounded goal. Returns either a final answer in plain text, or a single tool call to MCP.

Yes, once per iteration when there is an unfinished goal.

One LLM call routed via `auto_route="decision"`.

**Action**

Dispatches the chosen MCP tool. Pushes large results to the artifact store and returns a short descriptor.

Only when Decision returns a tool\_call.

None. Pure dispatch.

Two further components support the four roles.

## Artifacts

**Artifacts** is a content-addressable file store, kept parallel to Memory. Raw bytes that tools produce or fetch live in this store. Memory records the artifact handle and a short descriptor. Decision receives the raw bytes only when Perception explicitly attaches them.

## The Gateway

**The gateway** is the LLM gateway **V3** from Session 5. Every LLM call in the four roles routes through it. Perception calls go to Gemini through the gateway's `provider="g"` override. Decision and Memory calls use `auto_route` so the gateway's router pool selects the worker.

## The Control Flow

![singeAgent2.png](images/568df36e-d063-4e28-8f8b-0ede5a98c1e6-663ccec2.webp)

*This image above is a general flow, but still not fully multi-agent description.*

The main loop in `agent6.py` invokes the four roles in a fixed order each iteration. The diagram below shows one iteration.

Action (MCP)DecisionArtifactsPerceptionMemoryagent6 loopAction (MCP)DecisionArtifactsPerceptionMemoryagent6 loopalt\[goal has attachment\]alt\[Decision answers\]\[Decision picks a tool\]append to history, iterateread(query, history)hits\[\] (handles + descriptors)observe(query, hits, history, prior\_goals)Observation(goals, attach?)get\_bytes(art:...)bytesnext\_step(goal, hits, attached, history, tools)answer (plain text)tool\_callexecute(tool\_call)descriptor, artifact\_id?record\_outcome(tool\_call, result, artifact\_id)

The loop terminates when Perception marks every goal as done.

Three properties of this flow deserve attention. First, Memory is consulted at the start of every iteration. The agent begins each iteration by asking what it already knows before doing any further work. Second, the attachment of artifact bytes to Decision's context is decided by Perception. Decision has no mechanism to request an artifact directly; Perception controls what Decision sees. Third, the Verifier role that lived as a separate LLM call in `agent5.py` is folded into Perception. Perception re-evaluates the goal list every iteration based on the history; a goal becomes `done` when Perception observes that the history contains a satisfying action.

## The Pydantic contracts

Every boundary between roles is a Pydantic model. The shapes are kept in `schemas.py`. The full set is small.

```
class MemoryItem(BaseModel):
    id: str
    kind: Literal["fact", "preference", "tool_outcome", "scratchpad"]
    keywords: list[str]
    descriptor: str            # one short human-readable line
    value: dict                # structured payload
    artifact_id: str | None    # handle into the artifact store
    source: str
    run_id: str
    goal_id: str | None
    confidence: float
    created_at: datetime


class Artifact(BaseModel):
    id: str                    # "art:<sha256-prefix>"
    content_type: str
    size_bytes: int
    source: str
    descriptor: str


class Goal(BaseModel):
    id: str
    text: str                  # short imperative description
    done: bool
    attach_artifact_id: str | None


class Observation(BaseModel):
    goals: list[Goal]


class ToolCall(BaseModel):
    name: str
    arguments: dict


class DecisionOutput(BaseModel):
    answer: str | None         # exactly one of these two is populated
    tool_call: ToolCall | None
```

The boundaries between roles are well typed. `Memory.read` returns `list[MemoryItem]`. `Perception.observe` returns `Observation`. `Decision.next_step` returns `DecisionOutput`. `Action.execute` returns `tuple[str, str | None]` (descriptor, optional artifact id). The history that the loop accumulates is a list of plain dicts, but every event in the history mirrors one of these typed shapes.

Pydantic's role here is exactly the role it played in Session 5. The class is the schema, the validator at construction, the JSON Schema sent to the LLM in `response_format`, and the round-trip serialiser for persistence. The four roles in Session 6 each consume and produce instances of these models, so the boundary between roles is checked at every transition.

## Memory as a typed service

Memory in the Session 6 architecture is a service. Other roles invoke its `read` and `write` methods. The service sits beside the loop as an external store and is called when the loop or another role needs to consult it.

The V2 cohort's Memory layer was a list of strings with a `recall(query)` method that sent the entire list plus the query to an LLM. That implementation could not afford an LLM call per read and could not return more than one item at a time. Session 6's Memory implementation lifts both constraints. Reads are pure keyword search. Writes are typed.

**Kinds.** Memory items carry a `kind` discriminator with four legal values.

Kind

Carries

Example

`fact`

A durable observed truth.

"John's office is HSR Layout, Bangalore."

`preference`

A user-stated or inferred preference.

"User prefers morning meetings."

`tool_outcome`

The record of one MCP dispatch.

"fetch\_url(https://...) → artifact art:09ff..."

`scratchpad`

A run-scoped working note.

Intermediate planner state during the current run.

The four kinds map onto the three-tier memory system that Session 7 introduces. The `fact` items become the Factual layer, the `preference` items become the REMME layer, and the `tool_outcome` items become the Episodic layer. The `scratchpad` is run-scoped and does not migrate. Session 6 keeps all four kinds in a single JSON file. Session 7 replaces the storage backend while preserving the read and write interfaces.

**Reads.** Three read methods cover the cases that arise in S6. Their cost profiles differ.

Method

What it does

LLM cost

`memory.read(query, history, kinds=None, top_k=8)`

Keyword overlap across `keywords` plus tokens of `descriptor`. Returns ranked top-k.

None. Pure Python.

`memory.filter(kinds=..., goal_id=..., recent=N)`

Structured filter by kind, goal, recency.

None.

`memory.relevant(query, kinds=..., top_k=5)`

LLM-scored relevance over a kind-filtered candidate pool. Used only when keyword recall is weak.

One gateway call routed `auto_route="memory"`.

The keyword search uses a small stopword list and a simple lowercase-token intersection. It scales to hundreds of items and stays fast enough to run before every Perception call. The implementation is short. We should be able to read it and understand the algorithm.

**Writes.** Two write methods cover the cases. Their cost profiles differ in the same way.

Method

When

LLM cost

`memory.remember(raw_text, source, run_id, goal_id)`

Free-form ambiguous content (user input, observed statement).

One classification call (`auto_route="memory"`, pinned to Gemini). Returns a typed item with kind, keywords, descriptor, and structured value extracted by the LLM.

`memory.record_outcome(tool_call, result_text, artifact_id, ...)`

An MCP dispatch returned a result.

None. Kind is `tool_outcome` by construction; keywords come from tool name and argument tokens.

The asymmetry matters. The LLM call at write time is what makes future reads cheap. When a user says "John's birthday is 15 May 2026," the classifier extracts the kind (`fact`), the canonical structure (`{"entity": "John", "attribute": "birthday", "value": "2026-05-15"}`), and a keyword list (`["John", "birthday", "May", "2026"]`). The keyword search at read time then finds this item with no LLM call. The Session 7 expansion will replace keyword search with hybrid retrieval (BM25 plus vector plus reciprocal rank fusion); the interface that `Memory.read` exposes to other layers does not change.

**Persistence.** All items live in a single JSON file at `state/memory.json`. The agent6 loop loads on first read and writes back after every mutation. Across runs, the same JSON file is reused, so preferences and facts persist. Clearing the file resets the agent.

## Honest design notes.

Three properties of Session 6 Memory are simplifications.

The Memory implementation in this session does not use embeddings. Keyword overlap is sufficient at the scale a single student's agent reaches. Session 7 introduces embedding-based retrieval and demonstrates the cases where keyword search fails (synonyms, multilingual queries, conceptually similar items that share no surface tokens). The Memory interface that we consume here is identical to the interface S7's implementation exposes, so the code that calls Memory survives the storage change.

Scratchpad as a separate kind is a small fiction. In a strict design, run-scoped working state would live in a separate object and Memory would persist only durable items. The four-kind unification gives us one interface to learn. The scratchpad disappears when the run completes; it is never read by future runs unless an LLM-classified write promotes a scratchpad item to a fact or preference.

Memory in Session 6 has no consolidation loop. A real production agent runs a background process that promotes scratchpad entries to facts when they recur, deduplicates facts that point to the same entity, and expires stale tool outcomes. Session 6 we see the raw record. The recurring assignment expects a clean `state/` directory between attempts.

## Artifacts: the parallel store for raw bytes

When a tool produces a payload larger than a few kilobytes, the bytes are written to a separate content-addressable store. Memory holds only the handle.

The distinction is load-bearing. A typical fetched web page is 100 KB or more (though lesser after the cleanup that we have already applied). If those bytes lived inside `MemoryItem.value`, every subsequent `Memory.read` would either return them (bloating Decision's context window) or excerpt them (forcing the loop to maintain a second piece of state about which excerpt to use). The artifact store sidesteps the choice by holding the bytes separately and giving Memory a handle.

```
class ArtifactStore:
    def put(self, blob: bytes, *,
            content_type: str, source: str, descriptor: str) -> str: ...
    def get_bytes(self, artifact_id: str) -> bytes: ...
    def get_meta(self, artifact_id: str) -> Artifact: ...
    def exists(self, artifact_id: str) -> bool: ...
```

Handles are short strings of the form `art:<sha256-prefix>`. Storage is two files per artifact under `state/artifacts/`: a `.bin` with the raw bytes and a `.json` with the metadata. The store is content-addressable; identical fetches deduplicate. The store has no eviction policy in S6.

The architectural boundary around artifacts is strict.

```
            ┌──────────────────────────────────────────────────────┐
            │                                                      │
  Memory ◄──┤ holds the handle string ("art:abc...") inside        │
            │ MemoryItem.artifact_id                               │
            │                                                      │
  Perception ◄ sees the handle in MEMORY HITS, never the bytes     │
            │                                                      │
  Decision ◄  sees the bytes only when Perception attaches them    │
            │ to the prompt for the current goal                   │
            │                                                      │
  Action  ◄── produces bytes (writes them via ArtifactStore.put)   │
            │                                                      │
            └──────────────────────────────────────────────────────┘
```

The boundary is enforced by the agent6 loop. Perception's output includes an optional `attach_artifact_id` field on each goal. When the next unfinished goal carries such a field, the loop calls `ArtifactStore.get_bytes(...)` and passes the result into Decision's prompt under an `ATTACHED ARTIFACTS:` section. Decision sees the section as part of its context window. The reason this matters is cost: a Decision call against a 4 KB context costs a fraction of one against a 200 KB context, and Decision should only pay the larger cost when the work it is doing on this turn requires the bytes.

## Perception: the orchestrator

Perception is the only role that maintains state across iterations. It runs every iteration. Each iteration, Perception receives four inputs: the user's original query, the current memory hits, the run history accumulated so far, and the prior goal list (the Observation it returned on the last iteration). Perception emits a fresh Observation containing the current goal list with done flags and optional artifact attachments.

```
def observe(
    query: str,
    hits: list[MemoryItem],
    history: list[dict],
    prior_goals: list[Goal],
    run_id: str,
) -> Observation: ...
```

The decomposition into goals happens the first time Perception runs (when `prior_goals` is empty). On every later iteration, Perception preserves the goal list shape and updates only the `done` flags and the `attach_artifact_id` on the next unfinished goal. This preserves identity across iterations: each goal occupies a stable position in the list, and the loop can refer to a goal by position without relying on the LLM to preserve identifiers.

The contract that Perception fulfills can be stated as four obligations.

```
1. If the prior goal list is empty, decompose the query into one or more
   bounded goals, each 