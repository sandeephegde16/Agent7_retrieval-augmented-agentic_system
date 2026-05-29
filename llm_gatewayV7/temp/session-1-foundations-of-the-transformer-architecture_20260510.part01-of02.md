---
title: "Session 1 - Foundations of the Transformer Architecture"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmox5z5r6000207pgps2679dh/lesson"
brain: "AI"
source_type: "article"
captured_at: "2026-05-10T12:42:03.144Z"
tags: []
word_count: 3263
---
## **Session 1 - Foundations of the Transformer Architecture**

Welcome to the EAG V3 Course!

Let's head over to the Syllabus first to see what we've got!

Before we start, a very quick note. EAG V2 happened in 2025, and the world has changed a LOT since then. The core fundamentals haven't changed though. Transformers are still transformers. Attention is still attention. Backpropagation is still backpropagation. What HAS changed is everything on top of it. So we are going to build on the same strong foundation but go much further this time.

In V2, we built Arcturus 1.0. In V3, we are building Arcturus 2.0 — a fully autonomous, interoperable, production-ready agentic AI platform. More on that later. First, the physics.

## **But, before we start!**

This is Simon Sinek's Golden Circle. Though I agree with him, we'll follow the reverse of what he says.

And the reason is:

My task in this course is to identify "what's", "how's" and "why's" for you. The speed at which things are growing, identifying this is extremely important.

You're going to spend a LOT of time in understanding the why's so it's only going to be for super special things.

Also, my job here is to simplify things for you and to make you believe that these things aren't difficult. Once you remove the GRE, or Consulting Company Driven or Research/Academia driven english out, things are super obvious, just by their names.

## **Let me scare you a little**

