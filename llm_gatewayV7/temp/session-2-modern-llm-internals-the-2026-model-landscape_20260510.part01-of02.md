---
title: "Session 2 - Modern LLM Internals & The 2026 Model Landscape"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmox5zw5k000507pg50zk7p0e/lesson"
brain: "AI"
source_type: "article"
captured_at: "2026-05-10T12:44:19.331Z"
tags: []
word_count: 3296
---
## **Session 2 - Modern LLM Internals & The 2026 Model Landscape**

**Foundation Part - II**

Let's do a step-by-step **recap** of the last session.

We saw that solving such problems is easy for neural networks, and that they can solve any problem, as NNs are **Universal Approximators**.

We also discussed that we used **Back Propagation** to train NNs.

In BackPropagation we have this thing called "**learning rate**" that allows us to provide balanced feedback to weights to get "slightly" better next time.

By 2016 we were doing pretty **good** on **images**, but **lagging** a lot behind on **text**.

The problems we had on text were:

-   for **longer** sentences, **nothing worked**
-   for **each problem** (translation, summarization, spam detection, QnA, etc), we had **different models**
-   making **models larger** didn't make models necessarily better
-   we didn't have **large annotated datasets** for training LLMs

Before we proceed, let's look at what Convolutional Neural Networks were doing to make things better:

Above is the most important image for CNNs. As you can see, each of the next Yellow pixel is getting "**localized**" data from a fixed location. So throughout the network, weights "knew" the location of incoming data.

The input data had "channels" and it was processed in channels. Incoming images had 3 channels, but we would increase those to 2048 as well in large models.

But the biggest breakthrough in images we had was in 2015, when RESNET model was introduced.

In the architecture you can observe that we have these lines with arrows, called "skip connections". These skip connections can short circuit anything in between and let the backpropagation send feedback to any weight from the loss calculations! This allowed CNNs to go up to 1000 layers (we never had enough imaging data to go beyond and make models usable).

3 things that I want you to remember from above are:

1.  Location Knowledge made CNNs work
2.  Channels allowed to segregate concepts
3.  Skip connections allowed for deeper models.

The transformer model we saw last session — today **modern decoders** look like this:

(refer to the modern decoder-only architecture)

If you ever want to go deeper into the architecture and look at it, then there's no link better than [https://bbycroft.net/llm](https://bbycroft.net/llm).

Let's discuss each text item in this image, but can you see "location, channels and skip connections"?:

-   **Input:** a sequence of text, image patches, audio spectrograms, video frames, DNA, code — all the same input format
    
-   **Embeddings:** we allow the computer to determine what dimensions stand for. We only tell the model "total dimensions"
    
-   **Position Encoding:** we "tag" our sequence inputs with their positional values
    
-   **Attention:** the core algorithm — evolves word meanings based on context, finds what to focus on
    
-   **Multi-head:** dissect dimensions into pieces of 128 or 256 for parallel processing
    
-   **Add:** addition (1 + 4 = 5, see not everything is scary)
    
-   **Norm:** normalizes values back to reasonable ranges
    
-   **Feed Forward:** combines dissected context back together
    
-   **Nx:** Repeat N times
    
-   **Linear:** Final prediction layer
    
-   **Softmax:** Converts to probabilities that sum to 1
    
-   **Output Probabilities:** The predictions
    

Moving On...

## **Let's talk about Tokens first**

We need a way to feed our text to our LLMs. We have a few options:

characters,

words,

or tokens

"**Tokenization is an amazing piece of engineering!**"

This sentence has 48 characters, or

8 words or

9 tokens.

If we work with characters, we have only a few hundred inputs and a few hundred outputs. But our LLMs would need to run 47 times!

If we work with words, we have only 7 words, but then we need to predict 1 in the millions of words, but LLM would work 8 times.

But, if we work with tokens, then we need to predict 1 in 50k, or 100k, or 200k tokens, and LLM would work 9 times!

Tokenization is at the core of LLMs. Tokenization is the process of finding the most common repeating characters that come together, which can allow us to make "any" text that exists in "any" language!

The reason there is no first "Hindi" LLM is because all tokenizers start with using English words, and then focus on the **remainder** languages.

Let's play a little with tiktoken to see how it performs on this text:

Tokenization is at the heart of much weirdness of LLMs. Do not brush it off. Also, notice space is part of the token.

127 + 677 = 804 1275 + 6773 + 8041

