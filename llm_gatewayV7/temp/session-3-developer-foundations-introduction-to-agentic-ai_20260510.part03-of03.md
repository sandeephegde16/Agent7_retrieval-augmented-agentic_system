handle the mess.

**Step 5: Robust Parsing**

```
def parse_llm_response(response_text: str) -> dict:
    """Parse the LLM's response, handling common formatting issues"""
    text = response_text.strip()
    
    # Remove markdown code fences if present
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first and last lines (the fences)
        lines = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
        text = "\n".join(lines).strip()
        # Remove language identifier (e.g., "json")
        if text.startswith("json"):
            text = text[4:].strip()
    
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Last resort: try to find JSON in the response
        import re
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError(f"Could not parse LLM response: {text}")
```

This is a pattern you'll use throughout the course. LLMs are messy. Your parsing code must be resilient.

**Step 6: Call the Tool and Feed Results Back**

Now the key insight: after we get a tool result, we need to send it BACK to the LLM so it can decide what to do next. This is where the "loop" starts to form.

```
user_message = "What's the weather in Mumbai and is it hotter than 30 degrees?"

# Build conversation history
conversation = f"{system_prompt}\n\nUser: {user_message}"

# First LLM call
response = model.generate_content(conversation)
parsed = parse_llm_response(response.text)
print(f"LLM says: {json.dumps(parsed, indent=2)}")

# It should ask for weather tool
if "tool_name" in parsed:
    tool_name = parsed["tool_name"]
    tool_args = parsed["tool_arguments"]
    
    # Call the tool
    tool_result = tools[tool_name](**tool_args)
    print(f"\nTool '{tool_name}' returned: {tool_result}")
    
    # Feed the result back to the LLM
    conversation += f"\n\nAssistant: {response.text}"
    conversation += f"\n\nTool Result ({tool_name}): {tool_result}"
    conversation += "\n\nBased on the tool result, please provide your response."
    
    # Second LLM call
    response2 = model.generate_content(conversation)
    parsed2 = parse_llm_response(response2.text)
    print(f"\nLLM final response: {json.dumps(parsed2, indent=2)}")
```

Look at what just happened. The LLM couldn't answer the question on its own. It asked for a tool. We called the tool. We gave the result back. The LLM used that real data to give a proper answer. **That's an agent.**

**Step 7: Put Everything in a Loop**

Now let's put it all together — the full agent loop:

