ask you three questions:

1.  What is an LLM?
2.  What is RAG?
3.  What are AI Agents?

If your answers are fuzzy, that's OK. Let's make them crystal clear.

## **Key Distinctions: LLMs vs RAG vs AI Agents**

**Standard LLMs:**

\[IMAGE: Mind map with "Standard LLMs" in center, branching to: Interaction Model (Single Interaction, No Ongoing Context), Goals (Casual Language Modeling, Next Token Prediction), Functionality (Text Prediction), Context Limitations (Prompt Window, Lack of Continuity), Reactivity (User-Prompted)\] **Caption: Standard LLMs are sophisticated prediction engines — input in, text out, everything forgotten.**

Here's what an LLM call looks like in code:

```
import google.generativeai as genai

genai.configure(api_key="YOUR_KEY")
model = genai.GenerativeModel('gemini-2.0-flash')

response = model.generate_content("What is the weather in Mumbai right now?")
print(response.text)
# "The weather in Mumbai is typically warm and humid..."
# This is a GUESS. It has no idea what the actual weather is right now.
```

-   Function primarily as **sophisticated text prediction engines**
-   Process **input → generate output** in a single interaction
-   Have **no inherent goals** beyond *Casual Language Modeling* or next token prediction
-   Are **reactive systems** that respond only when prompted
-   **Forget context** outside the prompt window

The most important thing to understand: **an LLM is a function.** `text_in → text_out`. Nothing more. Everything else we build in this course is scaffolding AROUND this function.

**Retrieval-Augmented Generation (RAG)**

\[IMAGE: Mind map with "Retrieval-Augmented Generation" in center, branching to: Retrieval Mechanisms (Vector Databases, Search Engines, Knowledge Graphs), Enhanced Functionality (External Knowledge Sources, Grounded Responses), Accuracy Improvement (Verified External Data, Improved Accuracy), Reactivity (Query Response, No Independent Decision-Making), Lack of Autonomy (No Self-Initiation, No Long-Term Objectives)\] **Caption: RAG makes LLMs smarter by grounding them in real data — but they still can't DO anything.**

Here's what RAG looks like in code:

```
# Step 1: User asks a question
query = "What is our company's refund policy?"

# Step 2: RETRIEVE relevant documents from a vector database
relevant_docs = vector_db.search(query, top_k=3)
# Returns: ["Refunds are processed within 14 days...", "Full refund for items...", ...]

# Step 3: GENERATE answer using retrieved context
context = "\n".join(relevant_docs)
response = model.generate_content(
    f"Based on these documents:\n{context}\n\nAnswer: {query}"
)
print(response.text)
# Now the answer is GROUNDED in real company data, not hallucinated
```

-   Extends LLMs by **fetching relevant information from external knowledge sources**
-   Uses **retrieval mechanisms** (vector databases, search engines, knowledge graphs) to **ground responses** in external facts
-   Improves **accuracy** and **reduces hallucinations** compared to standard LLMs
-   Still **reactive**, responding only to queries, without independent decision-making
-   **Lacks autonomy** — it doesn't self-initiate actions or maintain long-term objectives

RAG makes LLMs smarter but not more capable. It can answer "what is the refund policy?" but it **cannot process a refund**.

**AI Agents:**

\[IMAGE: Diagram showing "Unified Intelligence in AI Agents" with upward arrows representing: Advanced Functionality (AI Agents use LLMs for complex, advanced functionalities), Ongoing Objectives (They autonomously pursue ongoing objectives over time), Initiation of Actions (AI Agents initiate actions independently), Integration with External Tools (They integrate with tools and APIs for enhanced operations), Memory and Planning (AI Agents retain memory and plan multi-step tasks)\] **Caption: AI Agents are LLMs that can ACT, not just SPEAK. They have goals, tools, memory, and autonomy.**

Here's what an agent looks like in code (simplified):

```
# An agent is an LLM in a LOOP with TOOLS
conversation_history = []
tools = {"calculate": calculate, "get_weather": get_weather, "search": search}

while not done:
    # Ask the LLM what to do next
    response = model.generate_content(system_prompt + conversation_history)
    
    # Did it decide to use a tool?
    if response.has_tool_call:
        tool_name = response.tool_call.name
        result = tools[tool_name](**response.tool_call.arguments)
        conversation_history.append({"tool": tool_name, "result": result})
    else:
        # It decided it has the final answer
        done = True
        print(response.final_answer)
```

