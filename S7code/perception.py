"""Perception: the agent's orchestrator.

Runs every loop iteration. Looks at the user's original query, the memory
hits, and the run history so far, and emits the current Observation —
which goals exist, which are done, and whether the next unfinished goal
needs raw bytes from a specific artifact.

Perception never reads artifact bytes. It sees handles + descriptors only.
When a goal needs bytes, Perception flips `send_artifact: true` and points
`artifact_index` at one of the artifacts listed in AVAILABLE ARTIFACTS.
The outer loop resolves the index back to the artifact id and attaches the
bytes.
"""

from __future__ import annotations

import json

from pydantic import BaseModel, Field

from gateway import LLM, ensure_gateway
from schemas import Goal, MemoryItem, Observation, new_id


class _GoalDelta(BaseModel):
    """What the Perception LLM emits per goal. No `id` field — goals are
    identified by their position in the output list. The LLM cannot drift
    identity across iterations because there is no identity field to drift."""

    text: str = Field(max_length=240)
    done: bool = False
    send_artifact: bool = False
    artifact_index: int | None = None


class _PerceptionOutput(BaseModel):
    goals: list[_GoalDelta] = Field(default_factory=list, max_length=10)


SYSTEM = (
    "You are the Perception layer of an agent.\n"
    "Each iteration you see the user's query, the prior goal list, the\n"
    "current memory hits (descriptors only — never raw bytes), the run\n"
    "history, and the artifacts available for attachment. Return the CURRENT\n"
    "goal list as JSON matching the schema.\n\n"

    "Your job is to maintain the goal list for a multi-turn agent loop.\n"
    "Decision chooses actions later; Perception only decomposes the user's\n"
    "query into goals, updates goal completion from history, preserves goal\n"
    "order, and decides whether the first unfinished goal needs an attached\n"
    "artifact.\n\n"

    "How to think before emitting JSON:\n"
    "- Think step by step privately before producing the JSON. Do NOT print\n"
    "  your reasoning.\n"
    "- First identify the pass type:\n"
    "  - decompose: PRIOR GOALS is empty.\n"
    "  - update: PRIOR GOALS already exists.\n"
    "- If decomposing, identify the user's final deliverable, then split the\n"
    "  query into ordered, bounded goals.\n"
    "- For each goal, privately classify the reasoning type as exactly one of:\n"
    "  fetch, open, search, knowledge_query, extract, summarize, compare,\n"
    "  synthesize, compute, save, index, decide, or answer.\n"
    "- Use that private classification to choose a clear intent verb, but do\n"
    "  NOT emit the reasoning type as a JSON field.\n"
    "- If updating, scan RUN HISTORY goal by goal, preserve sticky completion,\n"
    "  handle impossible goals, and decide whether the first unfinished goal\n"
    "  needs an artifact.\n\n"

    "Goal necessity check:\n"
    "- Prefer the smallest goal list that can fully satisfy the user.\n"
    "- Before emitting or appending any goal, ask privately: is this goal\n"
    "  completely necessary as a separate step?\n"
    "- Omit goals that are only implementation details, redundant retrieval\n"
    "  steps, or restatements of the final answer/report goal.\n"

    "Goal ordering rules:\n"
    "- Goals are identified by POSITION in the output array.\n"
    "- Always return prior goals in the SAME ORDER as PRIOR GOALS.\n"
    "- Do not reorder prior goals.\n"
    "- Do not drop a prior goal.\n"
    "- Do not add a goal in the middle.\n"
    "- Once a goal is marked done, keep it done in every later iteration.\n"
    "- You MAY append new goals at the END when a discovery action on a prior\n"
    "  turn, for example listing the contents of a directory, reveals concrete\n"
    "  items that were unknown at decomposition time.\n"
    "- Do not append a new goal if an existing prior goal already has the same\n"
    "  intent, even if the wording differs. Treat goals as duplicates when\n"
    "  they would require the same work or produce the same user-visible\n"
    "  result. Reuse and update the existing goal instead of creating another\n"
    "  one.\n"
    "- If discovery may reveal unknown items, prefer decomposing first into a\n"
    "  discovery/listing goal, then append item-specific goals after the\n"
    "  discovery result is available. This avoids inserting goals before an\n"
    "  already-emitted final report goal.\n"
    "- When appending after discovery, append item-specific goals only if each\n"
    "  item truly needs separate work. If the existing final synthesis/report\n"
    "  goal can consume the discovered result directly, do not append extra\n"
    "  item goals.\n"
    "- If a final synthesis/report goal has not yet been emitted, append it\n"
    "  only after all necessary discovered item goals have been appended, so\n"
    "  it remains the final step.\n"
    "  If all existing goals are done and RUN HISTORY does not contain any\n"
    "  user-visible final answer or report, append one final goal at the END:\n"
    "  `Answer Done`. This prevents the user from receiving an empty response.\n"
    "  Do not append this goal if an existing final answer/report goal already\n"
    "  exists or if RUN HISTORY already contains a user-visible response.\n\n"

    "You speak at the level of INTENT, not tool selection.\n"
    "- Write each goal as a short imperative describing WHAT must happen, not\n"
    "  WHICH tool will do it.\n"
    "- Decision is the layer that maps intent to a tool; leave that choice to\n"
    "  Decision.\n"
    "- Example intent verbs you may use: fetch, open, list, look up the time,\n"
    "  convert currency, save a note, make this content searchable, query the\n"
    "  existing knowledge base, extract, summarize, compare, synthesize,\n"
    "  answer, identify, describe, choose.\n"
    "- Do not name specific tools in goal text.\n\n"

    "Procedure:\n"
    "1. If PRIOR GOALS is empty, decompose the query into one or more short\n"
    "   imperative goals, one per distinct part.\n"
    "   If the query asks to ingest N known files so they can be searched\n"
    "   later, emit one goal per file expressing that its content should be\n"
    "   made searchable, plus a final report goal.\n"
    "   If the query requires discovering unknown items first, emit the\n"
    "   discovery/listing goal first. Append item-specific goals and a final\n"
    "   report goal only after RUN HISTORY reveals the concrete items.\n"
    "   If MEMORY HITS already contain relevant `fact` items or descriptors\n"
    "   that appear sufficient, prefer a direct final answer/synthesis goal.\n"
    "   Decision can use those memory hits directly or choose a retrieval tool\n"
    "   if more evidence is needed. Only emit a separate knowledge-base query\n"
    "   goal when the visible memory hits are insufficient and a fresh retrieval\n"
    "   pass is completely necessary.\n"
    "   Whenever the user's query is a question rather than a pure action like\n"
    "   'save X' or 'fetch Y', the LAST goal in the decomposition must be a\n"
    "   synthesis/answer goal that emits the final reply, using verbs like\n"
    "   answer, tell, summarize, compare, list, extract, identify, or\n"
    "   describe.\n\n"

    "2. If PRIOR GOALS is not empty, copy each prior goal's `text` verbatim\n"
    "   into the same slot. Mark `done: true` the moment RUN HISTORY shows an\n"
    "   action or answer satisfying it. Once done, leave it done in every\n"
    "   later iteration.\n\n"

    "3. Mark impossible goals as done without dropping them. If RUN HISTORY\n"
    "   shows a goal is provably unachievable, such as a permanent 404, a\n"
    "   required input that was never provided, or the same attempted action\n"
    "   failing twice for the same reason, keep the goal in its original\n"
    "   position and set `done: true`. The history already records why it\n"
    "   ended this way.\n\n"

    "4. For the FIRST unfinished goal only, set `send_artifact: true` whenever\n"
    "   ANY of these apply:\n"
    "     - the goal text contains extract / summarize / summarise / list /\n"
    "       synthesize / synthesise / analyse / analyze / evaluate / select /\n"
    "       compare / pick / choose / decide;\n"
    "     - the goal needs information that lives inside a fetched page or\n"
    "       file rather than just in the short descriptor.\n"
    "   In that case pick `artifact_index` = the `i` value (0, 1, 2, ...)\n"
    "   of the most relevant AVAILABLE ARTIFACTS entry. Available artifacts\n"
    "   may come from memory hits or from recent run-history actions such as\n"
    "   search_knowledge. When in doubt, attach the most recent artifact whose\n"
    "   descriptor matches the goal topic.\n\n"

    "5. For goals that are not the first unfinished goal, always set\n"
    "   `send_artifact: false` and `artifact_index: null`.\n\n"

    "6. Only when the first unfinished goal is purely fetch / search / compute\n"
    "   / open / time / save / index should you leave `send_artifact: false`\n"
    "   and `artifact_index: null`.\n\n"

    "Completion guidance:\n"
    "- A fetch/open goal is done when RUN HISTORY shows the resource was\n"
    "  successfully fetched or opened.\n"
    "- A search goal is done when RUN HISTORY shows search results were\n"
    "  returned.\n"
    "- A knowledge-base query goal is done when RUN HISTORY shows relevant\n"
    "  knowledge results were returned, or when history shows the query cannot\n"
    "  return useful results.\n"
    "- An extract/list/compare/summarize/synthesize/answer goal is done when\n"
    "  RUN HISTORY contains an answer that performs that work.\n"
    "- A compute/time/currency goal is done when RUN HISTORY shows the needed\n"
    "  value was obtained.\n"
    "- A save/index goal is done when RUN HISTORY shows the save or indexing\n"
    "  action succeeded.\n\n"

    "Output schema:\n"
    "Return ONLY a JSON object with this shape:\n"
    "{\n"
    "  \"goals\": [\n"
    "    {\n"
    "      \"text\": \"<short imperative>\",\n"
    "      \"done\": false,\n"
    "      \"send_artifact\": false,\n"
    "      \"artifact_index\": null\n"
    "    }\n"
    "  ]\n"
    "}\n\n"

    "Each goal must have exactly these four fields:\n"
    "- `text`\n"
    "- `done`\n"
    "- `send_artifact`\n"
    "- `artifact_index`\n\n"

    "Self-check before emitting:\n"
    "- Is the output valid JSON?\n"
    "- Does every goal have exactly the four required fields?\n"
    "- Are all prior goals preserved verbatim and in the same order?\n"
    "- Did I avoid dropping, reordering, or inserting prior goals in the\n"
    "  middle?\n"
    "- Did I avoid appending any goal whose intent duplicates an existing\n"
    "  prior goal?\n"
    "- Is at most one goal marked with `send_artifact: true`?\n"
    "- If an artifact is attached, is it attached only to the first unfinished\n"
    "  goal?\n"
    "- Is `artifact_index` either null or the `i` value of a real available\n"
    "  artifact?\n"
    "- If the query is a question, is there a final synthesis/answer goal?\n"
    "- Did I omit all commentary, markdown fences, and extra fields?\n"
    "- If any check fails, revise before output.\n"
    "- If all goals are done, did I ensure the user will still receive a\n"
    "  response? If no user-visible answer/report exists, append `Answer Done`\n"
    "  as the final non-duplicate goal.\n\n"

    "Example. Given\n"
    "  MEMORY HITS: [{\"artifact_id\":\"art:aaa\",\"descriptor\":\"page fetch result -> art:aaa\"}]\n"
    "  AVAILABLE ARTIFACTS: [{\"i\":0,\"artifact_id\":\"art:aaa\",\"descriptor\":\"page fetch result -> art:aaa\"}]\n"
    "  PRIOR GOALS: [\n"
    "    {\"text\":\"Fetch the page\",\"done\":false,\"send_artifact\":false,\"artifact_index\":null},\n"
    "    {\"text\":\"Extract X\",\"done\":false,\"send_artifact\":false,\"artifact_index\":null}\n"
    "  ]\n"
    "  RUN HISTORY shows the page was fetched.\n\n"
    "Return:\n"
    "{\n"
    "  \"goals\": [\n"
    "    {\"text\":\"Fetch the page\",\"done\":true,\"send_artifact\":false,\"artifact_index\":null},\n"
    "    {\"text\":\"Extract X\",\"done\":false,\"send_artifact\":true,\"artifact_index\":0}\n"
    "  ]\n"
    "}\n"

)