```
import google.generativeai as genai
import json
import re
import math
import os

# --- Configuration ---
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash')

# --- System Prompt ---
system_prompt = """You are a helpful AI agent that can use tools to answer questions accurately.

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

IMPORTANT: 
- Respond with ONLY the JSON. No other text.
- Use tools when you need real data or calculations.
- After receiving a tool result, either use another tool or provide your final answer.
"""

# --- Tools ---
def calculate(expression: str) -> str:
    try:
        allowed = {"math": math, "abs": abs, "round": round, "pow": pow}
        result = eval(expression, {"__builtins__": {}}, allowed)
        return json.dumps({"result": str(result)})
    except Exception as e:
        return json.dumps({"error": str(e)})

def get_weather(city: str) -> str:
    weather_data = {
        "Mumbai": "32°C, Humid, Partly Cloudy",
        "Delhi": "28°C, Clear Sky",
        "London": "15°C, Rainy",
        "New York": "22°C, Sunny",
        "Tokyo": "26°C, Windy",
    }
    weather = weather_data.get(city, f"Weather data not available for {city}")
    return json.dumps({"weather": weather})

def search_notes(query: str) -> str:
    notes = [
        {"title": "Meeting Agenda", "content": "Discuss Q3 targets, review agent architecture"},
        {"title": "Shopping List", "content": "Milk, eggs, bread, coffee"},
        {"title": "Project Ideas", "content": "Build a stock monitoring agent, voice assistant"},
    ]
    results = [n for n in notes if query.lower() in n["title"].lower() or query.lower() in n["content"].lower()]
    return json.dumps({"results": results if results else "No notes found"})

tools = {
    "calculate": calculate,
    "get_weather": get_weather,
    "search_notes": search_notes,
}

# --- Response Parser ---
def parse_llm_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
        text = "\n".join(lines).strip()
        if text.startswith("json"):
            text = text[4:].strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError(f"Could not parse: {text}")

# --- The Agent Loop ---
def run_agent(user_query: str, max_iterations: int = 5):
    print(f"\n{'='*60}")
    print(f"User: {user_query}")
    print(f"{'='*60}")
    
    # Build initial conversation
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_query},
    ]
    
    for iteration in range(max_iterations):
        print(f"\n--- Iteration {iteration + 1} ---")
        
        # Build the prompt from message history
        prompt = ""
        for msg in messages:
            if msg["role"] == "system":
                prompt += msg["content"] + "\n\n"
            elif msg["role"] == "user":
                prompt += f"User: {msg['content']}\n\n"
            elif msg["role"] == "assistant":
                prompt += f"Assistant: {msg['content']}\n\n"
            elif msg["role"] == "tool":
                prompt += f"Tool Result: {msg['content']}\n\n"
        
        # Call the LLM
        response = model.generate_content(prompt)
        response_text = response.text
        print(f"LLM Response: {response_text}")
        
        # Parse the response
        try:
            parsed = parse_llm_response(response_text)
        except (ValueError, json.JSONDecodeError) as e:
            print(f"Parse error: {e}")
            print("Asking LLM to try again...")
            messages.append({"role": "assistant", "content": response_text})
            messages.append({"role": "user", "content": "Please respond with valid JSON only."})
            continue
        
        # Check if it's a final answer
        if "answer" in parsed:
            print(f"\n{'='*60}")
            print(f"Agent Answer: {parsed['answer']}")
            print(f"{'='*60}")
            return parsed["answer"]
        
        # It's a tool call
        if "tool_name" in parsed:
            tool_name = parsed["tool_name"]
            tool_args = parsed.get("tool_arguments", {})
            
            print(f"Calling tool: {tool_name}({tool_args})")
            
            if tool_name not in tools:
                print(f"Unknown tool: {tool_name}")
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "tool", "content": json.dumps({"error": f"Unknown tool: {tool_name}"})})
                continue
            
            # Execute the tool
            tool_result = tools[tool_name](**tool_args)
            print(f"Tool Result: {tool_result}")
            
            # Add to conversation history
            messages.append({"role": "assistant", "content": response_text})
            messages.append({"role": "tool", "content": tool_result})
    
    print("\nMax iterations reached. Agent could not complete the task.")
    return None


# --- Run it! ---
if __name__ == "__main__":
    # Test 1: Simple tool call
    run_agent("What is the weather in Mumbai?")
    
    # Test 2: Calculation
    run_agent("What is 2 raised to the power of 10, plus the square root of 144?")
    
    # Test 3: Multi-step reasoning
    run_agent("Search my notes for project ideas, then tell me the weather in Tokyo so I can decide if I should work from a cafe there.")
    
    # Test 4: Something that needs multiple tools
    run_agent("Calculate the sum of exponential values of the first 6 Fibonacci numbers")
```

\[IMAGE: Terminal output showing the agent running Test 1 — Iteration 1: LLM responds with tool call to get\_weather("Mumbai"), tool returns "32°C, Humid, Partly Cloudy", Iteration 2: LLM responds with final answer "The weather in Mumbai is 32°C, Humid, and Partly Cloudy."\] **Caption: The agent loop in action — the LLM decides it needs the weather tool, we call it, feed the result back, and the LLM gives a grounded answer.**

\[IMAGE: Terminal output showing the agent running Test 4 — multiple iterations, first calling calculate for Fibonacci numbers, then calculating exponentials, then summing them up across 3-4 iterations\] **Caption: Multi-step reasoning — the agent uses the calculate tool multiple times, building on previous results. Each iteration adds to the conversation history.**

**Let's look at what's happening visually:**

