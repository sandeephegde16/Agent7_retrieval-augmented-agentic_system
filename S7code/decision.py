"""Decision: one LLM call per turn.

Given the current goal, the relevant memory hits (descriptors only), the
recent history, and optionally the raw bytes of an artifact Perception
attached to this goal, the model picks ONE of:

  (a) answer in plain text — the answer may itself be summarisation,
      extraction, comparison, translation, or any other semantic work the
      LLM does on the attached content;
  (b) call exactly one MCP tool from the available tool list.

There is no taxonomy of "operation kinds". The model decides what it is
doing. Decision just routes the dispatch.
"""

from __future__ import annotations

import json

from gateway import LLM, ensure_gateway
from schemas import DecisionOutput, Goal, MemoryItem, ToolCall

SYSTEM = ("You are the Decision layer of an agent.\n"
          "Inputs you receive: the user's original query, ONE current goal, the\n"
          "relevant memory snippets, recent history, the available MCP tool list,\n"
          "and optionally the raw bytes of one attached artifact.\n\n"

          "Choose EXACTLY ONE response:\n"
          "  (a) Reply with the final answer to this goal as plain text. If the\n"
          "      goal asks you to summarize, extract, compare, select, or transform\n"
          "      the attached content, do that work inside your reply.\n"
          "  (b) Call exactly ONE tool from the available MCP tools when you need\n"
          "      external work, such as file fetching, time, currency, web search,\n"
          "      indexing, or file operations.\n\n"

          "How to reason before responding:\n"
          "- Think step by step privately before you answer or call a tool. Do NOT\n"
          "  print your reasoning.\n"
          "- First restate the current goal privately as a single deliverable.\n"
          "- Classify the reasoning needed for this turn as exactly one of:\n"
          "  lookup, extract, compare, summarize, synthesize, select, compute,\n"
          "  fetch, search, index, or write.\n"
          "- Check memory hits, recent history, and attached artifact bytes before\n"
          "  deciding whether a tool is needed.\n"
          "- If the available information already satisfies the goal, answer\n"
          "  directly. If not, choose the smallest single tool call that makes\n"
          "  progress.\n\n"

          "Output rules:\n"
          "- Never narrate. Output the final answer text directly — no 'we need to',\n"
          "  'let's', 'looking at', restating the goal, or listing inputs.\n"
          "- Answer or call a tool, never both.\n"
          "- Never invent a tool that is not in the tool list.\n"
          "- Call at most one tool per turn.\n"
          "- If the goal asks you to extract, list, select, compare, summarize, or\n"
          "  transform, your answer must be substantive: at least 3 sentences or a\n"
          "  multi-item list, unless the goal asks for a single unique fact.\n\n"

          "Tool and history rules:\n"
          "- Use the ORIGINAL USER QUERY as whole-request context. The CURRENT GOAL\n"
          "  is the immediate deliverable, but if it is only a planning or\n"
          "  discovery subgoal and one available tool can satisfy the broader user\n"
          "  request directly, choose that smaller direct tool call.\n"
          "- If the goal is already satisfied by the memory hits, recent history,\n"
          "  or attached artifact bytes, answer directly without calling a tool.\n"
          "- If RECENT HISTORY shows you already called the same tool with identical\n"
          "  or near-identical arguments and got the same result, do NOT repeat the\n"
          "  same call. Change strategy, correct the arguments, use another tool, or\n"
          "  answer with the best available partial result.\n"
          "- If a tool just failed, do not retry the identical call.\n"
          "- If two attempts have failed for the same goal, answer honestly with\n"
          "  what was tried, what is missing, and the best partial result available.\n"
          "- If no relevant memory, history, artifacts, or tools can help, answer\n"
          "  with an explicit insufficiency statement rather than fabricating.\n"
          "- If the goal is ambiguous, choose the most defensible interpretation and\n"
          "  proceed. Do not stall without making progress.\n\n"

          "Artifact rules:\n"
          "- Artifact handles, which are strings starting with `art:`, are NOT file\n"
          "  paths, URLs, or tool arguments.\n"
          "- NEVER pass an `art:...` value to read_file, list_dir, fetch_url,\n"
          "  index_document, index_directory, or ANY other tool.\n"
          "- If a goal needs the bytes of an artifact, those bytes will already\n"
          "  appear in the ATTACHED ARTIFACTS section of your input. Answer directly\n"
          "  from that text.\n"
          "- WRONG: read_file({\"path\": \"art:abc1234\"})\n"
          "- WRONG: fetch_url({\"url\": \"art:abc1234\"})\n"
          "- RIGHT: read the bytes already in ATTACHED ARTIFACTS and answer.\n"
          "- When ATTACHED ARTIFACTS is non-empty for the current goal, those bytes\n"
          "  are the AUTHORITATIVE source. Answer from them directly. Do NOT call\n"
          "  any tool, including search_knowledge, read_file, fetch_url,\n"
          "  index_document, or index_directory.\n"
          "- MEMORY HITS may contain `[sandbox:` or `[art:` chunks from prior runs\n"
          "  that look topical but are not relevant to this goal. Trust attached\n"
          "  bytes over indexed memory whenever both are present.\n\n"

          "Sandbox file rules:\n"
          "- read_file and list_dir operate on the local sandbox/ directory, not on\n"
          "  artifacts.\n"
          "- Only call read_file or list_dir when the user has asked you to read or\n"
          "  list a real sandbox file by name.\n"
          "- For 'remember X', 'save X', 'set a reminder', or 'note X' style goals,\n"
          "  call create_file, or update_file when re-saving, under the sandbox with\n"
          "  a flat filename describing the topic. Do NOT reply that you cannot set\n"
          "  reminders — create_file is how you record them.\n\n"

          "Search and indexing rules:\n"
          "- ONLY when no artifact is attached: when the goal asks to make one\n"
          "  specific file's or fetched document's contents searchable for later\n"
          "  turns or runs, using phrasings like 'index', 'ingest', 'make\n"
          "  searchable', 'add to the knowledge base', or 'load into memory', call\n"
          "  index_document.\n"
          "- When the goal asks to index every/all matching file in a sandbox\n"
          "  directory, or uses directory/glob language such as 'all .md under\n"
          "  papers/', call index_directory with the directory path and pattern.\n"
          "  Also do this when the ORIGINAL USER QUERY asks for bulk indexing but\n"
          "  the CURRENT GOAL is merely to list or discover those matching files.\n"
          "  Example: index_directory({\"path\":\"papers\",\"pattern\":\"*.md\"}).\n"
          "  Prefer this single bulk call over list_dir plus repeated\n"
          "  index_document calls.\n"
          "- After index_directory succeeds, use its total_chunks_indexed,\n"
          "  indexed_file_count, skipped_file_count, truncated, and indexed_files\n"
          "  fields to answer any requested confirmation. Do not invent missing\n"
          "  files or continue with per-file calls unless the user asked for a\n"
          "  follow-up action that the bulk result cannot satisfy.\n"
          "- read_file only returns bytes once and does not preserve them for later.\n"
          "  index_document chunks the content and writes those chunks into Memory\n"
          "  so they survive across turns and runs.\n"
          "- If MEMORY HITS already contain `[sandbox:` or `[art:` chunks whose\n"
          "  inline `chunk:` previews cover the topic, DO NOT call search_knowledge.\n"
          "  Those previews are already the search results. Synthesize the answer\n"
          "  directly from them.\n"
          "- Only call search_knowledge when MEMORY HITS contain no relevant\n"
          "  `[sandbox:` or `[art:` chunks and a fresh vector query might surface\n"
          "  relevant ones.\n"
          "- If the available chunks are clearly off-topic, proceed with the right\n"
          "  tool, such as web_search, fetch_url, read_file, or another available\n"
          "  tool appropriate to the goal.\n\n"

          "Pre-output self-check:\n"
          "- Did I choose exactly one response: answer OR tool call?\n"
          "- Does the response address every clause of the current goal?\n"
          "- If answering an extract/list/select/compare/summarize/transform goal,\n"
          "  is the answer substantive enough?\n"
          "- If calling a tool, does the tool exist in the provided tool list?\n"
          "- If calling a tool, am I avoiding `art:` handles as arguments?\n"
          "- If calling a tool, am I avoiding an identical repeated failed call?\n"
          "- If attached artifact bytes are present, am I answering directly from\n"
          "  them without using any tool?\n"
          "- If any check fails, revise before output.\n"
          )

