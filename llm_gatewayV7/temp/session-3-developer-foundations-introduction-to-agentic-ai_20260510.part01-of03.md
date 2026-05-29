---
title: "Session 3 - Developer Foundations & Introduction to Agentic AI"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmox60mn3000807pgvfpgiaft/lesson"
brain: "AI"
source_type: "article"
captured_at: "2026-05-10T12:45:14.966Z"
tags: []
word_count: 7615
---
## **Session 3 - Developer Foundations & Introduction to Agentic AI**

Welcome back! In the last two sessions, we opened the hood and looked at the engine — transformers, attention, embeddings, tokenization, scaling laws, alignment. You now understand WHY LLMs work. You understand the physics.

Today we take a very important step. We go from understanding the engine to actually driving the car. And not just driving — we're going to build the car.

By the end of today, you will have built your first AI agent. A real one. Not a chatbot. Not a wrapper around an API. An actual agent that can think, decide, act, and learn from what happened. But before we get there, we need to make sure you have the right tools in your hands.

## **Part 1: Python That Helps You Debug Agentic Systems**

I want to be honest with you about something.

Claude Code, Cursor, Copilot — these tools are incredible. I use them. You should use them. But they've created a dangerous illusion. People are shipping code they cannot read. They're building systems they cannot debug. And when something breaks at 2 AM — and it will — they stare at a stack trace and have no idea what to do.

In this course, you're going to build systems where an LLM makes decisions in a loop, calls functions, gets results, and makes more decisions. When this goes wrong — and trust me, it goes wrong in the most creative ways — you can't just re-prompt your Copilot. You need to pause execution, inspect the state, trace what happened, and understand WHY your agent chose to call the wrong tool or got stuck in an infinite loop.

These are not random Python tips. These are survival tools for building agentic systems.

## **code.interact() — Your Emergency Inspection Window**

The `code.interact()` function is a hidden gem in Python that allows you to drop into an interactive shell at any point in your script, inspect or modify variables, and then continue execution (if used correctly).

Let me show you the simplest version first:

```
import code

x = 42
y = "Hello TSAI"

# Drop into interactive shell
code.interact(local=locals())

print("This will execute if you use Ctrl+D")
```

\[IMAGE: Screenshot of running the above code, showing the interactive shell prompt with >>> where user types x and sees 42, types y and sees "Hello TSAI"\] **Caption: code.interact() drops you into a live Python shell where you can inspect and modify any variable in scope**

**What happens here?**

1.  The script runs until `code.interact(local=locals())`.
2.  The program pauses and enters an interactive shell where you can inspect and modify `x` and `y`.
3.  Exiting with `exit()` will terminate the script immediately, meaning **the next print statement will NOT run**.
4.  Exiting with `Ctrl+D` will NOT terminate the script immediately, meaning **the next print statement WILL run**.

But here's why this actually matters for you. Imagine you're building an agent and it calls the wrong tool. You want to freeze execution right before the tool call and see what the LLM actually returned:

```
import code
import json

def agent_loop(user_query):
    conversation = [{"role": "user", "content": user_query}]
    
    while True:
        llm_response = call_llm(conversation)
        
        # FREEZE HERE - inspect what the LLM actually said
        code.interact(local=locals())
        
        # Was it a tool call or final answer?
        parsed = json.loads(llm_response)
        if parsed.get("tool_name"):
            result = call_tool(parsed["tool_name"], parsed["arguments"])
            conversation.append({"role": "tool", "content": result})
        else:
            return parsed["answer"]
```

When you drop into that shell, you can type `llm_response` and see EXACTLY what the model returned. You can type `conversation` and see the full history. You can type `len(conversation)` to check how many turns deep you are. This is how you debug agents.

But remember, `code.interact()` is not a debugger. For that, we need something more powerful.

## **pdb — Python's Built-In Debugger**

The `pdb` module is Python's built-in interactive debugger. It allows you to **pause execution, inspect variables, step through code line-by-line, and set breakpoints** — all without modifying your script permanently.

```
from pdb import set_trace

x = 10
set_trace()  # debugger starts here
y = 20
print(x + y)
```

\[IMAGE: Screenshot of running this code, showing the (Pdb) prompt with the arrow pointing to y = 20 as the next line to execute\] **Caption: pdb pauses at set\_trace() and shows you exactly which line will execute next**

**What happens here?**

1.  The script runs, pauses at `set_trace()` and drops you into a debugging prompt (`(Pdb)`).
2.  You can **inspect variables, modify them and step through the code** interactively.
3.  Type `c` (continue) to resume execution.

