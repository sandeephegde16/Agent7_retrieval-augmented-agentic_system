---
title: "Session 5 - Concepts"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-12T17:19:23.086Z"
tags: []
word_count: 2066
---
The theoretical foundation is this:

> **An LLM gateway exists because LLMs are probabilistic, stateless functions, while real software systems need deterministic, reliable, observable contracts.**

Everything in your document flows from that tension.

---

# 1. LLM as a probabilistic function

At the deepest level, an LLM is not a database, not an agent, not a program, and not a service with memory.

It is closer to this:

f:\text{token sequence}\rightarrow P(\text{next token})

Meaning:

> Given previous tokens, the model predicts a probability distribution over the next token.

Then generation happens repeatedly:

```text
Input tokens
  → predict next token
  → append token
  → predict next token
  → append token
  → ...
```

So the LLM does not “know” what it is doing in the software sense. It is producing likely continuations.

This creates the first major problem:

> Software expects exact behavior. LLMs produce probabilistic behavior.

---

# 2. Stateless inference

LLM APIs are mostly stateless.

That means every request is independent. The model does not remember the previous call unless you send the previous conversation again.

So this:

```text
User: Hi
Assistant: Hello
User: What is 2 + 2?
```

is not remembered by the model automatically.

Your application must send:

```text
[
  user: "Hi",
  assistant: "Hello",
  user: "What is 2 + 2?"
]
```

again.

So “memory” is not inside the model. It is constructed by the application.

This has huge consequences:

| Consequence                         | Meaning                                                          |
| ----------------------------------- | ---------------------------------------------------------------- |
| Conversation history must be resent | Cost grows as context grows                                      |
| Tools require multiple turns        | Model asks, app executes, model continues                        |
| Caching must be prefix-based        | You cache computation on repeated prompt prefixes                |
| Personalization must be injected    | The model has no permanent user-specific state                   |
| Agents are loops                    | The model is not running continuously; your code orchestrates it |

This is the root idea behind almost every gateway feature.

---

# 3. The gateway as an abstraction layer

Different providers expose LLMs differently:

```text
OpenAI API      ≠ Anthropic API
Anthropic API   ≠ Gemini API
Gemini API      ≠ Groq API
Groq API        ≠ Ollama API
```

They differ in:

* request format
* response format
* streaming format
* tool-calling format
* authentication
* error codes
* caching features
* reasoning controls
* pricing
* rate limits

So the gateway acts like an adapter:

```text
Your app
  ↓
Canonical gateway API
  ↓
Provider-specific API
```

The theoretical pattern here is the **Adapter pattern**.

But for LLMs, the gateway becomes more than an adapter. It becomes a **contract layer**.

It translates:

```text
Application intent
  → provider-specific execution
  → normalized response
```

So the app does not need to know how every provider works.

---

# 4. V1 versus V2

The difference between V1 and V2 is very important.

## V1: transport abstraction

V1 answers:

> “How do I send a request to different providers?”

It handles:

* provider routing
* retries
* failover
* basic logging
* provider-specific request/response formats

This is mostly about connectivity.

## V2: semantic abstraction

V2 answers:

> “How do I express advanced model capabilities consistently across providers?”

It handles:

* tools
* structured output
* schemas
* prompt caching
* reasoning controls
* capability-aware routing
* validation
* model-specific feature support

This is deeper.

V1 hides API differences.

V2 hides capability differences.

A clean way to say it:

| Layer | Question                                  |
| ----- | ----------------------------------------- |
| V1    | “Can I call this provider?”               |
| V2    | “Can this provider satisfy this request?” |

---

# 5. Tool calling

The most important theoretical point:

> The model does not actually call tools.

The model only emits text or structured tokens that say something like:

```json
{
  "tool": "get_weather",
  "arguments": {
    "city": "Pune"
  }
}
```

Then your application executes the real function.

The loop is:

```text
User asks something
  ↓
Model proposes a tool call
  ↓
Gateway/application parses it
  ↓
Application executes the tool
  ↓
Tool result is sent back to model
  ↓
Model continues
```