Egg. I have an Egg. egg. EGG. Egg?

We can see here that the number of tokens for other languages is much higher.

If you're interested to learn more about tokenization, then go through this amazing video by Andrej Karpathy!

## **What are LLMs or GenAI models in general?**

All modern LLMs or GenAI models are basically doing this:

Predict the next token.

Again, important things here to remember are that for each of the next token prediction, "all of the previous tokens must be available". This will become crucial when we move to agentic AI concepts, discuss how we handle context lengths.

## **Millions of input tokens but only a few k-output tokens?**

The difference between input tokens (2M) and output tokens (16k-64k) in modern models comes down to these facts:

-   Processing vs Generation: A model can **read** and **process** a massive amount of tokens
-   Memory & Computation Limits: Reading tokens is "free" but generating each token requires sampling and ranking multiple possible next tokens

In short, models are designed to **read** huge amounts of data, but optimized to **generate** only as much as is typically useful. The computational cost of decoding scales differently than encoding.

## **But why do we call them LLMs?**

They have a **large** number of parameters running into billions (or trillions now)

They are designed to understand, generate and manipulate **language**

At their core, they are machine learning **models**.

## **Pretraining Objectives of LLMs**

## **Causal Language Modeling (CLM) - "Next Token Prediction"**

Given a sequence of tokens (words, subwords, or characters), the model learns to predict the next token at each position. (Question to you, during training we use "masking", do we use masking while inference? Also, do you know the difference between Masking and inferencing?)

Pretraining objective is simple, and we now have infinite data!

But there is something way more interesting that you may want to know about!

## **Scaling Laws**

Scaling laws are the reason why Microsoft gave billions to OpenAI, and everyone is spending so much.

The law says "if we train larger models over more data, we get better results".

But more than just text, there's an equation that we need to look at. But before you look at the equation look at this:

What you're seeing is that we can "predict the final loss" for fixed compute and model parameters. But not only that, if you can predict for a smaller model, then you can predict for a larger model with the same architecture as well! This is insane!

This means that you CAN train a small model at low cost, while performing all your experiments, and then proceed to train a larger model and get predictable performance!

## **Chinchilla Scaling Law:**

Human Language: Loss = 1.69 + 406.4/ModelSize + 410.7/Compute

PhD Language: L(N,D) = E + A/N^alpha + B/D^beta

Basically, we can calculate the optimal balance between model size and data:

-   Number of Training Tokens = 20 \* total\_parameter\_count
    -   400M Model -> 8B tokens
    -   1B Model -> 20B tokens
-   Relationship between parameters and compute:
    -   total\_flops = (6 \* total\_parameter\_count + 12 \* num\_hidden\_layers \* num\_attention\_heads \* head\_dim \* tokens\_per\_sample) \* tokens\_per\_sample

Unfortunately, the law also predicts how badly other models were trained. Many early models were undertrained relative to their size.

## **Why Fine Tuning?**

But what you get after CLM is something that predicts the next token. Not helpful at all.

**Sentence Completion -**

**Prompt**: The cat sat on the **PreTrained**: window, watching the birds outside as the sun began to set. **FineTuned**: mat, purring softly as the sun warmed its fur.

**Basic Math Question -**

**Prompt**: What is 2 + 2? **PreTrained**: a common arithmetic problem often taught to young students. **FineTuned**: 4.

**Factual Question -**

**Prompt**: Who is the president of the United States? **PreTrained**: one of the most powerful political figures in the world, elected every four years in the United States. **FineTuned**: As of 2026, the president of the United States is \[correct answer\].

**Instruction Following -**

**Prompt**: Write a professional email requesting a meeting. **PreTrained**: Then check with the recipient whether they have received the email or not. **FineTuned**: Dear \[Recipient\], I hope you're doing well. I'd like to schedule a meeting to discuss \[topic\]. Please let me know your availability. Best regards, \[Your Name\].

**Code Generation -**

**Prompt**: Write a Python function to add two numbers. **PreTrained**: Python is a widely used programming language known for its readability and simplicity **FineTuned**:

```
def add(a, b):
    return a + b
```

As you can see above, a PreTrained model is not necessarily very useful. It has no charm or fun, it's boring, it's competing with what you're about to say, it never understands a joke, nor does it understand the gravity of things.

## **Supervised Fine Tuning!**

## **What SFT Does?**

During SFT, the model is fine-tuned using a high-quality dataset made up of examples like:

Input Instruction

Ideal Response

