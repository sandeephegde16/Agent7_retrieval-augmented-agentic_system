what we discussed in the last session, "Prompt is everything". Models **have** the logic to do anything; we need to activate that logic.

For the curious minds:

-   In the first few layers, generic embeddings are converted into their proper meaning. For example, the embedding for pitch in this sentence is the same:

```
The coach asked the singer to pitch her voice correctly 
before stepping onto the pitch to pitch his idea for a new 
stadium while dodging a fast pitch from the opposing team.
```

```
791, 7395, 4691, 279, 23597, 311, 9846, 1077, 7899,
12722, 1603, 36567, 8800, 279, 9846, 311, 9846, 81
3, 4623, 369, 264, 502, 24833, 1418, 32189, 3252, 2
64, 5043, 9846, 505, 279, 31322, 2128, 13
```

Whereas there are 4 different meanings for every use:

-   adjust vocal tone
    
-   sports field
    
-   present an idea
    
-   thrown ball
    
-   In the next layers, these logics are stored, and are activated to figure out, now since we know the actual input, what should we do next
    
-   Let's check out [this link](https://transformer-circuits.pub/2025/attribution-graphs/static_js/attribution_graphs/index.html?slug=calc-23-plus-28&clickedId=18_25888550_-0) and explore a little.
    

## **Chain-of-Thought (CoT) Prompting**

## **The Inner Workings of Chain-of-Thought Reasoning**

**What is CoT Prompting?**

"Chain-of-thought prompting" is (was) a technique used in prompting language models like ChatGPT to improve reasoning and problem-solving by encouraging step-by-step thinking. Instead of asking a question directly and expecting an immediate answer, you guide the model to explain its thorough process - just like how humans solve complex problems by thinking out loud:

```
Prompt: What is 27 × 46?
Model answer: 1242
```

```
Prompt: What is 27 × 46? Let's think step by step.
Model answer:

First, break 46 into 40 + 6.

Multiply 27 × 40 = 1080.

Multiply 27 × 6  = 162.

Add both: 1080 + 162 = 1242.
```

**CoT**:

-   helps the model **reason better**, especially for logic, math, or multi-step questions
-   makes the output **mode interpretable** - you can follow the logic
-   useful in tasks like **math, coding, logic puzzles, ethics, legal reasoning,** etc.

## **Zero-shot CoT vs. Few-shot CoT**

At first glance, CoT seems like a simple prompting trick. But under the hood, it's activating deeply embedded reasoning patterns in the model.

-   **Zero-shot CoT** (e.g. "Let's solve this step by step.") relies on **triggering latent reasoning** abilities without examples.
-   **Few-shot CoT**, by contrast, gives the model **explicit examples** of multi-step reasoning. This helps it "pattern match" and reuse known reasoning structures.

Both are effective - but they operate differently:

-   Zero-shot CoT **nudges** the model into reasoning.
-   Few-shot CoT **gives** the model with reasoning *templates*.

## **The magic of "Let's Solve this Step by Step"**

This simple phrase has become iconic in prompting, and for good reason. From the attribution graph research, we now understand that this phrase:

-   **Activates planning features** early in the generation process
-   Triggers internal representations like:
    -   Break this into parts
    -   Delay final answer
    -   Search for intermediate facts

It primes the model to **route generation through its reasoning circuits** instead of directly recalling the answer.

## **Why CoT works: Activation of Reasoning Patterns**

Attribution graphs reveal that when CoT is used:

-   **Specialized features are activated** - like "X implies Y", "Choose the best option" or "Evaluation Step"
-   The model recruits **multi-hop logic circuits**, planning mechanisms, and even reasoning templates it learned during training.

Critically, these features are often **latent** - used unless prompted explicitly.

CoT prompts **surface these internal tools**.

Hence, without CoT:

-   The model may jump to an answer (pattern match)
-   Internal reasoning features **stay inactive**

With CoT:

-   The model internally sequences intermediate steps
-   Even before the first output token, it **forms a plan**

Let's check Phi4 what it thinks about "A bag contains 3 apples, 5 oranges, and 2 bananas. If you pick one fruit at random, what's the probability it's not an orange?" in one step and multi-step.

## **Summarizing CoT**

**Goal**: Improve reasoning by having the model **explain its steps** before answering.