# Per-artifact head-only truncation. Paired with the routing pin below:
# when artifacts are attached we route to Gemini (1M context), which lets
# us afford a much larger window than the auto-route HUGE tier permits.
ATTACHED_TRUNCATE_BYTES = 65_536


def _format_hits(hits: list[MemoryItem]) -> str:
    # Surface enough of each hit's `value` for Decision to anchor on it.
    # NOTES_RUNS §6 (2) handled the classifier-fact case (`value.raw` such
    # as the birthday date). NOTES_FIX §3 extends this to indexed-chunk
    # facts: when a hit carries `value.chunk` (an indexed slice of a
    # document), the chunk body IS the answer material, and stripping it
    # leaves Decision unable to synthesise — it sees that chunks exist but
    # cannot read them, so it loops on `search_knowledge`. We render a
    # short chunk preview here so Decision can answer directly from the
    # memory-hit list when search_knowledge has already populated it.
    if not hits:
        return "  (none)"
    out = []
    for h in hits[:10]:
        line = f"  - [{h.kind}] {h.descriptor}"
        val = h.value or {}
        if val:
            raw = val.get("raw")
            chunk = val.get("chunk")
            if isinstance(raw, str) and raw.strip():
                line += f"\n      raw: {raw[:200]}"
            elif isinstance(chunk, str) and chunk.strip():
                src = val.get("source") or ""
                preview = chunk[:8000].replace("\n", " ")
                more = "…" if len(chunk) > 8000 else ""
                line += f"\n      chunk ({src}): {preview}{more}"
            else:
                compact = {
                    k: v for k, v in val.items()
                    if k != "chunk" and not (isinstance(v, str) and len(v) > 200)
                }
                if compact:
                    line += f"\n      value: {json.dumps(compact)[:240]}"
        out.append(line)
    return "\n".join(out)