So tool calling is a **communication protocol** between:

| Component   | Role                              |
| ----------- | --------------------------------- |
| LLM         | Reasoning and proposal engine     |
| Application | Execution engine                  |
| Gateway     | Protocol translator and validator |

The model says:

> “I would like this tool to be called.”

The application decides:

> “Is this valid? Is this allowed? Should I execute it?”

That distinction matters.

Tool calling is not model autonomy. It is model-guided execution under software control.

---

# 6. Constrained decoding

This is the theoretical mechanism behind reliable tools and structured output.

Normally, the model can emit any token with some probability.

With constrained decoding, the provider restricts the allowed next tokens so the output must follow a schema.

For example, if the schema requires:

```json
{
  "name": "string",
  "age": "integer"
}
```

then the decoder prevents the model from producing invalid JSON shapes.

Conceptually:

```text
Model predicts possible next tokens
  ↓
Provider removes tokens that violate schema
  ↓
Model samples only from valid tokens
```

This turns format-following from a soft instruction into a hard constraint.

Without constrained decoding, the model might say:

````text
Sure, here is the JSON:
```json
{ name: 'Sandeep', age: "twenty" }
````

````

With constrained decoding, the output is much more likely to be valid machine-readable JSON.

This is why native tool APIs are better than prompt-only tool calling.

Prompt-only says:

> “Please follow this format.”

Constrained decoding says:

> “You are not allowed to generate invalid format.”

---

# 7. Structured output

Structured output solves the mismatch between:

```text
LLM output: probabilistic language
Software input: deterministic data
````

Software wants exact fields:

```json
{
  "risk_level": "high",
  "reason": "..."
}
```

Not:

```text
The user seems risky. I would say maybe high.
```

The theory is:

> When another program consumes the model output, free-form text is dangerous.

So V2 adds three layers:

```text
1. Native schema enforcement by provider
2. Gateway-side validation
3. Retry or clean failure if invalid
```

This gives the caller a stronger contract:

> Either you get valid structured data, or you get an explicit error.

That is much better than receiving half-valid garbage.

---

# 8. Prompt caching

Prompt caching is often misunderstood.

It does **not** cache answers.

It caches computation.

When a transformer processes a prompt, it creates internal attention data called the **KV cache**.

The important property is:

> The internal computation for a prefix depends only on the previous tokens, not future tokens.

So if many requests start with the same long system prompt:

```text
Stable system instructions
Stable tool definitions
Stable policy text
Variable user question
```

then the provider can reuse the computation for the stable prefix.

This saves:

* cost
* latency
* GPU work

The theoretical idea is **prefix reuse**.

Caching works best when the beginning of the prompt stays byte-for-byte identical.

So this helps:

```text
[stable system prompt][stable tool list][user question]
```

This hurts caching:

```text
[current timestamp][stable system prompt][user question]
```

because the prefix changes every time.

The key idea:

> Prompt caching is computation reuse over stable prefixes.

---

# 9. Reasoning control

Modern models sometimes use hidden reasoning tokens before producing the visible answer.

The theoretical tradeoff is:

```text
More reasoning tokens
  → better quality on hard tasks
  → higher cost
  → higher latency
```

So reasoning is a runtime control knob.

Different providers expose it differently:

| Provider  | Example control  |
| --------- | ---------------- |
| OpenAI    | reasoning effort |
| Gemini    | thinking budget  |
| Anthropic | thinking tokens  |

The gateway lets the caller say:

```json
{
  "reasoning": "high"
}
```

Then the gateway translates that into the provider-specific setting.

The theory:

> Reasoning control exposes compute allocation as an application-level policy.

Simple tasks can use low reasoning.

Hard analytical tasks can use high reasoning.

---

# 10. Capability-aware routing

Not every provider supports every feature.

Some support tools.

Some support JSON schema.

Some support caching.

Some support long context.

Some support reasoning controls.

So before routing a request, the gateway asks:

```text
What does this request require?
Which providers can satisfy those requirements?
Which provider should be tried first?
```

