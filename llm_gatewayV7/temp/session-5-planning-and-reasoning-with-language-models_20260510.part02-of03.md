Session 5 demands:

-   **Native tool-use** — accepts `tools=[{name, description, input_schema}]`, translates per provider, returns canonical `tool_calls[]`. No prompt-engineered JSON, no regex on the response.
-   **Prompt caching** — `cache_system=True` flag; Gemini explicit cache, OpenAI-compat implicit prefix.
-   **Reasoning knob** — `reasoning="off"|"low"|"medium"|"high"`; mapped per provider (Gemini `thinking_level`, OpenAI-compat `reasoning_effort`).
-   **Structured output** — `response_format={"type":"json_schema","schema":{…}}`; validated server-side, returned as a parsed dict.
-   **Capability-aware routing** — failover skips providers that lack the requested capability. New `/v1/capabilities` endpoint.
-   Pydantic v2 on every request/response boundary.
-   **Read first:** README.md, then providers.py and client.py.

V1 stays untouched. Old code keeps working. New features are opt-in fields.

* * *

## [agent.py](https://axiom.theschoolofai.in/uploads/2b4333db-4c0b-4c62-bda0-5c8c8d8d91eb.py) — Session 4 style, runs against V1

A teaching baseline showing how agents worked **before** native tool-use APIs.

-   Talks to `llm_gateway` (V1, port 8099) — the only LLM API available is `chat`.
-   System prompt declares a custom JSON protocol: `{"tool":"<name>","args":{…}}` or `{"final":<num>}`.
-   Loop: send messages → parse JSON from the model's reply → dispatch to MCP → feed the result back as a user message.
-   Includes the things you need to make this work on small free-tier models:
    -   `parse_llm_json()` — strips \`\`\`json fences, extracts the first `{…}` block.
    -   `normalize_action()` — accepts a few alternative tool-call dialects (`{name, arguments}`, `{tool_calls:[…]}`).
    -   **8-turn few-shot scaffold** in the message history so the model imitates the format.
-   One step per turn, sequential MCP calls.
-   Result for `[10, 20, 30, 40]` → 4 LLM turns, 3 sequential tool calls.

This is the Session 4 shape. It works. Read it to feel why Session 5 wants to retire it.

* * *

## [agent5.py](https://axiom.theschoolofai.in/uploads/a90eb701-5047-49a4-95e3-0004a9b53f7b.py) — Session 5 style, runs against V2

Same task, same MCP server, rebuilt on V2's primitives.

-   Talks to `llm_gatewayV2` (port 8100).
-   **Native tool-use:** passes MCP tool definitions straight to V2's `tools=[…]`; reads typed `tool_calls[]` from the response. No `parse_llm_json`, no `normalize_action`, no few-shot. System prompt is two sentences.
-   **Pydantic on every boundary:** `ToolDef`, `TraceEvent`, `AgentTrace`, `Verdict`. Replaces V1's `list[dict]` history with a typed event log.
-   **Parallel dispatch:** when the model emits multiple `tool_calls` in one turn (Gemini and Groq do this on independent ops), `dispatch_tool_calls()` fans out via `asyncio.TaskGroup`.
-   **Cached system prompt:** `cache_system=True`. Gateway translates per provider.
-   **Reasoning budget:** `"off"` on the executor, `"medium"` on the verifier.
-   **Verifier:** separate LLM call with `response_format={"type":"json_schema","schema":Verdict.model_json_schema(),…}`. Returns a validated `Verdict` Pydantic object — pass/fail/reason.

Result for `[10, 20, 30, 40]` (groq) → **3 LLM turns, 3 tool calls (2 in parallel turn-1)**, ~13 s wall-clock.

* * *

## Side-by-side, in numbers

agent.py (Session 4)

agent5.py (Session 5)

Gateway

V1, port 8099

V2, port 8100

`tool_call_dialect`

prompted\_fallback

**native**

String parsing

`parse_llm_json` + `normalize_action`

**none**

Few-shot scaffolding

8 turns

**none**

Pydantic boundaries

none

**ToolDef, AgentTrace, Verdict**

Parallel dispatch

sequential

**`asyncio.TaskGroup`**

`cache_system`

not available

**yes**

Reasoning knob

not available

**`"off"` / `"medium"`**

Verifier

none

**structured-output `Verdict`**

Wall clock (groq)

~60 s (gemma path)

**~13 s**

* * *

## **Agentic Basic Architecture**

**Diagram 1: Agent Runtime (ReAct-style)**

```
                                 ┌─────────────────────────────────────────┐
                                 │             Agent Runtime               │
                                 │ ┌─────────────────────────┐  ┌────────┐ │