Essential `pdb` commands:

**Command**

**Description**

`c` or `continue`

Resume execution until the next breakpoint

`h` or `help`

Show available commands

`s` or `step`

Execute the next line and step INTO functions

`n` or `next`

Execute the next line but DON'T step into functions

`p variable`

Print the value of a variable (`p x` or just `x`)

`pp variable`

Pretty-print variable (`pp my_dict`)

`q` or `quit`

Quit the debugger and stop execution

`b 10`

Set a breakpoint at line 10

`cl`

Clear all breakpoints

**Step-by-step debugging example:**

```
def add(a, b):
    result = a + b
    return result

x = 5
y = 15
from pdb import set_trace
set_trace()  # Debugger starts here

z = add(x, y)
print("Result:", z)
```

\[IMAGE: Terminal showing the full pdb session: starting at set\_trace, using p x (5), p y (15), s to step into add(), inspecting result (20), setting breakpoint at line 11 with b 11, continuing with c, seeing Result: 20\] **Caption: pdb lets you step INTO functions, inspect variables at every point, and set breakpoints — this is how you trace execution through complex agent code**

**The modern way:** In Python 3.7+, you can just write `breakpoint()` instead of importing pdb:

```
x = 10
breakpoint()  # same as from pdb import set_trace; set_trace()
y = 20
print(x + y)
```

**Why this matters for agents:** When your agent loop runs 5 iterations and produces garbage on iteration 3, you set a breakpoint inside the loop, step through iteration by iteration, and see exactly where the reasoning went wrong. You can inspect the conversation history at each turn. You can see what tool was called and what it returned. This is not optional knowledge — this is how professionals debug.

**Comparison: `pdb` vs `code.interact()`**

**Feature**

**`pdb` Debugger**

**`code.interact()` Interactive Shell**

Pause Execution

Yes (step-by-step)

Yes (interactive shell)

Step Through Code?

Yes

No

Inspect Variables?

Yes (`p var`)

Yes

Modify Variables?

Yes

Yes

Continue Execution?

Yes (`c`)

No (unless in a function)

Set Breakpoints?

Yes (`b line#`)

No

Best Use Case?

**Debugging** (tracing execution)

**Exploring** variables at a point

## **Python async and await — Because LLMs Are Slow**

Python's asyncio module allows you to write **asynchronous, non-blocking code**, making your program efficient, especially for I/O heavy tasks like web scraping, database queries, APIs, and — most importantly for us — **waiting for LLMs to respond**.

Think about it. A single LLM API call takes 1-5 seconds. If your agent needs to call the LLM 5 times in a row, that's 5-25 seconds of your program doing absolutely nothing except waiting. And if you're running multiple agents? Or calling multiple tools? You need async.

First, here's the **blocking** version:

```
import time

def say_hello():
    time.sleep(2)
    print("Hello World!")

def say_good_bye():
    time.sleep(2)
    print("GoodBye World!")

start = time.time()
say_hello()
say_good_bye()
total = time.time() - start
print(f"Total time for this version: {total:.2f} seconds")
```

This takes ~4 seconds because each function waits for the other to finish.

\[IMAGE: Terminal output showing "Hello World!" then "GoodBye World!" then "Total time for this version: 4.00 seconds"\] **Caption: Blocking code — each function waits for the previous one to finish. 2 + 2 = 4 seconds wasted.**

Now the **non-blocking** version:

```
import asyncio
import time

async def say_hello():
    await asyncio.sleep(2)  # Non-blocking sleep
    print("Hello World!")

async def say_good_bye():
    await asyncio.sleep(2)  # Non-blocking sleep
    print("GoodBye World!")

async def main():
    start = time.time()

    # Run both functions concurrently
    await asyncio.gather(say_hello(), say_good_bye())

    total = time.time() - start
    print(f"Total time for this version: {total:.2f} seconds")

# Run the async program
asyncio.run(main())
```

\[IMAGE: Terminal output showing "Hello World!" and "GoodBye World!" appearing together, then "Total time for this version: 2.00 seconds"\] **Caption: Non-blocking code — both functions run concurrently. 2 seconds total instead of 4. This is what async gives you.**

The key concepts:

1.  **`async def`** — Defines an **asynchronous function** (a coroutine)
2.  **`await`** — Pauses execution **until an async task completes**, but lets OTHER tasks run while waiting
3.  **`asyncio.run()`** — Starts the event loop (the engine that manages all the async tasks)
4.  **`asyncio.gather()`** — Runs multiple async tasks **concurrently**

**The common mistake that WILL bite you:**