-   **Use LLMs as their "brain"** but extend far beyond text prediction
-   Maintain **ongoing objectives** and autonomously work toward them over time
-   **Can initiate actions** without human prompting
-   Connect to **external tools, APIs, and real-world systems** (now using MCP — more in Session 4)
-   Can **retain memory**, plan multi-step tasks, and reason about goals
-   Enable **long-term decision-making**, unlike standard LLMs or RAG systems

## **The Three Core Pillars of Agency**

\[IMAGE: Three stacked colored bars (Goal-Directed Behavior on top, Interactive Capability in middle, Autonomous Decision-Making on bottom) merging into an arrow pointing right, labeled "Defining Agent Characteristics"\] **Caption: Three pillars that together define what makes something an "agent" versus just a program.**

What truly defines an agent comes down to three essential characteristics:

1.  **Goal-Directed Behavior:** An agent has specific objectives it works to accomplish. These goals provide direction and purpose to its actions.
    
    *Example:* Consider a customer service agent. Its goal isn't just to respond to messages but to **solve customer problems** with minimal escalation to human representatives.
    
2.  **Interactive Capacity:** Agents don't exist in isolation — they interact with their environment, whether that's a digital ecosystem, databases, other software, or even the physical world through connected systems. (Now via MCP — we'll cover this in depth in Session 4)
    
    *Example:* A calendar scheduling agent doesn't just suggest times for meetings — it actively checks the calendar, sends invitations, and updates appointments based on responses.
    
3.  **Autonomous Decision-Making:** Perhaps most importantly, agents can make decisions without continuous human guidance. They can evaluate situations, choose between options, and initiate actions.
    
    *Example:* A research agent might decide which source to investigate, extract relevant information, synthesize findings, and even formulate new questions to explore — all with minimal human intervention.
    

## **Core Capabilities of AI Agents**

For these three pillars to function effectively, agents need several foundational capabilities:

\[IMAGE: Central node "Foundational Capabilities" connected to three boxes: "Reasoning Mechanisms" (Deductive Reasoning, Inductive Reasoning, Abductive Reasoning), "Memory Systems" (Working Memory, Long-term Memory), "Autonomous Action" (Action Space, Action Selection, Execution)\] **Caption: The three foundational capabilities that make the pillars of agency work in practice.**

**1\. Reasoning Mechanisms:**

Types of Reasoning:

-   **Deductive reasoning:** Drawing logical conclusions from premises *If A is true, and A → B, then B must be true!*
    
-   **Inductive reasoning:** Forming generalizations from specific observations *I've seen multiple examples of X leading to Y, so X likely causes Y.*
    
-   **Abductive reasoning:** Making best guesses on incomplete information *Given symptoms A, B, and C, the most probable cause is D.*
    

**Why is Advanced Reasoning Possible Today?** The ability of AI agents to reason effectively stems from the **emergent capabilities** of LLMs we just discussed. These capabilities arise **only beyond a certain model scale**, where the model exhibits behaviors not explicitly programmed, such as:

-   *Complex pattern recognition* — identifying relationships across vast knowledge domains
-   *Implicit knowledge synthesis* — drawing conclusions from scattered pieces of information
-   *Meta-cognition* — assessing its own reasoning and refining its thought process

We'll go much deeper into reasoning and planning in Session 5. For today, just understand that reasoning is what allows an agent to DECIDE which tool to call and what arguments to pass.

**2\. Memory Systems:**

-   **Working Memory:**
    
    -   Maintains immediate context and recent interactions
    -   Enables coherent multi-turn conversations and tasks
    -   In our agents today, this is simply the `conversation_history` list — every message, every tool call, every result, accumulated in order
-   **Long-term Memory:**
    
    -   Stores information persistently across sessions
    -   Enables recall of past interactions, preferences, and learned patterns
    -   Often implemented through vector databases or other retrieval systems
    -   We'll build full memory systems in Session 7

**3\. Autonomous Action:**

-   **Action Space:**
    
    -   The set of all possible actions an agent can take
    -   This may include API calls, database queries, tool usage, or text generation
    -   In our agent today: the tools dictionary defines the action space
-   **Action Selection:**
    
    -   Evaluating which actions best serve the current goal
    -   Balancing exploration (trying new approaches) vs. exploitation (using proven methods)
    -   In our agent today: the LLM decides this based on the system prompt and conversation history

* * *

## **Part 4: State of the Art — The Agentic AI Landscape in 2026**

Now before we build, let's understand the world we're building in. Things have moved FAST. Here's what you need to know.

## **The Protocol Stack Revolution**

The biggest structural change in the agentic AI world is the emergence of three standardized protocols. Think of them like the TCP/IP stack for AI:

\[IMAGE: Three-layer stack diagram. Bottom layer: "MCP — Agent ↔ Tools" (blue). Middle layer: "A2A — Agent ↔ Agent" (green). Top layer: "A2UI / AG-UI — Agent ↔ User Interface" (purple). Arrow on the side labeled "The Agentic Protocol Stack"\] **Caption: Three protocols that together define how agents interact with tools, other agents, and users. By Session 14, you'll have built on all three.**

Layer

Protocol

What It Connects

Status in 2026

**Tools**

**MCP** (Anthropic)

Agent ↔ Tools/APIs

Mature, industry standard. Claude, Cursor, VS Code, 1000+ servers. You'll learn this in **Session 4**.

**Agents**

**A2A** (Google)

Agent ↔ Agent

Production-ready. 50+ partners, Linux Foundation governance. Agent Cards for discovery. You'll learn this in **Session 13**.

**UI**

**A2UI / AG-UI**

Agent ↔ User Interface

Emerging. Agents generating their own UIs. A2UI (Google, declarative), AG-UI (CopilotKit/Oracle/Microsoft, streaming). You'll learn this in **Session 14**.

In V2, we focused heavily on MCP. In V3, you'll master all three layers. By the end, your agent will be able to use tools (MCP), coordinate with other students' agents (A2A), and generate dynamic UIs for users (A2UI/AG-UI).

Let's look at some mind-blowing MCP examples that show what's already possible:

-   [Blender MCP](https://www.youtube.com/watch?v=oN1LoMz-6VM) — An AI agent that can CREATE 3D models in Blender just by talking to it
-   [Cursor Talk to Figma MCP](https://github.com/sonnylazuardi/cursor-talk-to-figma-mcp) — Design in Figma by describing what you want
-   [List of MCP Servers](https://github.com/modelcontextprotocol/servers) — Official list maintained by Anthropic
-   [Awesome MCP Servers](https://github.com/appcypher/awesome-mcp-servers) — Community-curated list

The know-how on Agentic AI has moved from "knowing the framework" to "building protocol-based tools." MCP is still young and will see a lot of evolution, but the pattern is clear: **tools are becoming standardized, and agents that speak the protocol win.**

## **The Autonomy Frontier**

The other big shift is how autonomous agents have become. Let me show you the spectrum:

**Level 1: Chat Assistants (2023)** You type, it responds. ChatGPT, Claude chat. One turn at a time. No tools, no memory.

**Level 2: Tool-Using Agents (2024)** The agent can call functions. Gemini can search the web. Claude can use tools. But still reactive — you ask, it acts.

**Level 3: Autonomous Agents (2025-2026)** This is where it gets interesting:

-   **Claude Code / Cursor / Windsurf** — Coding agents that read your entire codebase, understand the architecture, write code, run tests, fix failures, and commit. They don't just answer questions about code — they WRITE code.
    
-   **Anthropic Computer Use / OpenAI Operator** — Agents that can see your screen, move the mouse, click buttons, fill forms. They operate your computer like a human would.
    
-   **Karpathy's autoresearch** — Perhaps the purest example of agent autonomy. Three files. The agent modifies code, trains for exactly 5 minutes, checks if the result improved, keeps or discards (via git commit/reset), and repeats. ~100 experiments overnight while the human sleeps. The key principle: **"Human programs the program, not the code."** You don't touch Python. You iterate on `program.md` — the markdown instructions that shape agent behavior.
    
-   **OpenClaw / Arcturus** — Full agentic platforms with channels (WhatsApp, Telegram, Slack, Discord), voice, browser automation, container isolation, DAG execution engines. These are the systems you'll learn to build in this course.
    

**Level 4: Multi-Agent Systems (2026)** Multiple autonomous agents coordinating via A2A protocol. Your agent discovers other agents, delegates subtasks, synthesizes results. This is Session 13.

## **What "Best in the World" Means by Session 19**

By the time you finish this course, you should be able to:

1.  Build a multi-agent DAG executor from scratch
2.  Wire it to any channel (WhatsApp, Slack, Discord, voice) in a day
3.  Give it browser autonomy and computer use
4.  Give it sandboxed code execution in containers
5.  Make it remember, learn preferences, and recall past workflows
6.  Deploy with observability and cost controls
7.  Evaluate and benchmark against GAIA-level tasks
8.  Expose it as a platform API that other agents call (A2A)
9.  Have it generate dynamic UIs for users (A2UI/AG-UI)
10.  Have it operate autonomously on event streams without human prompting

That's the bar. Today we start with #1 — the simplest possible version of an agent. One agent, one loop, a few tools. But this is the seed from which everything else grows.

* * *

## **Part 5: Hands-On — Let's Build Your First Agent**

Enough theory. Let's build.

We're going to build a simple agent step by step. No frameworks. No LangChain. No CrewAI. Just Python and an LLM API. You'll understand every single line.

Here's what we'll do:

-   First, let's play with the LLM
-   Then give it a system prompt that makes it behave like an agent
-   Define tools as Python functions
-   Check if the LLM responds properly with tool calls
-   Parse its results
-   Call the functions
-   Put everything in a loop

**Step 1: Talk to an LLM**

Let's start simple. Just call the API and see what comes back.

```
import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash')

response = model.generate_content("What is 2 raised to the power of 10?")
print(response.text)
```

Run this. You'll get something like "2^10 = 1024." Great. The LLM knows math (sort of).

Now try:

```
response = model.generate_content("What is the current temperature in Mumbai?")
print(response.text)
```

It'll give you a plausible-sounding answer. But it's WRONG. It has no idea what the actual temperature is right now. It's making it up based on patterns. This is the gap we need to fill.

**Step 2: Give It a System Prompt That Makes It an Agent**

We need to tell the LLM: "You have tools. When you need real-world data or calculations, use them. Respond in a structured format so I can parse your answer."

```
system_prompt = """You are a helpful AI agent that can use tools to answer questions.

You have access to the following tools:

1. calculate(expression: str) -> str
   Evaluate a mathematical expression. Example: calculate("2**10")

2. get_weather(city: str) -> str
   Get the current weather for a city. Example: get_weather("Mumbai")

3. search_notes(query: str) -> str
   Search through user's notes. Example: search_notes("meeting agenda")

You must respond in ONE of these two JSON formats:

If you need to use a tool:
{"tool_name": "<name>", "tool_arguments": {"<arg_name>": "<value>"}}

If you have the final answer:
{"answer": "<your final answer>"}

IMPORTANT: Respond with ONLY the JSON. No other text. No markdown. No code fences.
"""
```

Notice what we're doing: we're converting an LLM into an agent by constraining its output format. The LLM doesn't "know" it's an agent. We're giving it a role, tools, and a structured output format. The intelligence comes from the model. The structure comes from us.

**Step 3: Define Tools as Python Functions**

```
import json
import math

def calculate(expression: str) -> str:
    """Evaluate a mathematical expression safely"""
    try:
        # Using a safer eval with limited scope
        allowed_names = {"math": math, "abs": abs, "round": round}
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        return json.dumps({"result": str(result)})
    except Exception as e:
        return json.dumps({"error": str(e)})

def get_weather(city: str) -> str:
    """Get current weather for a city (simulated for now)"""
    # In a real agent, this would call a weather API
    weather_data = {
        "Mumbai": "32°C, Humid, Partly Cloudy",
        "Delhi": "28°C, Clear Sky",
        "London": "15°C, Rainy",
        "New York": "22°C, Sunny",
    }
    weather = weather_data.get(city, f"Weather data not available for {city}")
    return json.dumps({"weather": weather})

def search_notes(query: str) -> str:
    """Search through user's notes (simulated)"""
    notes = [
        {"title": "Meeting Agenda", "content": "Discuss Q3 targets, review agent architecture"},
        {"title": "Shopping List", "content": "Milk, eggs, bread, coffee"},
        {"title": "Project Ideas", "content": "Build a stock monitoring agent, voice-based assistant"},
    ]
    results = [n for n in notes if query.lower() in n["title"].lower() or query.lower() in n["content"].lower()]
    return json.dumps({"results": results if results else "No notes found matching your query"})

# Register tools in a dictionary
tools = {
    "calculate": calculate,
    "get_weather": get_weather,
    "search_notes": search_notes,
}
```

See that `tools` dictionary at the bottom? That's our tool registry. When the LLM says "call calculate with expression 2\*\*10", we look up `tools["calculate"]` and call it. Simple.

**Step 4: Check If the LLM Responds Properly**

Let's test if our system prompt actually makes the LLM respond in the right format:

```
user_message = "What is the weather in Mumbai?"

response = model.generate_content(
    f"{system_prompt}\n\nUser: {user_message}"
)

print("Raw LLM response:")
print(response.text)
print()

# Try to parse it
try:
    parsed = json.loads(response.text)
    print("Parsed successfully!")
    print(json.dumps(parsed, indent=2))
except json.JSONDecodeError as e:
    print(f"Failed to parse: {e}")
    print("This is why we need robust parsing!")
```

Run this a few times. Sometimes the LLM will be perfect. Sometimes it'll add commentary or wrap it in markdown code fences. This is REALITY. LLMs are not deterministic. Your code must 