**Core Idea:** Instead of jumping to an answer, the model first generated intermediate reasoning steps, like:

> *To solve this, I need to multiply the number of hours by the rate per hour..."*

**Used for**:

-   Math word problems
-   Logical reasoning
-   Any task where **step-by-step deduction** helps

**Example Prompt:**

> **Q. If there are 5 oranges and you eat 2, how many are left?** *A: First, you start with 5 oranges. If you eat 2, you subtract 2 from 5. That gives you 3.* **Answer: 3 oranges.**

**Updates on CoT**: Though not strictly *obsolete*, CoT is not used any more with SOTA models. Its still super important for SLMs and MLMs. In later sessions we'll see how we update our promots to be careful about this.

## **ReACT (Reasoning + Acting)**

**Goal:** Combine reasoning with **external actions** like tool use or environment interaction.

**Core Idea:** the model reasons **interleaved** with actions - e.g., calling a calculator, querying a database, or asking follow-up questions - then continues reasoning.

**Used for:**

-   **Agentic tasks** (e.g., tool use, web search, RAG)
-   Interactive environments
-   Multi-step planning with feedback

**Structure Example:**

```
Thought: I need to look up the capital of France.
Action: Search["capital of France"]
Observation: The capital of France is Paris.
Thought: Now that I know the capital is Paris, I can answer.
Answer: Paris
```

We see this a lot when we work with Claude or Gemini.

## **Key Differences**

Feature

CoT

ReACT

Focus

Pure Reasoning

Reasoning + tool use (acting)

Output format

Linear step-by-step reasoning

Interleaved steps: Thought, Action, Obs

Use Case

Internal logic problems

Interactive or tool-based tasks

Tool use

No

Yes

Popular Paper