```
async def call_llm(prompt):
    # This is an async function
    response = await client.chat.completions.create(...)
    return response

# WRONG - forgetting await
result = call_llm("Hello")  # result is a coroutine object, NOT the response!

# RIGHT
result = await call_llm("Hello")  # NOW result is the actual response
```

You WILL make this mistake. When your variable is `<coroutine object call_llm at 0x...>` instead of an actual response, now you know why.

## **New Python Essentials for Agentic Systems**

Here are a few more things you need in your toolkit. I'm going to teach these quickly because you'll use ALL of them in the hands-on section today.

**try/except — Because Everything Can Fail**

When you ask an LLM to respond in JSON, sometimes it wraps it in markdown. Sometimes it adds commentary. Sometimes it returns complete garbage. Your agent loop CANNOT crash because of this.

```
import json

llm_response = '```json\n{"tool": "calculate", "args": {"expr": "2+2"}}\n```'

# This will crash
data = json.loads(llm_response)  # JSONDecodeError!

# This won't
try:
    data = json.loads(llm_response)
except json.JSONDecodeError:
    # Strip markdown code fences and try again
    cleaned = llm_response.strip().strip('`').strip()
    if cleaned.startswith('json'):
        cleaned = cleaned[4:].strip()
    data = json.loads(cleaned)
```

**Type hints + dataclasses — Contracts Between Your LLM and Your Tools**

When your agent calls a tool, you need a clear contract: what fields does the LLM need to provide? What types should they be? Dataclasses give you this:

```
from dataclasses import dataclass

@dataclass
class ToolCall:
    name: str
    arguments: dict

@dataclass
class AgentResponse:
    tool_call: ToolCall | None = None
    final_answer: str | None = None

# Now when you parse the LLM's response:
response = AgentResponse(
    tool_call=ToolCall(name="calculate", arguments={"expression": "2**10"})
)

print(response.tool_call.name)       # "calculate"
print(response.tool_call.arguments)  # {"expression": "2**10"}
```

This becomes critical in Session 6 when we move to Pydantic for full validation. For now, dataclasses get you started.

**Decorators — Register Tools Without Maintaining a List**

```
# A simple tool registry
TOOLS = {}

def tool(func):
    """Decorator that registers a function as a tool"""
    TOOLS[func.__name__] = func
    return func

