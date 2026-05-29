a short imperative statement.

2. For each prior goal, examine the run history. Mark the goal `done: true`
   the moment the history contains an action that satisfies it. Once done,
   the goal remains done in every subsequent iteration.

3. For the first unfinished goal in the list, decide whether it needs raw
   bytes from a previously fetched artifact. If yes, set the goal's
   attach_artifact_id to one of the artifact handles in MEMORY HITS.

4. Preserve goal order. Do not reorder, do not insert in the middle, do
   not drop a goal.
```

The implementation pins Perception to Gemini through the gateway's `provider="g"` field. The reason is observed empirically: when Perception is allowed to route through the gateway's normal TINY-tier worker (gpt-4.1-mini at the time of writing), the model is too small to reliably follow the procedure above. It hallucinates attachment ids, drops goals, and produces inconsistent identity across iterations. With Gemini selected explicitly, the procedure executes correctly across the four target queries.

Two structural choices in the prompt prevent hallucination from causing damage.

The first is positional identity. The Perception output schema does not include a goal id field. Goals are identified by their position in the output list. The outer loop carries the prior goal ids and maps them to the new positions. The model has no string field where it could invent a stale identifier.

The second is indexed artifact references. Memory hits are presented to Perception with an integer index `i` on each entry that carries an artifact. The model emits `artifact_index: <int>` rather than a string handle. The outer loop maps the integer back to the actual `art:...` handle. A model that wants to attach an artifact must point at one of the indices it actually sees.

Perception also subsumes the role that the structured-output Verifier played in Session 5. There is no separate Verifier call. When Perception re-reads the history at the start of each iteration, it observes whether the last action produced a result that satisfies the open goal, and it sets `done: true` accordingly. The reasoning that the Session 5 Verifier did inside a typed `Verdict` model is now done inside Perception's typed `Observation` model on every iteration.

## Decision: one LLM call, two possible outputs

Decision is the role that selects the next action. It receives one goal, the relevant memory hits, the recent history, optionally the raw bytes of an attached artifact, and the list of available MCP tools. It returns a `DecisionOutput` containing either a final answer in plain text or a single typed `ToolCall`. Decision does not pick more than one tool and does not narrate.

```
def next_step(
    goal: Goal,
    hits: list[MemoryItem],
    attached: list[tuple[str, bytes]],
    history: list[dict],
    mcp_tools: list[dict],
) -> DecisionOutput: ...
```

The shape of the call is exactly the shape that Session 5 introduced. The gateway is invoked with `tools=mcp_tools, tool_choice="auto"`. When the response contains `tool_calls[]`, Decision returns the first entry wrapped in a `ToolCall`. When the response contains only text, Decision returns the text as the answer.

The system prompt for Decision contains three substantive instructions.

The first is the choice itself: respond with exactly one of two outputs. Answer or call a tool. The model is not asked to do both.

The second is a rule about artifact handles. The model is told that strings beginning with `art:` are internal artifact handles. They reference the artifact store. The MCP tools accept real file paths and URLs as their arguments and reject the `art:` prefix at dispatch time. When a goal requires the bytes of an artifact, those bytes appear in the prompt under `ATTACHED ARTIFACTS:`. The model reads them there. This rule exists because TINY-tier models occasionally hallucinate that an artifact handle is something to pass to `read_file` or `fetch_url`. The Action layer also blocks this at dispatch time; the prompt instruction reduces wasted iterations.

The third is a rule about substantive answers. When the goal asks for an extraction, a list, a comparison, or a selection, the answer must be substantive: at least three sentences or a list of items. This rule exists to prevent the model from returning a meta-answer ("the page has been fetched, how would you like to proceed?") instead of doing the actual work the goal requires.

Decision routes through the gateway with `auto_route="decision"`. The router pool classifies the call and picks a tier. Most Decision calls land on the LARGE-tier Gemini model. Smaller Decision calls (planning a single tool dispatch from a short context) land on TINY-tier workers. The router decision is visible in the gateway's response under `router_decision`, and on the dashboard at port 8101.

## Action: pure dispatch

Action is the simplest role. It receives a `ToolCall` and a live MCP session, dispatches the call, and returns a tuple of `(descriptor, artifact_id_or_None)`.

```
async def execute(
    session: ClientSession,
    tool_call: ToolCall,
) -> tuple[str, str | None]: ...
```

Action contains no LLM call. The full logic is roughly thirty lines.

Three behaviours matter.

When the tool returns a payload larger than `ARTIFACT_THRESHOLD_BYTES` (4 KB in this session), Action calls `ArtifactStore.put(...)` to persist the full bytes and returns a short descriptor of the form `[artifact art:abc..., 263507 bytes] preview: ...`. When the payload is smaller than the threshold, Action returns the text directly and no artifact is created.

When `tool_call.arguments` contains a `path` or `url` value that starts with `art:`, Action refuses the call and returns an error string explaining that artifact handles are not paths. This guard exists because TINY-tier Decision models occasionally pass an artifact handle to `read_file` or `fetch_url`. The guard blocks the dispatch and returns a clear error that the history records, so the next Perception iteration can mark the goal accordingly.

When the tool call is a real MCP dispatch, Action awaits `session.call_tool(name, arguments=...)`, collapses the result's content blocks into a single text string, and proceeds with the threshold check.

The MCP server for Session 6 (in `mcp_server.py`) exposes nine tools: `web_search`, `fetch_url`, `get_time`, `currency_convert`, `read_file`, `list_dir`, `create_file`, `update_file`, `edit_file`. The full inventory and contracts are documented in the server file itself. Decision sees these nine tools as a tool list and picks one when external work is required.

Code:

-   [mcp\_server.py](https://axiom.theschoolofai.in/uploads/7c50da52-c1ee-4d0a-b89a-6938753940f1.py), needs .env file and must install ddgs, crawl4ai and tavily
-   [llm\_gatewayV3](https://axiom.theschoolofai.in/uploads/c189e31f-c189-404a-95d8-0ba8b0756c9e.zip)

## The agent loop in agent6.py

The orchestrator in `agent6.py` ties the four roles together. The full loop fits on one screen.

```
async def run(query: str) -> str:
    ensure_gateway()
    run_id = uuid.uuid4().hex[:8]
    history: list[dict] = []
    prior_goals: list[Goal] = []

    # Durable memory: classify the user's query so facts/preferences
    # in it survive into future runs.
    memory.remember(query, source="user_query", run_id=run_id)

    async with mcp_session() as session:
        mcp_tools = await load_tools(session)
        tools = mcp_tools_for_decision(mcp_tools)

        for it in range(1, MAX_ITERATIONS + 1):
            hits = memory.read(query, history)
            obs = perception.observe(query, hits, history, prior_goals, run_id)
            prior_goals = obs.goals
            if obs.all_done:
                break

            goal = obs.next_unfinished()
            attached = []
            if goal.attach_artifact_id and artifacts.exists(goal.attach_artifact_id):
                attached.append((
                    goal.attach_artifact_id,
                    artifacts.get_bytes(goal.attach_artifact_id),
                ))

            out = decision.next_step(goal, hits, attached, history, tools)

            if out.is_answer:
                history.append({"iter": it, "kind": "answer",
                                "goal_id": goal.id, "text": out.answer})
                continue

            result_text, art_id = await action.execute(session, out.tool_call)
            memory.record_outcome(
                tool_call=out.tool_call,
                result_text=result_text,
                artifact_id=art_id,
                run_id=run_id,
                goal_id=goal.id,
            )
            history.append({"iter": it, "kind": "action",
                            "goal_id": goal.id, "tool": out.tool_call.name,
                            "arguments": out.tool_call.arguments,
                            "result_descriptor": result_text[:300],
                            "artifact_id": art_id})

    return final_answer_from(history)