-   The programming languages, Data Formats, etc. you're supposed to know:
    -   Python (primary — this is your bread and butter)
    -   JavaScript/TypeScript (for UIs and frontends — yes, you WILL build UIs)
    -   Node.js/NPM (you'll thank me later)
    -   SQL
    -   Bash
    -   JSON / YAML / CSV / Markdown
    -   Protocol Buffers (A2A uses JSON-RPC, but you should know this exists)
-   Core Concepts that are extremely important to master:
    -   LLMs & Transformers (architecture, training, alignment)
    -   MCP (Model Context Protocol — the tool layer)
    -   A2A (Agent-to-Agent Protocol — the agent coordination layer)
    -   A2UI / AG-UI (Agent-to-User Interface — the UI layer)
    -   Prompt Engineering & Structured Reasoning
    -   Memory Systems (FAISS, vector stores, episodic memory)
    -   Planning Systems (DAGs, ReACT, adaptive planning)
    -   Tool Use & Function Calling
    -   Web APIs (REST, WebSockets, SSE)
    -   Browser Automation (Playwright, CDP)
    -   Computer Use (Anthropic Computer Use, screen automation)
    -   Docker & Container Isolation
    -   Channel Adapters (WhatsApp, Telegram, Slack, Discord, and many more)
    -   Voice Integration (STT, TTS, real-time voice)
    -   FastAPI, React, Electron
    -   OpenTelemetry (observability)
    -   Git (seriously, git)

Good news!

-   These things are designed by humans, and can be understood by humans easily
-   Things like Claude Code and Cursor would make our lives easier (but you MUST know how to code without them — more on this in Session 3)
-   We'll learn them as they are required, and most importantly
-   You do not need to master ALL of them. Nobody can!

## **Consumers vs Producers**

Before we start I want to share something that is at the core of TSAI courses.

There are a lot of courses and tutorials that could teach us how to become a consumer of LLMs, models, agents, apps, libraries, tools and a lot many more things. But TSAI's courses are designed to make you **producers**; producers of exactly the things like above.

In our context, if you want to know "how to make agents" or "agentic frameworks" or "GenAI tools", then this course is for you. And while making these you'll also become great at using them as well.

In V2, our students built capstone projects that genuinely impressed me. In V3, the bar is higher. By the end, you should be able to build something that competes with products like OpenClaw or NanoClaw. Not use them. BUILD something like them. From scratch. Without LangChain, without CrewAI, without any framework. Your own code. Your own architecture.

## **The 2026 Reality**

Let me be real about what's happened since V2. The agentic AI world has exploded:

-   **Three protocol layers** have emerged:
    
    -   **MCP** (Model Context Protocol) — how agents talk to tools. We taught this in V2 Session 4. It's now mature and widely adopted.
    -   **A2A** (Agent-to-Agent) — how agents talk to each other across vendors. Google led this, 50+ partners, Linux Foundation governance. This is NEW.
    -   **A2UI / AG-UI** (Agent-to-User Interface) — how agents generate dynamic UIs for users. Not just chat bubbles. Real interfaces. This is NEW.
-   **Autonomous agents** are real. Karpathy's autoresearch has agents running 100 experiments overnight while you sleep. No permission asking, no hand-holding. Agents that hypothesize, experiment, evaluate, and iterate.
    
-   **Computer Use** — Anthropic and others now let agents see your screen and operate applications. Not "click here" scripting. Actual visual understanding.
    
-   **Voice is everywhere** — ElevenLabs, OpenAI Realtime API, Gemini Live. Voice isn't a feature anymore, it's a primary interface.
    
-   **OpenClaw** — a full agent platform with 20+ channel integrations, voice, Canvas/A2UI, device nodes, browser control. This is what a production agent system looks like.
    
-   **Coding agents** — Claude Code, Cursor, Windsurf. These are agents that read codebases, write code, run tests, and iterate. The most practically useful agents that exist today.
    

We are going to learn ALL of this. But first, the physics.

## What are AI Models?

AI models are sets of numbers that help turn an input into an output. During training, the model learns how to give the right kind of output for each specific input.

* * *

## Problem Setup

### Equation

y\=mx+4y = mx + 4y\=mx+4

or

y\=Wx+4y = Wx + 4y\=Wx+4

* * *

### Model's Goal

Find mmm that fits the following points:

(x,y):(1,6),(2,8)(x, y) : (1, 6), (2, 8)(x,y):(1,6),(2,8)

* * *

### Loss Function

We will use **Absolute Loss**:

Loss\=∣y−ypred∣Loss = |y - y\_{pred}|Loss\=∣y−ypred​∣

* * *

### Learning Rate

lr\=0.5lr = 0.5lr\=0.5

* * *

## 1\. Initialize mmm (Step 0)

For:

x\=1,y\=6x = 1,\\quad y = 6x\=1,y\=6

Initialize:

m\=0m = 0m\=0

Prediction:

ypred\=mx+4y\_{pred} = mx + 4ypred​\=mx+4 ypred\=0×1+4\=4y\_{pred} = 0 \\times 1 + 4 = 4ypred​\=0×1+4\=4

Loss:

Loss\=∣6−4∣\=2Loss = |6 - 4| = 2Loss\=∣6−4∣\=2

Gradient:

dLossdm\=−x⋅sign(y−ypred)\\frac{dLoss}{dm} = -x \\cdot sign(y - y\_{pred})dmdLoss​\=−x⋅sign(y−ypred​) \=−1⋅sign(6−4)\= -1 \\cdot sign(6 - 4)\=−1⋅sign(6−4) \=−1\= -1\=−1

Update:

m′\=m−lr⋅dLossdmm' = m - lr \\cdot \\frac{dLoss}{dm}m′\=m−lr⋅dmdLoss​ m′\=0−0.5×(−1)m' = 0 - 0.5 \\times (-1)m′\=0−0.5×(−1) m′\=0.5m' = 0.5m′\=0.5

* * *

## 2\. Check with Updated m\=0.5m = 0.5m\=0.5

m\=0.5m = 0.5m\=0.5

Prediction:

ypred\=0.5×1+4\=4.5y\_{pred} = 0.5 \\times 1 + 4 = 4.5ypred​\=0.5×1+4\=4.5

Loss:

Loss\=∣6−4.5∣\=1.5Loss = |6 - 4.5| = 1.5Loss\=∣6−4.5∣\=1.5

Gradient:

dLossdm\=−1⋅sign(6−4.5)\\frac{dLoss}{dm} = -1 \\cdot sign(6 - 4.5)dmdLoss​\=−1⋅sign(6−4.5) \=−1\= -1\=−1

Update:

m′\=0.5−0.5×(−1)m' = 0.5 - 0.5 \\times (-1)m′\=0.5−0.5×(−1) m′\=1.0m' = 1.0m′\=1.0

* * *

## 3\. Check with Updated m\=1.0m = 1.0m\=1.0

m\=1m = 1m\=1

Prediction:

ypred\=1×1+4\=5y\_{pred} = 1 \\times 1 + 4 = 5ypred​\=1×1+4\=5

Loss:

Loss\=∣6−5∣\=1Loss = |6 - 5| = 1Loss\=∣6−5∣\=1

Gradient:

dLossdm\=−1⋅sign(6−5)\\frac{dLoss}{dm} = -1 \\cdot sign(6 - 5)dmdLoss​\=−1⋅sign(6−5) \=−1\= -1\=−1

Update:

m′\=1−0.5×(−1)m' = 1 - 0.5 \\times (-1)m′\=1−0.5×(−1) m′\=1.5m' = 1.5m′\=1.5

* * *

## 4\. Check with Updated m\=1.5m = 1.5m\=1.5

m\=1.5m = 1.5m\=1.5

Prediction:

ypred\=1.5×1+4\=5.5y\_{pred} = 1.5 \\times 1 + 4 = 5.5ypred​\=1.5×1+4\=5.5

Loss:

Loss\=∣6−5.5∣\=0.5Loss = |6 - 5.5| = 0.5Loss\=∣6−5.5∣\=0.5

Update:

m′\=1.5−0.5×(−1)m' = 1.5 - 0.5 \\times (-1)m′\=1.5−0.5×(−1) m′\=2.0m' = 2.0m′\=2.0

* * *

## 5\. Check with Updated m\=2.0m = 2.0m\=2.0

m\=2m = 2m\=2

Prediction:

ypred\=2×1+4\=6y\_{pred} = 2 \\times 1 + 4 = 6ypred​\=2×1+4\=6

Loss:

Loss\=∣6−6∣\=0Loss = |6 - 6| = 0Loss\=∣6−6∣\=0

Gradient:

dLossdm\=−1⋅sign(6−6)\\frac{dLoss}{dm} = -1 \\cdot sign(6 - 6)dmdLoss​\=−1⋅sign(6−6) \=−1×0\= -1 \\times 0\=−1×0 \=0\= 0\=0

Update:

m′\=2−0.5×0m' = 2 - 0.5 \\times 0m′\=2−0.5×0 m′\=2m' = 2m′\=2

* * *

## 6\. Publish Your Paper!

This really is what all is there to a neural network.

Here we solved a very simple problem, but you now have the basic understanding of how neural networks learn.

* * *

## But...

Real-world problems are usually **non-linear**.

Our equation:

y\=mx+4y = mx + 4y\=mx+4

was linear.

But even a simple circle equation is non-linear:

x2+y2\=4x^2 + y^2 = 4x2+y2\=4

Non-linearity is introduced using **activation functions**.

Examples:

### Square Function

f(x)\=x2f(x) = x^2f(x)\=x2

### Sigmoid

f(x)\=σ(x)f(x) = \\sigma(x)f(x)\=σ(x)

or

f(x)\=11+e−xf(x) = \\frac{1}{1 + e^{-x}}f(x)\=1+e−x1​

### ReLU

f(x)\=max(0,x)f(x) = max(0, x)f(x)\=max(0,x)

These activation functions allow neural networks to learn complex real-world patterns.

And we can't keep coming up with equations for each problem that we can identify. Then in 1989 we had a breakthrough!!

## **Universal Approximation Theorem**

I am going to change a few words so it's relevant to us. It was proven in 1989 that matrices with a **particular set of (activated) values** and matrix multiplications can represent **any** function!

They just couldn't figure out how to find these "**particular set of values**".

Then came Mr. Geoffrey Hinton. But a bit of history:

Neural Networks were invented in 1943, but till 1989, people never believed that they could solve "all" problems and are not pattern matchers or statistical classifiers. UAT's contribution was to break this notion.

Backprop was already invented by the 1960s, and in heavy use by 1974, but only Geoffrey Hinton's application to DNNs in 1986 made backpropagation popular. Yann LeCun applied it to Convolutions in the late 1980s.

So we had parallel fields finally colliding. UAT proved NNs can solve anything, these people knew how to find "those particular values" and the field exploded.... at snail's pace.

## **Problems**

Neural networks are values in matrices in the end, and we need to multiply them, a lot of them. GPUs were focused on Graphics, games, not solving these problems specifically. They could, but nobody had solved it the way Alex did!

He used NVIDIA GTX 580 GPU, which was extremely unconventional in 2012. He literally made NVIDIA this multi-trillion USD company today, and in return he received nothing.

He not only used the GPU, he used 2 of them! This was a big deal, and the start of GPU parallelization.

After the AI Winter (from 1990s to 2010s), many researchers had given up on deep networks. Alex's huge win at the 2012 ImageNet competition (15% error drop!) forced the AI community to take deep learning seriously again!

He also worked on careful model optimization, weight initialization, dropout, and most importantly, released the code publicly.

After his PhD, he joined a startup funded by Hinton (Google Brain), Krizhevsky (Google Brain) and Sutskever (OpenAI). This startup was acquired by Google in 2013. He worked at Google for a bit, but left the AI research world around 2017, citing burnout and dissatisfaction with the field.

I am telling you this story because if you think life is hard, then Alex has lived it already.

I am also telling you this because all the above work happened in Canada, then the US, and Hinton was British, Alex was Ukrainian, Sutskever was Israeli, and LeCun was French.

The field progressed smoothly, but by 2016 there were signs of stagnation.

This is how the world looked by 2016:

1.  Text, image, audio, all had different neural networks to solve related problems
2.  Every AI model needed data to be labeled and annotated
3.  We couldn't make models bigger for images and audio
4.  We couldn't make models work on longer texts

## **Problems that "Attention is all you need" solved**

Of course we are going to talk about Transformer ultimately, but we need to understand what this paper solved along with introducing Transformers:

1.  Labelled dataset is NOT required!!!!!!!
2.  Same architecture for "any" problem! Finally, the generalized UAT
3.  Model can be scaled AS MUCH money as one can raise
4.  Simplest possible architecture and training strategy!
5.  Models are interpretable!! One can "see" why the model did what it did!

An intuition I would like to pass on to you, somehow

If it is possible to make the model "decide" then let the model decide and don't act like you're god.

And literally, whenever researchers hand over control to the model itself (rather than hand-coding human intuition), it almost always leads to breakthroughs!!!

Here are a few examples:

-   Word Embeddings (2003)
-   Neural Architecture Search (2014)
-   Adam Optimizer (2014)
-   Batch Normalization (2015)
-   Attention (2015)
-   Transformers (2017)
-   VQ-VAE (2017)
-   RLHF (2018-2020)
-   Diffusion Models (2020)
-   CLIP (2021)
-   LoRA (2021)
-   Chain-of-Thought (2022) — just asking the model to "think step by step" unlocked reasoning
-   Reasoning Models (2024-2025) — o1, Claude thinking, Gemini thinking. The model decides HOW to think.
-   Tool Use via MCP (2024-2025) — the model decides WHICH tools to call and in what order

Notice the pattern? Every time we let the model decide more, things got better. This is going to be a running theme throughout this course. When we get to agents, the question is always: "Can we let the model decide this?" If yes, then let it.

Going back to transformers, think about what we were trying to do "inside" the neural networks. When looking at an image, we wanted the model to focus on the dog, and say its a dog. We wanted the model to "attend" to something, and from 2012-2017 we tried to solve this problem. In the AIAYN paper, Vaswani Ji allowed the model to figure this out!

Now this is how the whole Transformer Model (with Encoder on the left and Decoder on the right) looks like:

(refer to the original Transformer architecture diagram)

but today we use way simpler models — just the decoder block:

(refer to the modern decoder-only architecture)

It looks like the block on the left above (called Encoder there), but we will call it Decoder (to confuse you).

There's a lot going on in this architecture but first we need to clear the GRE hurdle:

-   **Input:** a sequence of:
    
    -   text, represented via words (we'll talk about tokens in Session 2)
    -   image, represented via patches of images
    -   audio, represented via patches of audio converted into mel-spectrograms
    -   video, sequence of patches of video frames
    -   time-series data, a sequence of time-stamped numerical values
    -   DNA, sequence of base pairs (GCTA)
    -   code, sequence of words, and special symbols
-   **Embeddings:** each of "one" item above needs to be represented into something that a model can understand:
    
    -   it cannot be just a number as that doesn't have a lot of information
    -   We solved it in 2003. We allow the computer to determine what these dimensions stand for. And unlike us (who think in discrete values, like 1, 2, 3, love, hate), AI models can have extremely complex and compact representations (for example, think of 15 vs 1111, and embeddings can be 0.1, -0.56, 0.00012, -0.5423)
    -   We nowadays only tell our model "total dimensions", larger the better
-   **Position Encoding:** we "tag" our sequence inputs with their positional values:
    
    -   this is required as when we send a lot of data, the model needs some way to identify what came before or later.
-   **Attention:** the core algorithm that has made all of this development possible. This algorithm:
    
    -   evolves the meaning of a word based on its surrounding words
        -   *Dhoni is nothing less than a tiger. And this tiger won India a world cup!* The meaning of the word **tiger** is different in both the sentences.
            
            Also analyse this:
            
            *I went to the bank, which was next to the bank of Ganges, and on the left was a banking road.*
            
            Attention mechanism identifies the correct meaning of the word based on the text around it
            
    -   finds which part of the sequence is important, and what it should focus on. In the above sentence, if we ask "Who was the Tiger?", LLMs today can tell us, that we were referring to Dhoni.
    -   **has neural networks inside not shown**
-   **Multi-head:** we saw above that our "dimensions" can run into 10000s! We don't want to deal with all of them at the same time. So we dissect them, say into pieces of 128, or 256, and then process them. Helps in Parallel Processing and "contextuality".
    
-   **Add:** addition, like 1 + 4 = 5. See, not everything is new here.
    
-   **Norm:** normalizes things:
    
    -   We like everything to be between -1 and +1, and we are adding things.. so 0.9, -0.8, 0.4 and 0.5, -0.5, 0.8 can become 1.4, -1.3 and 1.2. We convert that to 1, -1 and 0.85.
-   **Feed Forward:** remember we "dissected" our embeddings? Here we combine them to mix "context" and build the whole thing (can't process contexts in isolation)
    
-   **Nx:** Repeat N times
    
-   **Linear:** Final Neural network Layer, that predicts
    
-   **Softmax:** Prediction can be like 5, 0.4, 1, 2.3, 4.5.. Softmax converts that into 0.58, 0.0059, 0.0108, 0.0395, 0.3563, which sums up to 1
    
-   **Output Probabilities:** Above numbers only.
    

## **Why this matters for agents**

Now you might be wondering — why are we learning all this if we're building agents?

Because agents USE these models. Every time your agent calls an LLM to plan, to reason, to decide which tool to use — this is what's happening underneath. When your agent's planning goes wrong, when it hallucinates, when it picks the wrong tool — understanding WHY it does that requires understanding what's happening inside.

You can't debug what you don't understand. You can't optimize what you can't see. And you can't build production systems on top of black boxes and sleep well at night.

In this course, we are going to build agents that:

-   Plan their own execution as DAGs (directed acyclic graphs)
-   Call tools through MCP
-   Talk to other agents through A2A
-   Generate dynamic UIs through A2UI
-   Browse the web autonomously
-   Control desktop applications
-   Listen and talk through voice
-   Connect to 20+ messaging channels
-   Run autonomously on event streams while you sleep
-   Evaluate and improve themselves

ALL of that runs on the transformer architecture you just learned about. Session 1 is not separate from the rest of the course. It IS the foundation of everything we build.

Today was a "foundation" session. And I am hoping you're getting a good feel about things. We need one more session to understand how modern LLMs actually work on top of this architecture, and then we jump into agents.

## **Assignment**

-   Let's make something. Now I am going to show you how to make a Chrome Plugin without knowing a lot of stuff. See and learn.
-   Your assignment is to make something unique and 