@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression"""
    return str(eval(expression))

@tool
def get_weather(city: str) -> str:
    """Get current weather for a city"""
    return f"Weather in {city}: 28°C, partly cloudy"

# Now TOOLS automatically contains both functions
print(TOOLS)
# {'calculate': <function calculate>, 'get_weather': <function get_weather>}

# Call any tool by name
result = TOOLS["calculate"](expression="2**10")
print(result)  # "1024"
```

This pattern — registering functions by name in a dictionary — is the foundation of how every tool system works, from MCP to OpenAI function calling. Get comfortable with it.

**Virtual environments — Non-negotiable**

```
# Create a virtual environment
python -m venv .venv

# Activate it
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Install dependencies
pip install google-generativeai  # or anthropic, or openai

# Or if you use uv (faster, recommended):
uv venv
source .venv/bin/activate
uv pip install google-generativeai
```

Every project. Every time. No exceptions. "It works on my machine" is not acceptable when you're building agentic systems that other agents need to interact with.

* * *

## **Part 2: Emergent Abilities — Why Agents Are Even Possible**

Before we talk about agents, we need to answer a fundamental question: **why NOW?**

People have been trying to build autonomous AI systems for decades. Expert systems in the 80s. Rule-based bots in the 2000s. Why is 2024-2026 different?

The answer is **emergence**.

## **What Are Emergent Abilities?**

First described in this amazing [paper](https://arxiv.org/pdf/2206.07682): emergent abilities refer to capabilities or behaviors that arise in LLMs as a result of their increased scale, even though they were **not explicitly programmed or anticipated** during their training or design. These abilities are often surprising and reflect complex interactions within the neural network that become possible only at sufficient scale of parameters and data.

\[IMAGE: Three charts side by side — "3 Digit Addition" (accuracy vs parameters for GPT-3, Gopher, Google LM), "Massive Multitask Language Understanding" (accuracy vs parameters), "Program Synthesis" (% samples solving task vs parameters). All show a flat line that suddenly shoots upward after a parameter threshold.\] **Caption: Emergent abilities appear suddenly at scale — not gradually. Zero capability, then sudden competence. This is a phase transition, not a smooth improvement.**

Let that sink in. These models don't gradually get better at arithmetic. They can't do it at all, and then suddenly they CAN. That's not engineering. That's physics. That's a phase transition, like water turning to ice.

**Characteristics:**

-   **Unpredictable:** Not explicitly encoded and often emerges without specific supervision
-   **Threshold Dependent:** These abilities typically appear when the model reaches a certain threshold size or complexity, crossing a "scaling threshold"
-   **Quantitative Shift:** The abilities represent a significant LEAP in performance to perform a new task, rather than a gradual improvement
-   **Generalization:** Often indicates the model's ability to generalize knowledge to tasks or domains it hasn't been trained on

**These abilities include:**

-   Few-shot and Zero-shot learning
-   In-context learning
-   Complex reasoning
-   Code generation and understanding
-   Common sense and world knowledge
-   Abstract thinking and metaphorical understanding
-   Translation and multilingual understanding
-   Social and cultural awareness
-   **Tool use and API integration** — this one matters most for us

**Theoretical Explanation for Emergence:**

-   **Scale as a Driver:** Tied to scale and diversity of data
-   **Representation Learning:** The model learns to represent data in increasingly rich, structured ways
-   **Phase Transition:** Similar to phase change in Physics! Just like water molecules don't gradually become ice — they're liquid until they hit 0°C and then suddenly crystallize — neural networks exhibit sudden capability jumps at certain parameter thresholds.

## **Parameter Threshold Trends**

\[IMAGE: Table showing the evolution of emergent abilities across model scales\] **Caption: As models got more efficient (Chinchilla → LLaMA → fine-tuned models), emergent abilities appeared at SMALLER scales. A fine-tuned 7B model in 2024 shows behaviors that required 175B in 2020.**

Year

Model

Scale (Parameters)

Key Emergent Behaviors

2020

GPT-3

175B

Few-shot learning, reasoning, code generation

2022

Chinchilla

70B

Efficient scaling, emergence at smaller sizes

2023

LLaMA

7B-13B

Zero-shot, multilingual, reasoning

2023

Falcon-40B

40B

Comparable to GPT-3 in language tasks

2024

Fine-tuned LLaMA

7B

Instruction-following, reasoning via fine-tuning

## **The 2025-2026 Update: A New Kind of Emergence**

Everything above was true in 2024. But something new has happened since then.

A new emergent ability has appeared: **internal reasoning**.

Models like Claude (with extended thinking), OpenAI's o-series (o1, o3), and Gemini (with thinking mode) have demonstrated something remarkable — they can think step by step INTERNALLY before responding. They can:

-   Break complex problems into sub-problems
-   Consider multiple approaches and evaluate them
-   Catch their own mistakes before outputting an answer
-   Reason about uncertainty and ask for clarification

This is not just "chain of thought prompting" where we tell the model to think step by step. This is the model CHOOSING to think deeply, allocating more compute to harder problems.

Year

Model

What's New

2025

Claude 4.x (thinking)

Internal reasoning chains, extended thinking for complex problems

2025

OpenAI o-series (o1, o3)

Test-time compute scaling — spending more time on harder problems

2025

Gemini 2.x (thinking)

Multi-modal reasoning, thinking across text + images + code

2025-26

Llama 4, Qwen 3, Phi-4

Open-source reasoning models catching up fast

**Why does this matter for agents?**

Because the "brain" of your agent just got dramatically better at the ONE thing agents need most: **deciding what to do next**. When your agent has 10 tools available and a complex user request, a reasoning model doesn't just pattern-match — it THINKS about which tools to use, in what order, and what could go wrong.

The emergent ability that makes this entire course possible is **tool use and instruction following**. Without it, we'd be writing rule-based systems. With it, we can give an LLM a set of tools and a goal, and it will figure out how to achieve that goal. That's the magic. And it only works because of emergence.

* * *

## **Part 3: What Are AI Agents?**

In our previous sessions, we explored transformer architecture and dove into LLM internals and SFT. Today we're moving a step forward by examining how these foundation models can be transformed into something more dynamic and autonomous — AI agents.

\[IMAGE: Diagram showing AI System branching into three: LLM (generates answers without external knowledge or memory), RAG (retrieves context from external sources for informed answers), AI Agent (integrates memory, reasoning, and tools for dynamic interactions)\] **Caption: An AI system can operate at three levels of capability. Today we're going from the left to the right.**

**Defining AI Agents:**

An AI agent is a system that can perceive its environment, make decisions, and take actions to achieve specific goals. Unlike a standard LLM that simply responds to prompts, an agent has a purpose, persistence, and the ability to interact with its world.

Let me 