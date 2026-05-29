---
title: "S6  Agentic Architecture tldr"
url: "https://www.youtube.com/watch?v=isGIPzFYVaQ&t=4s"
brain: "AI"
source_type: "article"
captured_at: "2026-05-17T14:16:17.561Z"
tags: []
word_count: 1892
---
IN

just breaks down. Think about whatyou're actually demanding

1:56 / 9:00

•Watch full video

All right, let's just dive right into this explainer, shall we? Today, we're talking about making the leap from basic AI prompts to truly complex autonomous

7 seconds

multi-agent systems. If you've been tinkering with large language models, you already know the deal. Getting them to do one specific thing, piece of cake.

15 seconds

But asking them to reliably pull off a whole sequence of interdependent tasks, yeah, that's usually where the wheels fall off. So, we're going to fix that

22 seconds

today by getting into the absolute core of agentic architecture. For the longest time, we've basically been stuck with this monolithic approach. You know, a

31 seconds

single AI agent sitting right in the middle trying to juggle literally everything. Perception, planning, tool execution, you name it. It's just you,

40 seconds

your single agent, and it is desperately trying to hold its memory together while using tools at the exact same time. It's essentially like watching a one-person

47 seconds

band trying to play an entire Beethoven symphony. It just gets messy. But take a look at the leap we're making today.

54 seconds

This is the good stuff. We are taking that giant overwhelming monolith and smashing it into specialized multi-agent architectures that actually, you know,

1 minute, 2 seconds

scale. Instead of one single stressed out agent, you get a primary agent that literally spawns sub agents. And each of those sub aents has its own dedicated

1 minute, 11 seconds

access to memory and its own highly specific tools. Fun fact, this is exactly how the absolute most advanced systems out there right now are being

1 minute, 20 seconds

built. To really master this material, we're going to structure this explainer around five essential questions. First, the monolithic agent problem. Then, the

1 minute, 29 seconds

four core cognitive roles. Third, the power of perception. Fourth, managing noise with artifacts. And finally, tying it all together with the agentic orchestration loop. Let's get into it.

1 minute, 40 seconds

Starting off with section one, the monolithic agent problem. So, why do monolithic AI agents fail in the first place? Well, imagine you ask a single

1 minute, 49 seconds

agent to do two things. Remind you of your buddy John's birthday next week and book a dinner table near his office at 7:00 p.m. Honestly, the system usually

1 minute, 58 seconds

just breaks down. Think about what you're actually demanding from that one prompt. It needs to figure out next week's date, look up John's office address, cross reference a calendar, and physically execute a restaurant booking.

2 minutes, 9 seconds

Asking one continuous LLM loop to track all those independent goals, it's just too much. Because of that overload, these single LLM systems suffer from

2 minutes, 17 seconds

massive context loss. And we usually see this play out in three distinct modes of failure. Number one, the agent might successfully book the table, but

2 minutes, 26 seconds

completely forget to actually set the reminder. Oops. Number two, it panics, fuses the goals together, and just drops a calendar invite labeled John's

2 minutes, 34 seconds

birthday dinner at 7 p.m. without ever booking the actual restaurant. or number three, it just endlessly pingpongs back and forth between booking mode and

2 minutes, 43 seconds

reminding mode and literally never finishes either one. It's a total nightmare. Moving right along to section two, the four core cognitive roles.

2 minutes, 52 seconds

Let's see how we specialize our AI to stop these failures. So, what exactly are these four cognitive roles? To fix

3 minutes

that monolithic meltdown we just talked about, we literally have to decompose the agent's brain. We break it down into highly specific specialized cognitive

3 minutes, 8 seconds

roles. Basically, we're taking that huge crushing burden off of a single LLM prompt and spreading it out logically.

3 minutes, 14 seconds

Here's the breakdown. Memory, perception, decision, and action. By dividing the work into these four buckets, every single LLM call becomes tightly focused and super effective.

3 minutes, 26 seconds

Memory is your persistent storage. It remembers the hard facts like where Jon actually works. Perception is the strategic mastermind analyzing the query

3 minutes, 34 seconds

and setting the goals. Decision takes those goals and runs the highly specific bounded logic to get it done. And action, that's the muscle. That's the

3 minutes, 43 seconds

external tool call like hitting an API or running a web scraper. Each piece does one thing and it does it perfectly.

3 minutes, 50 seconds

Now, I really want you to let this quote sink in for a second. The Python code is the agent, not just the LLM. We hear

3 minutes, 58 seconds

people talk all the time like chat GPT or Claude is the agent itself. But in a true multi- aent system, nah. The LLMs

4 minutes, 5 seconds

are just acting out the roles you give them. The real agent, the actual brains pulling the strings, moving the data, and enforcing the rules of the game, is

4 minutes, 13 seconds

the Python loop you write that links them all together. Game changer, right?

4 minutes, 17 seconds

Which brings us to section three, the power of perception. This brings up our third big question. Who actually manages

4 minutes, 25 seconds

the workflow? Because with all these specialized roles running around, somebody has to be the adult in the room breaking down the overall problem. You

4 minutes, 33 seconds