```

## Five observations.

**First**, the very first thing the loop does after starting is call `memory.remember(query, ...)`. This is the durable-memory contract. When a user types "My mom's birthday is 15 May 2026," the query carries a fact that should survive into future runs. The classification call extracts that fact and persists it. Subsequent runs find it via the keyword search.

**Second**, the loop reads memory at the top of every iteration. Memory is consulted as a service.

**Third**, Perception is given the prior\_goals list along with the new memory hits and the history. This is what gives goals stable identity across iterations.

**Fourth**, attachment of artifact bytes is gated on `artifacts.exists(...)`. If Perception emits an attachment handle that does not correspond to a real artifact (a hallucination), the loop silently drops it. The defence is in addition to the position-based artifact\_index scheme that prevents most hallucinations at the Perception layer.

**Fifth**, when Decision returns an answer, the loop appends an `answer` event to history and continues. Perception, on the next iteration, sees the answer in history and decides whether it satisfies the current goal. Marking goals done is a Perception responsibility. Decision selects actions; it does not declare goals satisfied.

## The gateway substrate (V3)

Every LLM call in the four roles routes through the LLM gateway V3 at `http://localhost:8101`. The gateway is the same substrate Session 5 introduced, with the V3 additions described in Session 5's gateway README. The relevant features for Session 6 are summarised here.