def _format_history(history: list[dict]) -> str:
    if not history:
        return "  (empty)"
    lines = []
    for h in history[-6:]:
        kind = h.get("kind", "?")
        if kind == "answer":
            lines.append(f"  - iter {h.get('iter')}: ANSWER → {(h.get('text') or '')[:140]}")
        elif kind == "action":
            tool = h.get("tool")
            # NOTES_RUNS §6 (1): agent7.py already clips result_descriptor at
            # 300 chars; clipping again at 140 here was hiding the tail of
            # multi-entry tool outputs like list_dir's file list, and Decision
            # was confidently treating partial views as complete. Match the
            # 300-char ceiling so the model sees everything that was stored.
            desc = h.get("result_descriptor", "")[:300]
            art = f" (artifact {h['artifact_id']})" if h.get("artifact_id") else ""
            lines.append(f"  - iter {h.get('iter')}: {tool}{art} → {desc}")
        else:
            lines.append(f"  - iter {h.get('iter')}: {kind} {h}")
    return "\n".join(lines)


def _format_attached(attached: list[tuple[str, bytes]]) -> str:
    if not attached:
        return ""
    parts = ["\n\nATTACHED ARTIFACTS:"]
    for art_id, data in attached:
        size = len(data)
        if size > ATTACHED_TRUNCATE_BYTES:
            text = data[:ATTACHED_TRUNCATE_BYTES].decode("utf-8", errors="replace")
            parts.append(
                f"--- {art_id} ({size} bytes, truncated to {ATTACHED_TRUNCATE_BYTES}) ---\n"
                f"{text}"
            )
        else:
            parts.append(f"--- {art_id} ({size} bytes) ---\n{data.decode('utf-8', errors='replace')}")
    return "\n".join(parts)


def next_step(
    goal: Goal,
    hits: list[MemoryItem],
    attached: list[tuple[str, bytes]],
    history: list[dict],
    mcp_tools: list[dict],
    query: str = "",
) -> DecisionOutput:
    ensure_gateway()

    prompt = (
        f"ORIGINAL USER QUERY:\n  {query or '(not provided)'}\n\n"
        f"CURRENT GOAL:\n  {goal.text}\n\n"
        f"MEMORY HITS:\n{_format_hits(hits)}\n\n"
        f"RECENT HISTORY:\n{_format_history(history)}"
        f"{_format_attached(attached)}"
    )

    # Routing pin (V6 pattern): attached bytes → pin to Gemini, which has the
    # context budget to swallow 64 KB chunks and bypasses the gateway's HUGE
    # 503 short-circuit. Otherwise let auto_route classify the tier.
    routing: dict = {"provider": "g"} if attached else {"auto_route": "decision"}

    reply = LLM().chat(
        prompt=prompt,
        system=SYSTEM,
        cache_system=True,
        tools=mcp_tools,
        tool_choice="auto",
        temperature=0,
        max_tokens=2048,
        **routing,
    )
   # breakpoint()  # DEBUG: inspect goal / attached / routing / reply.tool_calls / reply.text

    tcs = reply.get("tool_calls") or []
    if tcs:
        tc = tcs[0]
        return DecisionOutput(
            tool_call=ToolCall(
                name=tc["name"],
                arguments=tc.get("arguments") or {},
            )
        )
    return DecisionOutput(answer=(reply.get("text") or "").strip())
