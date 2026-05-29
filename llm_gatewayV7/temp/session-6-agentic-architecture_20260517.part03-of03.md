queries

The remainder of this session walks through four queries that exercise different parts of the architecture. These queries are also the test cases for the assignment. Each is presented with the query text, the role progression it triggers, the expected final answer, and the observed iteration count from a clean run of `agent6.py`.

The traces shown below are real runs. They include the safety nets that the implementation uses (position-based artifact\_index, sticky-done, force-attach for synthesis goals, Action's artifact-handle guard).

## Query A. Shannon Wikipedia (artifact attach test)

```
Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his
birth date, death date, and three key contributions to information
theory.
```

This query exercises the artifact attach path. The fetched Wikipedia page is roughly 250 KB of markdown. The artifact store receives the bytes; Memory records the handle; Perception identifies the second goal (extraction) as needing the bytes; the loop attaches them to Decision's prompt for that goal; Decision produces the structured answer.

```
─── iter 1 ───
[memory.read]   1 hits
[perception]    [open] Fetch the Wikipedia page for Claude Shannon
                [open] Extract birth date, death date, and three contributions
[decision]      TOOL_CALL: fetch_url({"url": "https://en.wikipedia.org/wiki/Claude_Shannon"})
[action]        → [artifact art:09ff0a67fe264eb9, 263065 bytes] preview: ...

─── iter 2 ───
[memory.read]   2 hits
[perception]    [done] Fetch the Wikipedia page for Claude Shannon
                [open] Extract birth date, death date, and three contributions
                  attach=art:09ff0a67fe264eb9
[attach]        art:09ff0a67fe264eb9 (263065 bytes)
[decision]      ANSWER: Claude Shannon (1916-2001) was an American mathematician...

─── iter 3 ───
[perception]    [done] Fetch the Wikipedia page for Claude Shannon
                [done] Extract birth date, death date, and three contributions

[done] all 2 goals satisfied

FINAL: Birth date: April 30, 1916. Death date: February 24, 2001.
       Three key contributions: (1) A Mathematical Theory of Communication
       (1948), which established the mathematical foundations of digital
       communication; (2) introduction of the bit as the unit of information
       and the concept of entropy; (3) the Shannon limit, the theoretical
       maximum rate at which information can be transmitted over a noisy
       channel.
```

Iteration count: 3. The architecture's central property appears in iter 2: Perception sees the artifact handle in the memory hits and sets `attach_artifact_id` on goal 2. The loop loads the bytes and Decision answers in one call without re-fetching.

## Query B. Tokyo activities with weather constraint (multi-goal plus memory carryover)

```
Find 3 family-friendly things to do in Tokyo this weekend.
Check Saturday's weather forecast there and tell me which one
is most appropriate.
```

This query has three logical goals: search for activities, fetch the weather forecast for Saturday, select an appropriate activity given the weather. The memory carryover happens between goals two and three: the weather fact recorded by Action is read by Decision when reasoning about which activity fits.

```
─── iter 1 ───
[perception]    [open] Find 3 family-friendly things to do in Tokyo
                [open] Check Saturday's weather in Tokyo
                [open] Choose the most appropriate activity given the weather
[decision]      TOOL_CALL: web_search({"query": "family-friendly things to do in Tokyo this weekend"})
[action]        → [3 results returned, descriptors recorded]

─── iter 2 ───
[perception]    [done] Find 3 family-friendly things to do in Tokyo
                [open] Check Saturday's weather in Tokyo
                [open] Choose the most appropriate activity given the weather
[decision]      TOOL_CALL: fetch_url({"url": "https://wttr.in/Tokyo?format=...&Saturday"})
[action]        → Saturday forecast: patchy rain, 18C

─── iter 3 ───
[perception]    [done] Find 3 family-friendly things to do in Tokyo
                [done] Check Saturday's weather in Tokyo
                [open] Choose the most appropriate activity given the weather
[decision]      ANSWER: Given Saturday's patchy rain forecast, an indoor
                activity is recommended. From the three options found
                (Ueno Zoo, Tsukiji Outer Market sushi class, Tokyo Skytree),
                the Tsukiji sushi class is most appropriate because it is
                fully indoors and family-oriented.

[done] all 3 goals satisfied
```

Iteration count: 6 in the observed run including some web-search refinement. Memory carries the weather fact from iter 2 into Decision's context in iter 3 through the keyword search at the top of each iteration.

## Query C. Mom's birthday (durable memory across two runs)

```
Run 1: My mom's birthday is 15 May 2026. Remember that and give me
       a calendar reminder for two weeks before and on the day.

Run 2: When is mom's birthday?
```

This query exercises the durable-memory contract. The first run classifies the user's statement at the very top of `agent6.run(...)` via `memory.remember(...)`, producing a `fact` item with the date and entity extracted. Run 1 then creates reminder files in the sandbox via `create_file`. Run 2, executed against the same `state/` directory, finds the fact through the keyword search and answers directly.

Run 1 trace (abbreviated):

```
[memory.remember]  classified "Mom's birthday is 15 May 2026" as fact
                   keywords: ["mom", "birthday", "may", "2026"]

─── iter 1 ───
[perception]    [open] Remember mom's birthday (15 May 2026)
                [open] Create a reminder for 1 May 2026 (two weeks before)
                [open] Create a reminder for 15 May 2026
[decision]      TOOL_CALL: create_file({"path": "reminders/mom_birthday_2026.txt", ...})
[action]        → ok

... two more iterations creating the reminders ...

FINAL: Reminders created. Mom's birthday on 15 May 2026 is recorded.
```

`state/memory.json` after run 1 contains a fact item with kind="fact", keywords mentioning birthday/mom/may, value containing the date.

Run 2 trace:

```
─── iter 1 ───
[memory.read]   1 hits
                fact: "Mom's birthday is on 15 May 2026"
[perception]    [open] Answer when mom's birthday is
[decision]      TOOL_CALL: list_dir({"path": "reminders/"})
[action]        → [file: mom_birthday_2026.txt]

─── iter 2 ───
[memory.read]   2 hits
[perception]    [done] Answer when mom's birthday is
[decision]      ANSWER: Mom's birthday is on 15 May 2026.

[done] all 1 goals satisfied
```

Iteration count: 4 for run 1, 2 for run 2. The fact is carried across run boundaries by the persistent `state/memory.json` file.

## Query D. Asyncio research (multi-source synthesis)

```
Search for 'Python asyncio best practices', read the top 3 results,
and give me a short numbered list of the advice they agree on.
```

This query exercises multi-artifact attachment. The agent performs a web search, fetches each of the top three results (producing three artifacts), and then Perception attaches the relevant ones to a synthesis goal. Decision reads the attached content and produces a consolidated list.

```
─── iter 1 ───
[decision]      TOOL_CALL: web_search({"query": "Python asyncio best practices"})
[action]        → [3 URLs in descriptors]

─── iter 2 ───
[decision]      TOOL_CALL: fetch_url({"url": "https://result1..."})
[action]        → [artifact art:abc1, 45KB]

─── iter 3 ───
[decision]      TOOL_CALL: fetch_url({"url": "https://result2..."})
[action]        → [artifact art:abc2, 38KB]

─── iter 4 ───
[decision]      TOOL_CALL: fetch_url({"url": "https://result3..."})
[action]        → [artifact art:abc3, 51KB]

─── iter 5 ───
[perception]    [done] Search
                [done] Fetch top 3 results
                [open] Synthesise common advice
                  attach=art:abc1   (Perception picks the most recent
                                     synthesis-relevant artifact)
[attach]        art:abc1 (45KB)
[decision]      ANSWER:
                1. Use asyncio.run() as the program entry point
                2. Prefer asyncio.gather and asyncio.TaskGroup over manual
                   awaits when running multiple coroutines concurrently
                3. Avoid blocking calls in async code; use asyncio.to_thread()
                   for CPU-bound or blocking I/O
                4. Use timeouts on every external call to prevent hangs
                5. Limit concurrency with semaphores when calling rate-limited
                   external services
```

Iteration count: 5 to 7 depending on how many results the agent decides to fetch. Perception's force-attach safety net kicks in for synthesis goals: when the first unfinished goal contains synthesis keywords (synthesise, extract, list, compare, decide) and an artifact exists in memory hits, the implementation attaches the most recent artifact automatically. This guard reduces dependence on the model's reasoning about which artifact is relevant.

## Forward pointers

Three later sessions extend the architecture introduced here.

Session 7 (Memory and Modern RAG) expands the Memory service into three real stores. The `fact` items become a vector store with embedding-based retrieval; the `preference` items become the REMME layer with confidence-based belief updates; the `tool_outcome` items become the Episodic layer with workflow compression. The interface that `Memory.read` exposes to other layers does not change. Code in `perception.py`, `decision.py`, `action.py`, and `agent6.py` is not modified. The storage backend swaps under a stable interface.

Session 8 (Multi-Agent Systems and DAG Architecture) replaces the iterative loop with an explicit DAG. The four roles defined here become node types in the DAG. Parallel execution of independent goals (currently sequential through the iteration counter) becomes parallel by graph topology. The vocabulary of patterns from earlier in this session (Parallel, Sequential, Loop, Router) becomes properties of the DAG shape rather than design-time choices.

Sessions later in the course promote Perception into a separate Planner Agent. The Planner is a more capable, higher-budget LLM that does both decomposition and microplanning in one call, and dispatches the microplan to specialised executor agents. The role Perception fills in Session 6 (decomposition plus per-iteration goal tracking) is a training-wheels version of the Planner Agent. The Planner subsumes the Perception responsibility once the agent is mature enough to support it.

Reading the four roles in this order across the course is the intended narrative. Memory becomes a three-tier system. The loop becomes a graph. Perception becomes a Planner. Action remains the dispatcher throughout. The architecture grows; the vocabulary persists.

## Assignment

Code:

-   [mcp\_server.py](https://axiom.theschoolofai.in/uploads/7c50da52-c1ee-4d0a-b89a-6938753940f1.py), needs .env file and must install ddgs, crawl4ai and tavily
-   [llm\_gatewayV3](https://axiom.theschoolofai.in/uploads/c189e31f-c189-404a-95d8-0ba8b0756c9e.zip)

Build an agent that passes all four target queries. The architecture is described above; the implementation is the student's task.

**Required.**

1.  Four code modules with clear separation of concerns: `memory.py`, `perception.py`, `decision.py`, `action.py`. Plus an `agent6.py` (or any name) that wires them together in a loop. Plus a `schemas.py` containing the Pydantic models. Plus the MCP server from earlier sessions.
2.  All four target queries must produce correct final answers. The expected answers and iteration counts are documented above. Queries that exceed twice the expected iteration count are not considered passing; tune the prompts and the contracts until convergence is within bounds.
3.  Memory must persist across runs in a file under `state/`. Query C requires the durable-memory behaviour: run 1 records the fact, run 2 reads it.
4.  The four cognitive layers must each be backed by typed Pydantic contracts on their inputs and outputs. No free-form dict passing between roles. No regex on LLM output.
5.  The LLM gateway V3 must be the substrate for every LLM call. No direct calls to provider SDKs.
6.  The `state/` directory must be cleanable between assignment attempts.

**Constraints.**

-   Pydantic v2 on every boundary.
-   `uv` for Python dependency management and execution. No manual virtualenv activation.
-   MCP server stdio transport for tool calls. No reimplementing tool dispatch.
-   No third-party agentic frameworks (LangGraph, LangChain, CrewAI). The architecture and the contracts are the assignment.

**Deliverables.**

-   A GitHub repository containing the code, the `state/` directory excluded by `.gitignore`, and a README that documents how to run each of the four queries.
-   The README must include the actual terminal output of each of the four queries, captured from a clean state on the student's own machine.
-   A YouTube link demonstrating runs of all four queries end to end.
-   Perception and Decision Prompt and Validation JSON of PoP

**Excluded.** The assignment is not a summariser, a stock or crypto analyser, or any toy that completes in a single tool call. The four target queries are the assignment.

[Transcript](https://axiom.theschoolofai.in/uploads/1aada298-1a8d-4aad-84db-cd175df9979a.txt)

## **Video**

**Studio**

**GMeet**