[Chain of Thought Prompting](https://arxiv.org/abs/2201.11903) (Google 2022)

"[ReAct](https://openreview.net/pdf?id=WE_vluYUL-X): Synergizing Reasoning and Acting..." (Yao et al., 2022)

## **Structured Prompting for Step-by-Step Problem-Solving**

This is the part where prompting goes from art to engineering.

We have already seen how **Chain-of-thought prompting** activates internal reasoning circuits in LLMs. But when you're solving more structured problems - especially ones that have multiple steps, intermediate decisions, or format-specific outputs - you need to go beyond just "Let's think step by step".

You need **structured prompting.**

Let's break it down:

## **Different Structured Prompting Formats**

Structured prompts aren't about being verbose. They're about giving the model a **consistent, predictable shape** to follow.

1\. **Input-Output Format Templates**

These are prompts that show the model exactly what to expect:

```
Q: What is 27 + 46?
A: 27 + 46 = 73

Q: What is 15 × 3?
A: 15 × 3 = 45
```

LLMs love this format because it lets them pattern-match efficiently. Once the model sees two or three examples, it tends to follow the same logic, which leads to **few-shot learning** in a structured format.

2\. **Step-Labeled Reasoning (SLR)**

This is just CoT - but clean:

```
Q: What is the capital of the state that contains the city of
Austin?

Step 1: Identify the state Austin is in.
→ Austin is in Texas.

Step 2: Find the capital of Texas.
→ The capital of Texas is Austin.

Answer: Austin.
```

Notice how the reasoning steps have **explicit structure** - this allows us to:

-   Audit the model's steps
-   Add validation between steps
-   Catch hallucination early

3\. **Function-like Prompts**

Structured prompting isn't just for QnA - it works beautifully for **instruction-following** and **utility tasks** too:

```
Task: Summarize the text.
Input: "LLMs use attention to weigh the relevance of
tokens..."
Output: "LLMs prioritize important words using attention."
```

This format is easy to scale and useful when wrapping LLMs in tools, agents, or APIs.

## **Task Decomposition Strategies**

Now let's talk about how you actually break down **tasks** for structured reasoning.

LLMs don't need everything to be linear - but they do need **decision checkpoints**.

1\. **Ask the Right First Question**

Don't dive into the final output. Decompose the task into:

-   **What do I need to know first?**
-   **What transformation is needed?**
-   **What format should the result follow?**

```
Task: Convert the sentence to passive voice.
Step 1: Identify subject, verb, and object.
Step 2: Rearrange: object + passive verb + by subject.
```

2\. **Use Checkpoints for Intermediate Validation**

Each step should optionally include a **validation cue** or sanity check.

```
Step 2: Is this a valid past participle? → Yes.
Step 3: Does this sound grammatically correct? → Mostly.
```

It doesn't have to be perfect - but even a weak validation step dramatically improves model self-correction.

## **Output parsing and validation**

The output of the LLM isn't always clean. Structured prompting helps - but for critical tasks, you still need **post-processing**.

1\. **Parse for Schema**

If your prompt says:

```
Return JSON:
{
  "topic": "...",
  "keywords": [...],
  "summary": "..."
}
```

The model will usually follow it. But not always.

You should validate that:

-   All fields exist
-   Field types match
-   Optional fields are handled gracefully

2\. **Add self-validation inside the Prompt**

This is a powerful trick. Ask the model to **evaluate its own answer**:

```
Answer: Paris

Self-check: Is Paris the capital of France? → Yes
```

This doesn't just validate - it also **improves confidence** in the final output.

## **Why does structured prompting matter?**

LLMs don't think like humans - they simulate thought. The more **structure** we give their "**thought environment,**" the more reliable their outputs become.

Think of it as designing a reasoning playground - the rails you build determine how far (and safely) the model can go.

## **Introduction to AI-based Planning Algorithms**

So far, we've explored how LLMs can reason, explain, and solve complex tasks using Chain-of-thought prompting and structured formats.

Now it's time to go one level higher:

> ***Not just "How do I solve this?"*** ***But "How should I plan the solution?"***

So what's **AI-based Planning?** - where we teach LLMs to not just to think, but to **plan**.

## **Tree search in Language Model**

In classical AI, **tree search** is about exploring different paths to reach a goal. You start at the root (initial state) and explore branches (actions/decisions) until you reach a solution (goal state).

But the problem is:

> ***LLMs don't search trees explicitly.*** ***They simulate tree-like thinking inside the prompt.***

We need to guide it somehow!

**How?: Simulate Tree Search**

Let's say you prompt:

```
What are three possible ways to summarize this document?
```

The LLM might respond with:

1.  Extractive summary (key sentences)
2.  Abstractive summary (reword)
3.  Bullet-points summary

Each of these is a *branch*. Now you can prompt:

```
Try Option 2. Give me an abstractive summary.
```

You have just done a *tree* expansion, LLM-style!

**How LLMs Explore Paths**

-   You can simulate **Breath-First Search** by asking for multiple options first.
-   You can simulate **Depth-First Search** by asking it to fully explore one idea before moving on.
-   In tool-using agents, this becomes literal: try tool A, then tool B, and compare results.

So tree search in LLMs = **search through thoughts, actions, or strategies**, simulated via prompts.

## **Goal Decomposition**

Planning starts with understanding the goal. If it's too complex in one go, break it down. This is **goal decomposition**.

**Prompt Patterns for Decomposition**

-   "What steps are needed to solve this?"
-   "Break this into subtasks."
-   "List the stages of the plan."

Example:

```
Goal: Build a website that shows live weather.
```

LLM output:

1.  Get the weather data from an API
2.  Create a web layout
3.  Display data on the web page

This is the LLM's internal planner kicking in.

Once you have the planner kicking in.

Once you have the plan, you can solve each subgoal individually.

**Planning is Hierarchical**

Big goals → Smaller Goals → Solvable tasks.

This is similar to Hierarchical Task Networks (HTNs) in classical planning, and LLMs can simulate this structure naturally with the right response.

## **Handling Dependencies Between Subgoals**

Not all subtasks are independent. Some steps depend on others being done first.

**Example: Booking a trip.**

```
1. Find flights to Tokyo
2. Choose travel dates
3. Book hotel
```

Here:

-   Step 3 **depends** on Step 2
-   Step 2 might depend on the availability of Step 1

The LLM needs to keep **state** and understand dependencies between steps. **This is going to become the single most difficult part for us to handle, and if you excel at solving this problem, you will be able to make the most complex agentic applications, in the easiest way possible!**

**Prompting for Dependency-Aware Planning**

Ask the model to:

-   Label dependencies:

```
Step 3: Book hotel (after Step 2)
```

-   Generate a dependency graph (optional)
-   Use output from one step as input to the next

This is where memory/state management comes into play (we have a session coming up for this).

## **Putting it all Together**

Let's say you prompt:

```
Goal: Write a blog post and generate a summary tweet.
Break this into steps and solve each one.
```

The LLM might say:

1.  Plan the blog structure
2.  Write the blog content
3.  Generate the tweet based on the blog content

Not you're guiding a **goal → subgoal → dependency-aware → execution** flow. This is full-blown planning!

## **Why This Matters?**

Up until now, we've taught LLMs to reason.

Now we're teaching them to **plan entire workflows.**

This is the foundation of:

-   Autonomous agents
-   Complex tool use
-   Long-form decision-making
-   Goal-conditioned reasoning

LLMs are not completing sentences. They're **construction execution plans**.

And this is how you'd add [consistency checks](https://axiom.theschoolofai.in/uploads/cfea9195-9b71-4583-923d-2c468b4b15d3.md).

## **Future (Now) Prompts**

Moving forward, you're always going to use these in your prompts:

-   **Use JSON for Function Calls**

```
FUNCTION_CALL: calculate|2 + 3

FUNCTION_CALL: {"name": "calculate", "args": {"expression": "2 + 3"}}
```

it is easier to parse, extend, and even validate output - especially when using LLM-as-agent territory.

-   **Add Internal Self-Check prompts**

```
Self-check: Is the result reasonable? → Yes
```

This encourages the model to validate its reasoning *before* calling *verify*.

-   **Call Out Reasoning Type**

```
Tag each step with the type of reasoning used: e.g.,
"Arithmetic", "Logical", "Entity Lookup".
```

This only helps us analyze what's going on, but also pushes the model to "meta-reason" - which can reduce errors and hallucinations.

-   **Fallbacks for Errors or Uncertainty** If the tool failed or verification doesn't match, consider injecting:

```
Assistant: FUNCTION_CALL: fallback_reasoning|[step description]
```

This shows how an LLM might "recover" from its own errors - a powerful learning moment.

-   **Explicit Reasoning Prompt** Our system\_prompt tells the model exactly what to do
    
    -   Reason step by step
    -   Use function calls to split reasoning, calculation, and verification
    -   Follow a predictable format (**FUNCTION\_CALL** or **FINAL\_ANSWER**)
-   **Separation of Tools** The agent accesses:
    
    -   show\_reasoning: for CoT
    -   calculate: for arithmetic (example)
    -   verify: for checking correctness
-   **Conversation Loop with Memory** Maintain a **conversation\_history** and incrementally update the prompt, keeping the context fresh. This reinforces the idea that reasoning unfolded over multiple rounds.
    
-   **Instructional Framing** Example
    

```
"Respond with EXACTLY ONE line in one of these formats..."
```

Models behave *so much better* when they have a rigid format to follow, especially in multi-step scenarios. It reduces drift and hallucinations and makes the output parable.

The easiest way to check whether your prompt follows these or not would be to use [this](https://axiom.theschoolofai.in/uploads/cfea9195-9b71-4583-923d-2c468b4b15d3.md) prompt and then mention your prompt to ChatGPT or Claude, etc.

A good [reference](https://datareporting.notion.site/Prompting-101-1c30e122af9180f690ebe50f93fb4d0f) to check out.

## **Assignment**

This time:

-   Use ChatGPT or Cursor/Claude or something that qualifies your prompt with the rules mentioned in [this](https://axiom.theschoolofai.in/uploads/cfea9195-9b71-4583-923d-2c468b4b15d3.md) prompt.
-   Make something such that:
    -   New final prompt qualified by ChatGPT or Cursor/Clause
    -   Based on this new prompt, make something new and share the README.md link for your code (where the prompt qualifies the test output is mentioned)
    -   Share the YouTube video showing your plugin's or tool's use
    -   **Your assignment cannot be:**
        -   any summarizer
        -   any stock, crypto analyzer, or (can be linking their price changes in the last 1 month based on news)
        -   any other simple tool
        -   it can be a mathematically based query, as in the last session, with no problem, but it must have multiple steps involved.

## **Video**

Studio ([Transcript](https://axiom.theschoolofai.in/uploads/1b90415b-0adf-4d16-84e6-8e662bc83b3a.docx))

GMeet