"I want to book a flight  ───►   │ │ Question: "I want to    │  │ Tools  │ │
 from Austin to Zurich."         │ │   book a flight..."     │  │┌──────┐│ │
       :) user                   │ │ Thought: I should       │  ││Flights│ │
                                 │ │   search for flights... │  │└──────┘│ │
                                 │ │ Action: Flights Tool    │  │┌──────┐│ │
                                 │ │ Action Input: Flights   │  ││Search││ │
                                 │ │   from Austin to Zurich │  │└──────┘│ │
                                 │ │ Observation: many opts. │  │┌──────┐│ │
                                 │ │ Thought: present these  │  ││ Code ││ │
                                 │ │ Final Answer: ...       │  │└──────┘│ │
                                 │ └─────────────────────────┘  │┌──────┐│ │
                                 │ ┌─────────────────────────┐  ││ Calc ││ │
                                 │ │         Model           │  │└──────┘│ │
                                 │ └─────────────────────────┘  └────────┘ │
                                 └─────────────────────────────────────────┘
"Here are some flights that      ◄────
 might interest you..."
```

Or

**Diagram 2: RAG-style Agent Flow**

```
   ┌──────────────┐   1    ┌──────────────┐
   │  User Query  │ ─────► │  Embeddings  │
   └──────┬───────┘        └──────┬───────┘
          │                       │ 2
          │                       ▼
          │                ┌──────────────┐
          │  4    ┌────────│   Vector     │
          ▼       │   3    │   Database   │
   ┌──────────┐   │        └──────────────┘
   │  Agent   │◄──┤
   └────┬─────┘   │
        │         │  ┌──────────────────┐
        │ 5       └──│ Retrieved        │
        ▼            │ Content          │
   ┌──────────┐      └──────────────────┘
   │ Response │
   └──────────┘
```

And also

**Diagram 3: Sequence flow — User / Client UI / Agent / Model / Google Places API**

```
User           Client side UI       Agent              Model              Google Places API
 │ "...ski trip..."  │                │                  │                       │
 │──User query──────►│                │                  │                       │
 │                   │── Agent sends Prompt+Examples ───►│                       │
 │                   │                │                  │ Model uses Prompt+   │
 │                   │                │                  │ Examples to generate │
 │                   │                │                  │ JSON output          │
 │                   │                │◄───JSON returned─│                       │
 │                   │                │ {"function":"display_cities" ...}        │
 │                   │◄──JSON returned│                  │                       │
 │  Client Side intercepts JSON       │                  │                       │
 │  and makes API call to             │── API call ──────────────────────────────►│
 │  Google Places API                 │                  │                       │
 │                   │                │◄─Google Places API returns expected fmt──│
 │                   │◄── Results returned                                       │
 │ "...here are some │                │                  │                       │
 │  ski resorts w/   │                │                  │                       │
 │  images..."       │                │                  │                       │
 │◄─Agent response── │                │                  │                       │
```

## **How LLMs Simulate Logical Reasoning**

This is probably the biggest insight that you're ever going to get into how LLMs actually work. This is the result of research [published](https://transformer-circuits.pub/) a few months ago (27th March 2025). The original article is too complex, but I would still recommend you go ahead and check it out along with [these tools](https://transformer-circuits.pub/2025/attribution-graphs/static_js/attribution_graphs/index.html?slug=calc-23-plus-28&clickedId=18_25888550_-0). Below, we are also going to talk about things this article didn't cover explicitly.

**Diagram: Attribution graph for "What is 36 + 59?" (= 95)**

```
                              ┌─────────────────────────────────────────────┐
                              │ One path approximates the answer roughly    │
What is 36 + 59?              │                                             │
   │                          │   ┌──────────┐                              │
   ├──►┌────────┐             │   │ 30-70 +  │                              │
   │   │ 22-38  │─┐           │   │ 30-80    │──►┌──────────┐               │
   │   └────────┘ │           │   └──────────┘   │ 31-43 +  │  ┌──────────┐ │
   │   ┌────────┐ │           │                  │ 55-64    │─►│ sum      │ │
   ├──►│   36   │─┼──►┌──────┐│                  └──────────┘  │ 88-97    │ │
   │   └────────┘ │   │ add  ││                                └────┬─────┘ │
   │   ┌────────┐ │   │54-59 ││                                     │       │
   ├──►│ number │─┘   └──────┘│                                     ▼       │
   │   │ ending │             │                              ┌──────────┐   │
   │   │ in 6   │  Early features parse out the              │ sum = 95 │──►│ 95
   │   └────────┘  structure of the numbers                  └──────────┘   │
   │                          └─────────────────────────────────────────────┘
   │   ┌────────┐                          ▲
   ├──►│ 50-59  │─┐                        │ The two paths combine
   │   └────────┘ │                        │ at the end to produce
   │   ┌────────┐ │                        │ the answer
   ├──►│   59   │─┼──►┌──────────┐         │
   │   └────────┘ │   │ add      │  ┌──────┴──────┐    ┌──────────┐
   │   ┌────────┐ │   │ number   │─►│ # ending 6  │───►│ sum ends │
   └──►│ number │─┘   │ ending 9 │  │ + # ending 9│    │ in 5     │
       │ ending │     └──────────┘  └─────────────┘    └──────────┘
       │ in 9   │
       └────────┘
       One path determines the last digit of the sum precisely