```
User Query: "What's the weather in Mumbai and is it hotter than 30°C?"
    │
    ▼
┌──────────────────────────────────────────────┐
│ LLM (system prompt + conversation history)   │
│                                              │
│ Thinks: "I need real weather data for Mumbai"│
│ Returns: {"tool_name": "get_weather",        │
│           "tool_arguments": {"city":"Mumbai"}}│
└──────────────┬───────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────┐
│ Execute: get_weather("Mumbai")               │
│ Result: {"weather": "32°C, Humid, Cloudy"}   │
└──────────────┬───────────────────────────────┘
               │
               ▼
        Append to history
               │
               ▼
┌──────────────────────────────────────────────┐
│ LLM (system prompt + UPDATED history)        │
│                                              │
│ Thinks: "32°C > 30°C, so yes, it's hotter"  │
│ Returns: {"answer": "The weather in Mumbai   │
│  is 32°C. Yes, it is hotter than 30°C."}    │
└──────────────┬───────────────────────────────┘
               │
               ▼
          Final Answer!
```

**This is it.** This is the pattern. Everything else in this course — MCP, multi-agent systems, DAG execution, browser agents, computer use — is built on top of this loop. The tools get more sophisticated. The planning gets smarter. The memory gets persistent. But the core loop is always:

**LLM decides → Tool executes → Result feeds back → LLM decides again**

Burn this into your brain. Draw it from memory. If you understand this loop deeply, you understand agents.

* * *

## **Part 6: Why You Must Code Without AI**

Before we close, I need to say something important.

You just built an agent. Congratulations. But I want you to ask yourself honestly: **could you have written that code without Copilot? Without ChatGPT?**

Here's the uncomfortable truth. There are people right now who can get Claude to write them an entire agent framework. They can prompt their way to a working demo. But when it breaks — when the LLM returns unexpected JSON, when the tool throws an exception they didn't anticipate, when the loop runs forever — they're stuck. They can't read the stack trace. They can't reason about the control flow. They can't set a breakpoint and step through the logic.

**The agents you're building in this course will generate code.** Session 17 is literally about coding agents. If you can't evaluate the code your agent produces, you can't trust your agent. You're building a system you don't understand, and that's dangerous.

Here's my ask: for the rest of this course, there will be moments where I'll ask you to code without AI assistance. Not because AI tools are bad — they're amazing. But because you need to know that the floor beneath you is solid. That if all the AI tools disappeared tomorrow, you could still build.

The best agent developers I know don't use AI to write code they don't understand. They use AI to write code FASTER that they ALREADY understand. There's a massive difference.

* * *

## **Assignment**

Make a simple Agentic AI Chrome Plugin!

-   In the first assignment, you made a simple Chrome Plugin
    
-   In the second assignment, you added LLM to it
    
-   In this, third assignment, you need to make a **Chrome Agentic AI Plugin**!
    
-   Now the expectation is:
    
    -   You ask your LLM something it cannot do (or would hallucinate, or would internally call its own Agent, which Gemini can do!), for example:
        -   **Calculations:** Calculate the sum of exponential values of the first 6 Fibonacci Numbers
        -   **External Tool/Framework Use:** Find the top OTT series this week and send them to me on Telegram/Email
        -   **Continuous Monitoring:** Track the price of a Stock (or Temperature) and update me as soon as it crosses X value
        -   **Multi-step Research:** Find the news about a particular stock and link it with its price changes (e.g. search news about Ola in the last 1 month and news date, then see how the stock moved on those dates, and then link this data)
    -   So to achieve this assignment you must:
        -   Call your LLM multiple times:
            -   Query→LLM Response→Tool Call:Tool Result→Query→LLM Response→Tool Call:Tool Result→Query→LLM Response→Result
        -   Each time your Query stores "ALL" past interaction
            -   **Query1**→LLM Response→Tool Call:Tool Result→**Query2**→LLM Response→Tool Call:Tool Result→**Query3**→LLM Response→Result
    -   **NEW:** Your extension must display the agent's reasoning chain — show each tool call and result, not just the final answer
    -   **NEW:** You must have at least 3 custom tool functions (pick functions relevant to YOUR use case — each student should have different tools!)
    -   Keep things very simple.
-   Submission: A YouTube video that shows how your Agent works on your Chrome Plugin AND copy-paste your LLM logs.
    

* * *

## **Video**

Studio

GMeet