**`auto_route` and the router pool.** When a chat request carries `auto_route="perception"`, `auto_route="memory"`, or `auto_route="decision"`, the gateway runs a small classifier LLM (the router pool) over a bounded envelope containing only the token count and a 800-character sample of the prompt. The classifier returns one of three tier labels (TINY, LARGE, HUGE). The gateway maps the tier to a worker failover order and dispatches the actual call. TINY queries land on small fast workers; LARGE queries land on long-context workers such as Gemini 3.1 flash-lite; HUGE returns 503 with a clear hint to chunk the input.

**The separation-of-concerns wall.** The router pool never sees the worker's prompt, system, tools, schema, or earlier turns. It receives only `{token_count, sample}`. The separation is enforced in code. The request envelope sent to the router LLM physically carries only the token count and the 800-character sample. The router cannot leak agentic context into routing decisions because the agentic context never reaches it.

**Provider override.** A caller can specify `provider="g"` (or any other shortcut) explicitly. The router is skipped entirely and the named provider becomes the first worker. This session uses the override on every Perception call to send Perception to Gemini. The reason was empirical: the TINY-tier worker that the router selected was too small to reliably follow Perception's multi-step procedure. The override is the gateway feature that was already designed for exactly this case.

**Structured output via `response_format`.** Perception and Memory both use this feature. The gateway translates the Pydantic JSON Schema into the per-provider response\_format payload, applies the necessary cleaning for each provider, and validates the parsed output server-side. Callers receive a `parsed` dict already validated against the schema.

The Mermaid diagram below summarises which role talks to which worker in the Session 6 setup.

auto\_route=memory, provider=g

auto\_route=perception, provider=g

auto\_route=decision

classifies tier

agent6 loop

Memory

Perception

Decision

Action

Gateway V3

Gemini 3.1 flash-lite

Router pool

Worker pool TINY/LARGE

Perception and the Memory classifier both pin to Gemini for reliability. Decision uses the router pool to pick a worker based on the size and structure of the prompt for each call.

## Reading the gateway's honest answers

This section is operational. It addresses a class of bugs that you will hit during your assignment and that look, on the surface, like the gateway is broken. In every case, the gateway is reporting accurately. The reality is that the underlying provider has limited what is available on the free tier.

**`reasoning_applied: false`.** When a request carries `reasoning="medium"` (for example, on a Verifier call), the gateway forwards the reasoning parameter to the worker. Some free-tier models silently ignore the parameter and return a normal completion. The gateway detects this and surfaces `reasoning_applied: false` in the response. The call itself succeeds; the reasoning knob was a no-op upstream. This is the gateway being honest about what the worker did.

Concrete example: `gemini-3.1-flash-lite` on the free tier does not honour `thinkingBudget`. The gateway sets the budget, the model returns text without internal reasoning, the response contains `reasoning_applied: false`. The fix is either to live with the no-op or to upgrade to a paid-tier model that supports the knob.

**`cache_read_input_tokens: 0` and `cache_creation_input_tokens: 0`.** The `cache_system=True` flag asks the gateway to cache the system prompt. Gemini's explicit cache is available on the paid tier; on the free tier, the cache API returns a quota limit of zero and the gateway falls back to no-cache. The response shows zero cache reads and zero cache creations. The system prompt is being sent on every call.

The gateway reports this honestly. Watching the dashboard at port 8101 makes the behaviour visible: cache columns stay at zero across all calls to the Gemini worker.

