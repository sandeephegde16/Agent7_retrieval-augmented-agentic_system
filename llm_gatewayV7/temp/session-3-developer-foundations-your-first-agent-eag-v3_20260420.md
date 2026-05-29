---
title: "Session 3: Developer Foundations & Your First Agent: EAG V3"
url: "https://canvas.instructure.com/courses/14531601/pages/session-3-developer-foundations-and-your-first-agent?module_item_id=153039333"
brain: "AI"
source_type: "article"
captured_at: "2026-04-20T05:32:26.088Z"
tags: []
word_count: 530
images: 1
---
**The Protocol Stack Revolution**

The biggest structural change in the agentic AI world is the emergence of three standardized protocols. Think of them like the TCP/IP stack for AI:

**Layer**

**Protocol**

**What It Connects**

**Status in 2026**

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

-   [Blender MCP Links to an external site.](https://www.youtube.com/watch?v=oN1LoMz-6VM)[![](/images/play_overlay.png)](https://www.youtube.com/watch?v=oN1LoMz-6VM), An AI agent that can CREATE 3D models in Blender just by talking to it
-   [Cursor Talk to Figma MCP Links to an external site.](https://github.com/sonnylazuardi/cursor-talk-to-figma-mcp), Design in Figma by describing what you want
-   [List of MCP Servers Links to an external site.](https://github.com/modelcontextprotocol/servers), Official list maintained by Anthropic
-   [Awesome MCP Servers Links to an external site.](https://github.com/appcypher/awesome-mcp-servers), Community-curated list

The know-how on Agentic AI has moved from "knowing the framework" to "building protocol-based tools." MCP is still young and will see a lot of evolution, but the pattern is clear: **tools are becoming standardized, and agents that speak the protocol win.**

**The Autonomy Frontier**

The other big shift is how autonomous agents have become. Let me show you the spectrum:

**Level 1: Chat Assistants (2023)**

You type, it responds. ChatGPT, Claude chat. One turn at a time. No tools, no memory.

**Level 2: Tool-Using Agents (2024)**

The agent can call functions. Gemini can search the web. Claude can use tools. But still reactive, you ask, it acts.

**Level 3: Autonomous Agents (2025-2026)**

This is where it gets interesting:

-   **Claude Code / Cursor / Windsurf**, Coding agents that read your entire codebase, understand the architecture, write code, run tests, fix failures, and commit. They don't just answer questions about code, they WRITE code.

-   **Anthropic Computer Use / OpenAI Operator**, Agents that can see your screen, move the mouse, click buttons, fill forms. They operate your computer like a human would.

-   **Karpathy's autoresearch**, Perhaps the purest example of agent autonomy. Three files. The agent modifies code, trains for exactly 5 minutes, checks if the result improved, keeps or discards (via git commit/reset), and repeats. ~100 experiments overnight while the human sleeps. The key principle: **"Human programs the program, not the code."** You don't touch Python. You iterate on program.md, the markdown instructions that shape agent behavior.

-   **OpenClaw / Arcturus**, Full agentic platforms with channels (WhatsApp, Telegram, Slack, Discord), voice, browser automation, container isolation, DAG execution engines. These are the systems you'll learn to build in this course.

**Level 4: Multi-Agent Systems (2026)**

Multiple autonomous agents coordinating via A2A protocol. Your agent discovers other agents, delegates subtasks, synthesizes results. This is Session 13