"Summarize this article for a 5th grader"

Clear, age-appropriate summary

"Write Python code to sort a list"

Correct, efficient code with explanations

"Explain photosynthesis to a beginner"

Concise, scientifically accurate explanation

## **How do we do SFT?**

Well, now we change the dataset from random internet articles to "instruction following examples".

## **Notable Real Datasets Used in SFT**

Dataset

Description

Contribution

OpenAssistant Conversations (2023)

161k crowd-sourced dialogues

Real-world, diverse human queries

Dolly 2.0 (Databricks, 2023)

15k human-created instruction-response pairs

Business, coding, reasoning tasks

Anthropic's HH-RLHF Data (2023)

~100k dialogue examples

Helpfulness, honesty, harmlessness

FLAN Collection (Google, 2022-23)

Hundreds of task types

Breadth across formats

InstructGPT Dataset (OpenAI, 2022)

Proprietary GPT-3 fine-tuning data

Direct instruction-following

None of the instruction following datasets are made in India. Following instructions is not something we like to do. So no, sorry, won't make one. Never!

## **How Much Compute Does Post-Training Need?**

-   Pre-training: 98% of total compute (hundreds of GPU years for frontier models)
-   Post-training (SFT + RLHF): ~2% of total compute This makes SFT an incredibly **efficient way to unlock the capabilities that are already hidden inside the pre-trained model**.

## **RLHF and DPO — Making Models Actually Good**

SFT gets us pretty far. But it's not enough. The model can follow instructions, but it doesn't know which response a human would **prefer**.

## **RLHF (Reinforcement Learning from Human Feedback):**

1.  Collect pairs of responses to the same prompt
2.  Have humans rank which response is better
3.  Train a "reward model" that learns human preferences
4.  Use RL (PPO) to fine-tune the LLM to maximize the reward model's score

This is how ChatGPT became ChatGPT. Without RLHF, it would just be a slightly better autocomplete.

## **DPO (Direct Preference Optimization):**

DPO is the newer, simpler approach. Instead of training a separate reward model and then doing RL (which is unstable and expensive), DPO directly optimizes the model using preference pairs. Same result, way less compute, way less headache.

In 2026, most open-source models use DPO. The frontier labs still use some form of RLHF or their own variants.

The key insight here: **alignment is not optional**. An unaligned model is useless for agents. Your agent needs a model that follows instructions reliably, doesn't go off-track, and knows when to say "I don't know." All of that comes from post-training.

## **The 2026 Model Landscape**

This is the NEW section. In V2 we didn't cover this because the landscape was simpler. Now it's not.

**Three categories of models you need to know:**

## **1\. Frontier Models (the big guns)**

-   Claude Opus, Claude Sonnet — Anthropic
-   GPT-4o, GPT-5 — OpenAI
-   Gemini 2.5 Pro — Google
-   These cost real money per call. Use them when you need the best reasoning, complex planning, or high-stakes decisions.
-   Context windows: 200K - 2M tokens
-   Your agent's PlannerAgent should probably use these.

## **2\. Mid-Tier Models (the workhorses)**

-   Claude Haiku — Anthropic
-   Gemini 2.5 Flash — Google
-   GPT-4o-mini — OpenAI
-   Fast, cheap, good enough for 80% of agent tasks.
-   Your agent's SummarizerAgent, FormatterAgent, ClassifierAgent should use these.

## **3\. Local Models (free, private, fast)**

-   Llama (Meta) — 8B, 70B, 405B parameter versions
-   Phi (Microsoft) — small but surprisingly capable
-   Qwen (Alibaba) — strong multilingual support
-   Gemma (Google) — efficient local models
-   Run on your own hardware. No API costs. No data leaving your machine.
-   Your agent's VerifierAgent, simple classification tasks should use these.

**Why does this matter for agents?** Because an intelligent agent doesn't use the same model for everything. That would be like using a sledgehammer to hang a picture frame. In Session 15, we'll build an intelligent model router that picks the right model for each task. But you need to understand the landscape first.

## **Reasoning Models — The Biggest Shift Since Transformers**

This is the thing that changed between V2 and V3.

In V2, all models just predicted the next token really fast. In 2024-2025, something new happened:

-   **OpenAI's o1/o3** — models that "think" before answering. They use extra compute at inference time to reason through problems.
-   **Claude's extended thinking** — Anthropic's approach. Claude literally shows you its thinking process.
-   **Gemini's thinking mode** — Google's version of the same idea.