For example:

```text
Request requires:
- tools
- JSON schema
- reasoning = high

Provider A: supports tools, schema, reasoning
Provider B: supports tools only
Provider C: supports text only
```

The gateway should route to Provider A and skip B/C.

The theory here is **capability matching**.

The gateway does not just ask:

> “Which provider is available?”

It asks:

> “Which provider is capable of satisfying this contract?”

---

# 11. Failover and resilience

Providers fail for different reasons:

* rate limits
* quota exhaustion
* 500 errors
* timeouts
* bad model names
* authentication failures
* overloaded queues

The gateway should not treat all errors equally.

A 429 rate limit might mean:

> “Wait for 60 seconds.”

A 500 might mean:

> “Try another provider.”

A 401 might mean:

> “Configuration is broken; do not retry aggressively.”

This is where adaptive backoff comes in.

Each provider gets a temporary cooldown depending on the error type.

The theory:

> Resilience comes from classifying failures correctly.

Naive failover says:

```text
error → try next provider
```

Smarter failover says:

```text
error → classify error → update provider state → decide retry/failover/cooldown
```

---

# 12. Reliability math

For multi-step agents, reliability compounds.

If one step succeeds with probability `p`, then `n` steps succeed with roughly:

P(\text{success}) \approx p^n

So if each step is 95% reliable:

```text
10-step agent ≈ 0.95^10 ≈ 60%
```

That is bad.

If each step is 99.9% reliable:

```text
10-step agent ≈ 0.999^10 ≈ 99%
```

This is why native tool calling, schema validation, retries, and capability routing matter.

Small improvements per step become huge improvements across the full workflow.

The theory:

> Agent reliability is multiplicative, not additive.

A small per-step failure rate becomes a large end-to-end failure rate.

---

# 13. Observability

Because gateways make decisions, they must explain those decisions.

For every request, you want to know:

```text
Which provider was chosen?
Which providers were skipped?
Why was failover used?
Was caching used?
Was the cache hit?
Was reasoning applied?
Was tool calling native or prompted?
Did schema validation pass?
How many retries happened?
How much did it cost?
```

Without observability, the gateway becomes a black box.

With observability, it becomes operational infrastructure.

The theory:

> A production gateway must not only execute inference; it must make inference auditable.

---

# 14. The biggest unifying concept: contracts

The entire system is about turning loose model behavior into contracts.

| Feature            | Contract being enforced                  |
| ------------------ | ---------------------------------------- |
| Canonical API      | App does not care about provider format  |
| Tool calling       | Model requests actions in a known shape  |
| Structured output  | Model returns parseable data             |
| Capability routing | Request goes only to capable providers   |
| Caching            | Stable prefixes reuse computation        |
| Reasoning control  | Caller controls compute/quality tradeoff |
| Failover           | Provider failure does not kill request   |
| Validation         | Bad outputs are rejected                 |
| Observability      | Every decision is traceable              |

So the central theory is:

> V2 is a contract-enforcement layer between probabilistic models and deterministic software.

---

# 15. The clean mental model

Think of the system like this:

```text
LLM
  = probabilistic token generator

Provider API
  = vendor-specific wrapper around that generator

Gateway V1
  = transport adapter across providers

Gateway V2
  = semantic contract layer across providers

Application
  = business logic, tool execution, memory, policy
```

Or even simpler:

```text
Model produces possibilities.
Gateway enforces protocol.
Application enforces business logic.
```

That separation is the theoretical core.

---

# 16. Final distilled version

The entire theory can be summarized in one paragraph:

> An LLM is a stateless probabilistic function over tokens. By itself, it has no memory, no tools, no deterministic output contract, no provider portability, and no operational guarantees. A gateway exists to wrap this function in software-engineering discipline: canonical APIs, capability routing, failover, schema validation, tool protocols, prompt caching, reasoning controls, and observability. V1 solves provider connectivity. V2 solves provider capability abstraction. The purpose is not to make the model smarter; it is to make the model usable inside reliable production systems.