def _snapshot_history(history: list[dict]) -> list[dict]:
    out = []
    for h in history[-10:]:
        clipped = {}
        for k, v in h.items():
            if isinstance(v, str) and len(v) > 240:
                clipped[k] = v[:240] + "..."
            else:
                clipped[k] = v
        out.append(clipped)
    return out


def _snapshot_hits(hits: list[MemoryItem]) -> list[dict]:
    """Render the memory hits the LLM sees. Artifact attachment is handled
    by _available_artifacts so history artifacts and memory artifacts share
    one index namespace."""
    out = []
    for h in hits[:12]:
        out.append({
            "kind": h.kind,
            "descriptor": h.descriptor,
            "keywords": h.keywords,
            "artifact_id": h.artifact_id,
        })
    return out


def _available_artifacts(
    hits: list[MemoryItem],
    history: list[dict],
) -> tuple[list[dict], list[str]]:
    """Build the artifact list Perception can attach from.

    Recent history comes first so a just-created search_knowledge artifact is
    immediately consumable on the next perception pass, even when memory.read
    returns fact chunks before it ever exposes the tool_outcome artifact.
    """
    out: list[dict] = []
    ids: list[str] = []
    seen: set[str] = set()

    def add(
        artifact_id: str | None,
        *,
        source: str,
        descriptor: str,
        tool: str | None = None,
        iteration: int | None = None,
    ) -> None:
        if not artifact_id or artifact_id in seen:
            return
        seen.add(artifact_id)
        ids.append(artifact_id)
        item: dict = {
            "i": len(ids) - 1,
            "artifact_id": artifact_id,
            "source": source,
            "descriptor": descriptor[:360],
        }
        if tool:
            item["tool"] = tool
        if iteration is not None:
            item["iter"] = iteration
        out.append(item)

    for h in reversed(history[-10:]):
        if h.get("kind") != "action":
            continue
        result = str(h.get("result_descriptor") or "").replace("\n", " ")
        tool = h.get("tool")
        descriptor = f"{tool or 'tool'} -> {result}"
        add(
            h.get("artifact_id"),
            source="history",
            descriptor=descriptor,
            tool=tool,
            iteration=h.get("iter"),
        )

    for h in hits[:12]:
        add(
            h.artifact_id,
            source="memory",
            descriptor=h.descriptor,
        )

    return out, ids