absolutely cannot just chuck a complex task into the void and cross your fingers that decision and action figure it out on their own. Think of it this

4 minutes, 41 seconds

way. Perception is the CEO. It looks at the massive big picture query, chops it up into crystal clear goals, and passes

4 minutes, 49 seconds

them down the chain. But crucially, perception doesn't do the actual grunt work. It delegates the decision role.

4 minutes, 55 seconds

That's your accountant. It receives a hypersp specific objective from the CEO, gets deep into the weeds, crunches the numbers, uses the tools, and hands the

5 minutes, 2 seconds

final result back up. Then the perception CEO checks the work to verify if the goal was actually met. It's a perfect corporate hierarchy, but for

5 minutes, 11 seconds

code. All right, section four, managing noise with artifacts. Let's tackle the context bloat problem. So, how on earth

5 minutes, 19 seconds

do these agents handle massive amounts of data without totally hallucinating? I mean, as your agents start browsing the web or reading massive files, the sheer

5 minutes, 27 seconds

volume of text can straight up shatter your system. Picture this. Your agent scrapes a Wikipedia page and gets hit with 250 kilobytes of raw text. If you

5 minutes, 36 seconds

shove that massive data dump directly into the main perception prompt, it's game over. The agent instantly forgets the original user query and starts

5 minutes, 43 seconds

hallucinating because its context window is just completely flooded with noise.

5 minutes, 48 seconds

The brilliant solution here is what we call an artifact. Basically, it's a temporary data dump. It holds all that

5 minutes, 55 seconds

noisy, massive, raw information completely outside the main conversational context. This way, the perception agent never actually has to

6 minutes, 3 seconds

read the giant wall of text. The Python orchestrator handles the raw bites behind the scenes, keeping the LLMs clean, sane, and completely focused on

6 minutes, 11 seconds

their actual jobs. And get this, the magic heristic here is surprisingly tiny, just 4 kilobytes. According to our

6 minutes, 18 seconds

sources, any piece of data larger than 4KB automatically becomes an artifact.

6 minutes, 23 seconds

No exceptions. So instead of dumping a novel into the prompt, perception just gets a simple little ID number like, "Hey, look at artifact ID 4." If

6 minutes, 31 seconds

perception actually needs details from it, it just tells the orchestrator to send the decision agent to go read artifact 4 and extract only what's

6 minutes, 38 seconds

absolutely necessary. It's so clean. But you have to keep these concepts strictly separated. Persistent memory is

6 minutes, 46 seconds

long-term. It remembers who you are, your preferences, your facts across multiple sessions. Temporary artifacts,

6 minutes, 53 seconds

on the other hand, are just massive single-use data dumps like a parsed PDF.

6 minutes, 58 seconds

They are tools for the immediate problem, and the moment the job is done, they get deleted. If you ever mix these two up, your memory file is going to turn into an absolute unusable mess.

7 minutes, 8 seconds

Finally, bringing it all home with section five, the aenic orchestration loop. Which leads to our final question.

7 minutes, 15 seconds

How does this orchestration loop actually flow in practice? We've established that the Python code is the real agent, and we've got our four distinct cognitive roles. But how

7 minutes, 24 seconds

exactly does this code cycle through memory, perception, decision, and action without dropping the ball? It turns out every single iteration follows a super

7 minutes, 33 seconds

strict rhythm. First, a user query comes in before jumping into action. The system checks memory. Does it already know the answer? Does the user have

7 minutes, 42 seconds

specific preferences? Second, perception steps in, observes that data, and sets very strict bounded goals. Third, the

7 minutes, 49 seconds

decision agent takes a goal, executes it, triggers any external actions, and maybe creates some artifacts along the way. Finally, the system verifies if the

7 minutes, 57 seconds

goal was actually met, updates the memory if it learns something new, and then the loop just repeats until the user's entire prompt is fully resolved.

8 minutes, 5 seconds

And here is the absolute crucial why behind all of this. LLMs are fundamentally 100% stateless. They

8 minutes, 13 seconds

literally do not remember what happened 1 second ago unless you explicitly remind them. So this orchestration loop, it is the essential glue. It

8 minutes, 20 seconds

meticulously rebuilds the context from scratch, refeeds the memory, and carefully passes the exact right artifact IDs back into the LM for every

8 minutes, 27 seconds

single tiny step of the journey. So there you have it. By abandoning those massive monolithic prompts, you instantly eliminate context bloat, and

8 minutes, 35 seconds

task fusion, you upgrade your system with a strategic CEO, a focused accountant, ironcloud memory, and a brilliant way to quarantine massive data

8 minutes, 42 seconds

using artifacts. Now that you've seen exactly how to break down these failures into specialized, tightly controlled cognitive loops, the only question I have for you is what incredible

8 minutes, 51 seconds

autonomous system are you going to build first? Thanks so much for hanging out with me for this explainer, and I will catch you in the next one.

S6 Agentic Architecture tldr

1Likes

28Views

8hAgo

Transcript

Follow along using the transcript.

[

### The Admin

978 subscribers



](https://www.youtube.com/@theschoolofx)