```

**So how do LLMs work?**

**Diagram: Auto-regressive token generation**

```
        ┌───┐         ┌──────┐         ┌───────┐
        │ a │         │ time │         │ there │.....
        └─▲─┘         └──▲───┘         └───▲───┘
          │              │                 │
        ┌─┴──┐         ┌─┴──┐            ┌─┴──┐
        │LLM │         │LLM │            │LLM │
        └─▲──┘         └─▲──┘            └─▲──┘
          │              │                 │
   ┌──────┴────┐  ┌──────┴──────┐  ┌───────┴──────────┐
   │ Once upon │─►│ Once upon a │─►│ Once upon a time │
   └───────────┘  └─────────────┘  └──────────────────┘
```

We know about the **auto-regressive** (which means that the current value in a sequence depends on its previous values; **auto = self**, **regression = predicting** one value from others) nature of LLMs. The **image** above is **for inferencing** steps, not for training. In training, we would be predicting each next word again. In inference, we just don't need to because it's already given. Computation-wise, for every word, we need to update our attention and layer weights. Let's break it down:

-   **Once upon → upon a** (training) or **a** (inferencing)
    -   During inferencing, the **last layer**, which maps the LLM output to tokens, **wasn't processed,** as we do not need to know the word **upon**.
-   If we were to visualize the weights and attention maps for this conceptually, it would look like this:

**Diagram: Working memory vs Frozen memory (staircase bar chart)**

```
                                                   was
WORKING MEMORY ──────────────────────────┐        ┌────┐
                                         ▼   there│
                                           ┌──────┤
                                       time│      │
                                   ┌───────┤      │
                                  a│       │      │
                              ┌────┤       │      │
                          upon│    │       │      │ ◄── FROZEN MEMORY
                         ┌────┤    │       │      │
                         │    │    │       │      │
                         │    │    │       │      │
                       ──┴────┴────┴───────┴──────┴──
                       Once  upon  a     time    there
```

-   It is very important for us to understand what is happening in the image above. The Frozen memory represents the values of the linear layer outputs and attention values. We are calling them frozen because they are not calculated again and again during inferencing to save computation, and it is expected that these outputs would anyway be the same (assuming the model predicts exactly the same old words every time).
-   That leaves us with the "current values," which would be the output of linear layers and attention matrices. Let's call that working memory.
-   The combination of Linear layers and attention matrices (and heads) (**except the last prediction layer**), stores the logic for various concepts like:
    -   **Reasoning & Planning Features**:
        -   "Say Austin" - a direct output predicting logic to say a particular word
        -   "Bangalore → Karnataka" - Entity relations
        -   "Answer = capital(state(city))" - A compound reasoning chain.
        -   Rhyme selection feature - Chooses a rhyme like "butter" **before** poem generation starts
        -   Line-planning-before-generation
        -   Features for planning whole outputs before token 1
    -   **Mathematics & Computation Features**
        -   Adding numbers ending in, say, 6 and 9
        -   Features for the number, say, 95
        -   Rounding feature - general rounding logic
        -   Addition across contexts - adds numbers in math, cooking, and legal arguments
    -   **Medical Diagnosis (or other fields) Features**
        -   Hypothetical diagnosis features
        -   Follow-up question planner
        -   Flu Diagnosis Pattern
        -   Question suggesting flu
    -   **Multilingual Generalization Features**
        -   English-specific translation feature
        -   Language-independent semantic match feature (works across languages)
    -   **Entity Recognition & Hallucination Control**
        -   "Can't answer" feature - triggers when asked about unknown or uncertain information
        -   "Familiar entity" detector
        -   "Unfamiliar entity" hallucination suppressor
        -   Bug: misfires when uncommon words are parsed incorrectly.
    -   **Chain-of-thought features**
        -   Faithful reasoning step feature
        -   Hallucinated reasoning step feature
        -   Reverse-engineered chain-of-thought feature
    -   **Language & Word-Level**
        -   "rhymes with utter"
        -   "This word starts a poem."
        -   "switch to poetic mode"
        -   "This word is a line ending."
    -   **Entity & Knowledge**
        -   "Dallas is in Texas."
        -   "Austin is the capital of Texas."
        -   "is a US city"
        -   "unknown entity"
    -   **Behavior Control**
        -   "Can't answer"
        -   "refusal phrasing activated" - switches tone to "Sorry, I can't do that" style.
        -   "output is unsafe" - triggers when response may be problematic
        -   "assistant persona active" - affects tone, safety rules, and completeness
        -   "This is an instruction" - used to determine whether to follow or reject
    -   **Reasoning Microsteps**
        -   "X implies Y"
        -   "Choose answers from alternatives."
        -   "question had been fully read" - used to delay reasoning until all input is received
        -   "planning mode active" - kicks in before the first output token
        -   "feature reused in multiple reasoning chains" - e.g. "capital" being used in multiple related questions
    -   **Utility/Support Features**
        -   "word used earlier in prompt"
        -   "token is rare" - may trigger hallucination prevention
        -   "is function word" - like "the", "is", "of"
        -   "token continues noun phrase"
        -   "question grammar detected" - used to identify interrogative structure

Now this list wasn't to bore you, but to explain what these logic snippets are and how to start thinking about them intuitively. This should further strengthen 