**`fallback_used: true` in `router_decision`.** The gateway's router pool has four small LLMs (Cerebras llama3.1-8b, Groq llama-3.3-70b-versatile, NVIDIA nemotron-nano-8b, GitHub Phi-4-mini). When all four are rate-limited, in cooldown, or returning errors, the gateway falls back to the deterministic token-count rule. The worker call still proceeds normally. The `fallback_used: true` flag in `router_decision` records that no router LLM contributed to the tier choice.

This is normal in heavy use. It is also an observability signal. A run where every iteration shows `fallback_used: true` indicates that the router pool is overloaded and the system is degrading gracefully.

**Gemini 3 loops at low temperature.** A finding from the test runs of this session: when Perception sends a structured-output request at `temperature=0`, Gemini 3.1 flash-lite sometimes emits the same output repeatedly across iterations, in a pattern that suggests internal looping. Raising the temperature to 1.0 eliminates the looping without harming output quality on the four target queries. The Session 6 implementation uses `temperature=1.0` on every Perception call for this reason.

**The principle.** The gateway never lies about what happened upstream. When a feature shows as `false` or zero in the response, the worker did not honour it. The student's task is to read the response carefully and recognise the gateway as the source of truth about what actually happened. The failure, when it occurs, originates upstream at the provider. Reading these fields on the dashboard during development is the recommended workflow.

## Single-agent and multi-agent architectures

A common decision in agentic system design is whether to use one agent or many. The relevant tradeoffs in 2026 are different from the tradeoffs in 2024.

A single capable agent on a frontier model with adaptive thinking (Claude Opus 4.7, GPT-5.5, Gemini 3.1 Pro) handles most multi-step workflows competently. The 2024-era pattern of decomposing a workflow into many small specialised agents, each running a small model, was a response to the limited reasoning depth of the small models then available.

Frontier 2026 models reason well enough that the small-model decomposition no longer pays for itself in **most** cases.

Multi-agent architectures retain their value in two specific cases. The first is when sub-tasks need genuinely different capabilities: a vision agent for screen analysis, a code-execution agent for sandboxed runs, a browser agent for stateful web sessions. The second is when sub-tasks can run in parallel without coordination overhead: a Deep Research workflow where ten subqueries are dispatched to ten sub-agents whose outputs are aggregated by a synthesiser.

The Session 6 agent is multi-agent in form. The four roles are responsibilities inside four process. Is this requried even though modern LLMs can handle complex tasks? **Yes**. If you notice, even Claude Opus 4.7 will spawn multiple agents for things it doesn't want to do. Session 8 introduces multi-agent DAG architecture and shows the cases where decomposition into separate agents earns its complexity. In future we'll let Planner decide if it wants to do the task itself or spawn an agent and spave its own context and time.

**The patterns in multi-agent systems.** Existing texts on multi-agent systems often present four patterns as menu choices: **Parallel**, **Sequential**, **Loop**, **Router**.

![singeAgent-2.png](images/270dad86-2812-48d2-b388-1ebbeb134088-e4c8d37b.webp)

The framing is misleading. A real agentic system rarely chooses one pattern at design time and adheres to it. The pattern that fires on a given query is an emergent property of the runtime DAG and the data dependencies between subtasks. Asking the agent to enumerate three approaches to a problem and then pick one (a "router" pattern) is itself a tree-search step, which is a Parallel pattern under another name. The four patterns are a vocabulary for describing what already happens; they are not a menu to pick from.

Session 8 returns to this point. The DAG architecture introduced there expresses every "pattern" as a graph topology. Parallel becomes two branches at a fork. Sequential becomes a linear chain. Loop becomes a back-edge. Router becomes a node that fans out to multiple branches. The same vocabulary, different framing.

For Session 6, the pertinent design choice is to let the system decide how it runs. Perception decomposes the query into goals; the loop iterates over the goals one at a time; Decision picks the next step for each goal. The runtime trace of a given query produces a shape (sometimes Sequential, sometimes Parallel via TaskGroup inside Action, sometimes Loop via Perception's iterative refinement). The shape is observed at runtime from the trace; the design does not commit to one shape in advance.

A useful reference is Anthropic's "[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)" essay, which articulates the same view: composition over prescription. The [agentrecipes.com](https://www.agentrecipes.com/) catalogue cross-references the essay's terminology to working examples.

## Four target 