## **What's actually happening technically?**

These models are NOT just predicting the next token. They generate a "chain of reasoning" internally (or visibly) before giving you the final answer. They use more compute per response, but the quality of reasoning is dramatically better.

Think of it like this:

**Regular model:** You ask a question -> model immediately starts generating an answer token by token.

**Reasoning model:** You ask a question -> model generates a long internal reasoning trace (sometimes hundreds of tokens) -> THEN generates the final answer.

The reasoning trace looks like:

```
Let me think about this step by step...
First, I need to understand what's being asked...
The key constraint here is...
One approach would be... but that fails because...
A better approach is... because...
Let me verify: does this satisfy all constraints? Yes.
Final answer: ...
```

**Why does this matter for agents?**

When we get to Session 17 (Agentic Coding & System 2 Reasoning), we'll build exactly this pattern ourselves. Our PlannerAgent will use a Draft-Verify-Refine loop that mirrors what reasoning models do. The idea is:

1.  **Draft** a plan
2.  **Verify** it (score 0-100, with critique)
3.  **Refine** based on the critique
4.  Repeat until quality threshold is met

This is called **System 2 reasoning** — slow, deliberate thinking vs. the fast, instinctive System 1 that regular models do. By the time we get there, you'll understand exactly why it works.

## **Multi-Modal Models — Not Just Text Anymore**

In 2026, frontier models can process:

-   **Text** — obviously
-   **Images** — send a screenshot, get analysis
-   **Audio** — send a voice clip, get transcription + understanding
-   **Video** — send a video clip, get scene understanding
-   **Code** — understand and generate across dozens of languages
-   **Files** — PDFs, spreadsheets, documents

This is critical for agents because:

-   **BrowserAgent** needs to understand screenshots of web pages (Session 9)
-   **ComputerUseAgent** needs to see and understand the screen (Session 10)
-   **Voice channels** need to process audio (Session 11)
-   **RAG** needs to process PDFs, images in documents (Session 7)

Don't think of "text model" anymore. Think of "multi-modal model that happens to be really good at text."

## **What Models CAN and CANNOT Do**

This is something most courses don't teach, and most students learn the hard way. Let me save you the pain.

## **Models CAN:**

-   Follow instructions (when properly prompted)
-   Reason through multi-step problems (especially reasoning models)
-   Generate code, text, structured data
-   Understand images, audio, video
-   Summarize, translate, classify, extract
-   Use tools when given proper function schemas
-   Maintain coherence over long contexts (up to 2M tokens)

## **Models CANNOT:**

-   Remember anything between conversations (no persistent memory — that's YOUR job as an agent builder)
-   Access the internet or external systems (that's what MCP tools are for)
-   Execute code (that's what your sandbox is for)
-   Guarantee factual accuracy (they hallucinate — that's why you need verification)
-   Truly understand what they're saying (they're very sophisticated pattern matchers — UAT proved they can approximate any function, but approximation is not understanding)
-   Be deterministic (same input can give different outputs — you need to design for this)

## **Why am I telling you this now?**

Because in 2 sessions, we'll start building agents. And the number one mistake people make when building agents is **assuming the model can do things it can't**. Every capability gap in the list above is something YOUR agent code needs to handle:

-   No memory? Build a memory system (Session 7)
-   Can't access the internet? Build MCP tools (Session 4)
-   Can't execute code? Build a sandbox (Session 12)
-   Hallucinations? Build verification loops (Session 17)
-   Non-deterministic? Build retry and fallback strategies (Session 6)

This is what separates a toy demo from a production system. And this is what you're going to build.

## **The speed of change**

One last thing before the assignment. I need to be honest with you.

By the time this course ends in October 2026, some of what I'm teaching today will be outdated. Model capabilities will jump. New protocols might emerge. Some tools will die, others will be born.

But here's what WON'T change:

-   Transformers and attention (the physics)
-   The need for agents to plan, reason, and act
-   The need for tools, memory, and evaluation
-   The need for safety and sandboxing
-   The need for human-readable, debuggable systems

That's why we teach the physics first, and the specific tools second. The physics stays. The tools change. If you understand the physics, you can adopt any new tool in a weekend. If you only know the tools, you're stuck when they become obsolete.

This is what "best in the world" means. Not knowing today's tools. Understanding the principles well enough to master tomorrow's.

## **Assignment**

1.  You're making one more Chrome Plugin, but this time, with an 