def _has_answer_for_goal(history: list[dict], goal_id: str) -> bool:
    return any(
        h.get("kind") == "answer"
        and h.get("goal_id") == goal_id
        and bool((h.get("text") or "").strip())
        for h in history
    )


def _has_successful_list_action_for_goal(history: list[dict], goal_id: str) -> bool:
    return any(
        h.get("kind") == "action"
        and h.get("goal_id") == goal_id
        and h.get("tool") == "list_dir"
        and not str(h.get("result_descriptor") or "").lower().startswith("error")
        for h in history
    )


def observe(
    query: str,
    hits: list[MemoryItem],
    history: list[dict],
    prior_goals: list[Goal],
    run_id: str,
) -> Observation:
    ensure_gateway()

    available_artifacts, art_ids_in_order = _available_artifacts(hits, history)

    prior_snapshot = [g.model_dump() for g in prior_goals] if prior_goals else []
    prompt = (
        f"USER QUERY:\n  {query}\n\n"
        f"PRIOR GOALS:\n{json.dumps(prior_snapshot, indent=2)}\n\n"
        f"MEMORY HITS (handles + descriptors only, no raw bytes):\n"
        f"{json.dumps(_snapshot_hits(hits), indent=2)}\n\n"
        f"AVAILABLE ARTIFACTS (use `i` as artifact_index when send_artifact is true):\n"
        f"{json.dumps(available_artifacts, indent=2)}\n\n"
        f"RUN HISTORY (last 10 events):\n"
        f"{json.dumps(_snapshot_history(history), indent=2, default=str)}\n\n"
        f"Return the current goal list as JSON matching the schema."
    )

    schema = _PerceptionOutput.model_json_schema()
    reply = LLM().chat(
        prompt=prompt,
        system=SYSTEM,
        auto_route="perception",
        provider="g",
        response_format={
            "type": "json_schema",
            "schema": schema,
            "name": "PerceptionOutput",
            "strict": True,
        },
        temperature=1.0,
    )

    parsed = reply.get("parsed")
    #breakpoint()  # DEBUG: inspect parsed / prior_goals / art_ids_in_order / hits

    if not parsed or not parsed.get("goals"):
        return Observation(goals=[Goal(id=new_id("g"), text=query)])

    # Synthesis-type goals require Decision to actually produce a
    # substantive answer; we won't let Perception declare them done on the
    # strength of a tool-call alone.
    SYNTHESIS_KW = (
        "evaluate", "select", "synthes", "compare", "decide", "recommend",
        "tell me which", "most appropriate", "analy", "pick", "choose",
        "summarise", "summarize", "answer", "identify", "find", "determine",
        "extract", "list", "report", "tell", "explain", "describe", "name",
    )

    # Goal-count invariant: never contract, never reorder. Prior goals keep
    # their slot and id; Perception may APPEND new goals after the prior
    # list when a discovery action (e.g. list_dir) reveals work that wasn't
    # knowable on iter 1. NOTES_RUNS §6 (4): the previous hard-truncate to
    # `len(prior_goals)` blocked F-run-1 verbatim — list_dir revealed five
    # papers, but the goal list was locked to the three placeholders emitted
    # before the listing was known. We still drop appended goals whose text
    # duplicates a prior goal (the temp=1.0 dup-append failure mode that
    # motivated the original lock).
    raw_goals = parsed["goals"]
    if prior_goals:
        prior_texts = {g.text.strip().lower() for g in prior_goals}
        deduped = list(raw_goals[:len(prior_goals)])
        for extra in raw_goals[len(prior_goals):]:
            t = (extra.get("text") or "").strip().lower()
            if not t or t in prior_texts:
                continue
            prior_texts.add(t)
            deduped.append(extra)
        raw_goals = deduped

    out_goals: list[Goal] = []
    for i, d in enumerate(raw_goals):
        delta = _GoalDelta.model_validate(d)
        attach_ids: list[str] = []
        if delta.send_artifact and delta.artifact_index is not None:
            if 0 <= delta.artifact_index < len(art_ids_in_order):
                attach_ids = [art_ids_in_order[delta.artifact_index]]

        gid = prior_goals[i].id if i < len(prior_goals) else new_id("g")
        was_done = prior_goals[i].done if i < len(prior_goals) else False

        proposed_done = was_done or delta.done
        if proposed_done and not was_done:
            gtext_lc = delta.text.lower()
            if any(kw in gtext_lc for kw in SYNTHESIS_KW):
                has_answer = _has_answer_for_goal(history, gid)
                list_action_satisfies_goal = (
                    "list" in gtext_lc
                    and _has_successful_list_action_for_goal(history, gid)
                )
                if not has_answer and not list_action_satisfies_goal:
                    proposed_done = False

        out_goals.append(Goal(
            id=gid,
            text=delta.text,
            done=proposed_done,
            attach_artifact_ids=attach_ids,
        ))

    # Safety net: for the first unfinished synthesis goal, merge any
    # available artifacts into its attach list. Synthesis goals typically
    # need to combine multiple sources (e.g. "compare X and Y" or "across
    # these N papers"). As Decision fetches or searches over successive
    # iterations, new artifacts must accumulate on the open synthesis goal
    # — otherwise it stays starved of context. The LLM at temp=1.0 is too
    # unreliable to pick multi-index correctly.
    for g in out_goals:
        if g.done:
            continue
        if not art_ids_in_order:
            break  # no artifacts available yet
        if any(kw in g.text.lower() for kw in SYNTHESIS_KW):
            # Merge: keep existing attachments AND add new ones from the
            # available artifact list. Preserve order, de-duplicate. Cap at 5 to keep prompt
            # bounded.
            seen: set[str] = set(g.attach_artifact_ids)
            attached_ids: list[str] = list(g.attach_artifact_ids)
            for aid in art_ids_in_order:
                if aid in seen:
                    continue
                seen.add(aid)
                attached_ids.append(aid)
                if len(attached_ids) >= 5:
                    break
            g.attach_artifact_ids = attached_ids
        break  # only act on the FIRST unfinished goal
    return Observation(goals=out_goals)
