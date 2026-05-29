the Session 7 corpus, 400 words covers roughly two paragraphs and works well for the four test queries that read from indexed documents.

The honest limitation is that the chunker does not understand semantic boundaries. A chunk can begin mid-sentence and end mid-equation. The model receives the partial fragments and embeds them anyway. The embeddings are usually good enough; sometimes they are not. Session 8 introduces semantic chunking, in which the boundaries are placed by an LLM-aware boundary detector that knows about sentences, paragraphs, and section breaks. The sliding window stays in this session because it is simple, deterministic, and easy to read in source code.

## **The Memory upgrade**

The Memory service in Session 6 stored items in a single JSON file under `state/memory.json` and read them through a keyword overlap scoring function. The same file remains the source of truth in Session 7. Items now carry an optional `embedding: list[float] | None` field. Items of kind `fact`, `preference`, and `tool_outcome` populate the field at insertion time by calling the gateway's embed endpoint on the item's descriptor. Scratchpad items leave the field as null.

```
class MemoryItem(BaseModel):
    id: str
    kind: Literal["fact", "preference", "tool_outcome", "scratchpad"]
    keywords: list[str]
    descriptor: str
    value: dict
    artifact_id: str | None = None
    embedding: list[float] | None = None     # new in Session 7
    source: str
    run_id: str
    goal_id: str | None = None
    confidence: float = 1.0
    created_at: datetime
```

A second persistence file appears alongside `state/memory.json`. The FAISS index is written to `state/index.faiss` and the parallel identifier list to `state/index_ids.json`. The three files together constitute the durable memory of the agent. Clearing the agent's state means deleting all three.

The read path is the load-bearing change. It is implemented as vector first, with keyword as the fallback:

yes

no

memory.read query, history

embed the query  
via gateway

FAISS.search vector, k

any hits?

return ranked items

keyword overlap  
over memory.json

The vector path returns first. The keyword fallback fires when the gateway is unreachable, when no items in the corpus carry embeddings, or when the FAISS index is empty. In the eight worked queries of this session the fallback never fires after the first iteration of the first run, because by then at least one item carries an embedding. The fallback is a graceful-degradation mechanism rather than a co-equal retrieval path.

Two write paths exist. The Session 6 `remember` function for ambiguous free-form content runs the LLM classifier as before, then computes an embedding on the classified descriptor before persisting. The Session 6 `record_outcome` function for deterministic tool dispatches embeds the descriptor it constructs and persists the item with the vector. A small new function, `add_fact`, is used by the document-indexing tool to write chunks directly with no classifier call; the embedding is still computed at insertion.

```
def add_fact(descriptor: str, *, value: dict, keywords: list[str],
             source: str, run_id: str, goal_id: str | None = None) -> MemoryItem:
    embedding = _try_embed(descriptor, task_type="retrieval_document")
    item = MemoryItem(
        id=new_id("mem"),
        kind="fact",
        keywords=[k.lower() for k in keywords],
        descriptor=descriptor,
        value=value,
        embedding=embedding,
        source=source,
        run_id=run_id,
        goal_id=goal_id,
    )
    return _persist_item(item)
```

The `_persist_item` helper appends to `memory.json`, then appends to the in-process FAISS index, then writes the FAISS index back to disk. The persistence is synchronous; every write touches disk before returning. At the scale this session reaches, the disk cost is invisible.

One subtle property of the implementation is that the FAISS index is reloaded from disk on every call. The reasoning is that the MCP server runs as a subprocess of the agent. The MCP subprocess's `index_document` tool writes new chunks into Memory. Those writes update `memory.json` and `state/index.faiss` on disk. The agent process, on its next memory read, must see those writes. Caching the FAISS index in the agent process's memory would hide the MCP-subprocess writes. Reloading from disk on every call is a small cost in exchange for cross-process consistency. The decision is documented in code and is one of the implementation details Session 8 will revisit when parallel sub-agent execution makes this concurrency pattern more interesting.

## **The gateway upgrade**

The Session 5 gateway grew an `auto_route` mechanism, a router pool, and a per-provider failover ring. The Session 7 gateway adds one endpoint to that machinery. `POST /v1/embed` accepts a JSON body with a text string and an optional task-type label and returns a JSON body containing the embedding, the dimension, the provider that served the request, the exact model used, and the latency. The endpoint never sees agentic context: no system prompt, no tools, no prior history. It is the simplest endpoint in the gateway.

Gemini (gemini-embedding-001)Ollama (nomic)gateway V7agentGemini (gemini-embedding-001)Ollama (nomic)gateway V7agentalt\[Ollama available\]\[Ollama unavailable\]POST /v1/embed {text, task\_type}nomic-embed-text768-d vectorvector + provider=ollamagemini-embedding-001 (outputDimensionality=768)768-d vectorvector + provider=gemini

Two providers are configured. The first is Ollama running `nomic-embed-text`, which produces 768-dimensional vectors and is the default. The second is Gemini's `gemini-embedding-001`, which natively produces 3072-dimensional Matryoshka vectors and is sliced to 768 by the gateway so both providers return vectors in the same semantic space. The slicing is configured at the gateway level through the `outputDimensionality` parameter on the Gemini request. Without the slice, the two providers would produce vectors that cannot be mixed in a single FAISS index. The slice is the cost of using the same index across providers.

The gateway's documentation states the consequence in bold near the top: the embedding model is fixed for the lifetime of any FAISS index built against it. Changing `EMBED_OLLAMA_MODEL` from `nomic-embed-text` to a different model, or changing `EMBED_FALLBACK_MODEL` from `gemini-embedding-001` to a different model, or changing the configured output dimensionality, all silently invalidate every vector previously stored. The new vectors live in a different semantic space. Cosine similarities computed across the boundary are meaningless. The remedy is to delete the index files and rebuild from `memory.json`, which still contains the original text in each descriptor and chunk value.

The endpoint defends Gemini's free tier with a small rate budget and an exponential backoff. Ollama is local and uncapped. The agent code does not see these mechanics; it sees the embed call return a vector or raise an exception. The exception handling in Memory's `_try_embed` helper logs the failure and returns `None`, allowing the calling write to persist an item without an embedding. The keyword fallback in the read path then handles that item correctly. The failure mode is graceful and the agent continues to function.

## **The two new MCP tools**

The agent's MCP server gains two tools. Each is a thin shim over the Memory module.

`index_document(path: str, chunk_size: int = 400, overlap: int = 80)` reads either a sandbox file (when `path` is a relative path) or an artifact (when `path` begins with `art:`), splits the content into chunks with the default sliding window, and writes one `MemoryItem(kind="fact")` per chunk. Each chunk's descriptor begins with a bracketed source tag such as `[sandbox:papers/attention.md chunk 3/12]`, which lets Perception recognise indexed chunks later when it scans memory hits. The function returns the number of chunks indexed.

`search_knowledge(query: str, k: int = 5)` runs the Memory read path filtered to `kind="fact"` items and returns up to `k` chunks with their provenance. Decision can call this tool when the goal asks the agent to answer from an already-indexed corpus. The tool returns chunk previews along with the source label and any metadata stored on the original `MemoryItem`.

The docstrings on both tools carry the distinction that Decision must observe to pick correctly between similar-looking alternatives:

```
@mcp.tool()
def index_document(path: str, chunk_size: int = 400, overlap: int = 80) -> dict:
    """Chunk a sandbox file or artifact and write the chunks into Memory as
    fact records, where they become FAISS-searchable for later queries.
    Use this when the content must be searchable across later turns or runs.
    For one-shot inspection of a file's contents, use read_file."""

@mcp.tool()
def search_knowledge(query: str, k: int = 5) -> list[dict]:
    """Vector search over previously indexed fact chunks. Use this rather
    than re-fetching or re-reading source files when Memory already
    contains indexed chunks for the topic."""
```

The placement of this guidance in the docstrings, rather than in any prompt, is one of the architectural lessons this session documents. The next section explains why.

## **The architectural principle: tool-blindness in Perception**

Session 6 drew a clean boundary between the four roles. Perception decomposes the user's query into bounded goals. Decision picks the next action for one goal at a time. The MCP tool catalogue is part of Decision's input through the gateway's `tools=` parameter. Perception sees memory hits, the history, and the prior goal list. Perception does not see the tool catalogue.

The first implementation of the Session 7 tools regressed this boundary. When the model failed to select `index_document` on a goal that required indexing, the implementing process added a description of the tool catalogue to Perception's SYSTEM prompt, including specific tool names and usage hints. The test queries passed. The boundary was breached. Perception was now performing tool selection by name, which is Decision's job.

The regression is easy to slip into and worth understanding. Tool selection looked like a Perception problem because Perception emits the goals that Decision then dispatches. If the goal text said "use index\_document" then Decision would pick `index_document`; if the goal said "read the file" then Decision would pick `read_file`. The shortest path to passing the test was to make Perception emit the right goal text, which required Perception to know which tools existed. The shortest path was the wrong path.

Tool selection has two clean homes. The first is Decision's SYSTEM prompt, where general rules about choosing between similar-looking tools belong. The second is the docstrings on the MCP tools themselves, which Decision reads on every turn through the gateway's tool listing. The docstring is the right place for tool-specific selection guidance because it co-locates the guidance with the tool definition; the guidance moves whenever the tool does, and the LLM sees it precisely when it is selecting tools.

The boundary was restored by reverting Perception's SYSTEM to intent-level language and absorbing the tool-selection guidance into Decision's SYSTEM and into the docstrings of `index_document` and `search_knowledge`. The eight test queries continued to pass after the revert. The architectural property of tool-blindness in Perception is now testable: a grep over `perception.py` confirms that no MCP tool name appears inside the SYSTEM string.

The pattern generalises. Roles in this architecture are responsibilities, and each responsibility has a vocabulary appropriate to it. Pushing the vocabulary of one role into another role to make a test pass produces an implementation that works under the queries in scope and fails to scale. When the agent grows from eleven tools to fifty, a tool catalogue inside Perception's SYSTEM becomes a budget-killing context bloat. A skill abstraction will eventually let Perception emit goals tagged with capability labels and let Decision filter the tool list by skill. The skill abstraction earns its complexity precisely because Perception will need a way to influence which tools are available without naming them. Holding the boundary in Session 7 keeps the design open to that abstraction.

## **A diagnostic discipline: examine what a role sees**

The architectural drift above was caught by a habit of inquiry worth naming. When a role appears to be looping, hallucinating, or making the wrong choice, the reflexive instinct is to add a rule to that role's SYSTEM prompt. The instinct fails often enough that it deserves to be replaced by a procedure.

The procedure begins with a question. Before adding any rule, ask what the role actually saw on the turn where it misbehaved. Reconstruct, from the source code that builds the prompt, the exact text the role received. Include every typed object that was rendered into the prompt: the memory hits, the recent history, the attached artifacts, the available tools, the prior goal list. The visible input to the role is the rendering of these objects at the upstream boundary. The rendering is the code path that runs between the typed object and the string the model sees. That code path can silently drop fields, truncate to a length that hides the decisive token, or coerce a structured payload into an opaque string.

The role behaves correctly given what it saw. Almost always. The question to ask is whether the rendering layer presented the role with the information needed to decide correctly. If yes, the bug lives in the role's SYSTEM or the model size. If no, the bug lives upstream in the rendering, and the fix belongs there. Adding a rule to the role's SYSTEM when the upstream rendering was the cause produces an implementation that works under the queries in scope and accumulates technical debt with every iteration.

The Session 7 work surfaced two clean examples of this pattern. The first concerned the cross-run mom's-birthday query. On the second run, Decision was supposed to answer from a memory hit that contained the date. The first attempt at a fix added a rule to Decision's SYSTEM that said "answer from memory when memory contains the date". The rule was unnecessary. The actual cause was that the memory hit's `value.raw` field contained the date but the prompt-rendering function `_format_hits` was rendering only the descriptor and dropping the value. The descriptor in this case did not contain the date. Decision saw "mom's birthday remembered" but not "15 May 2026". The rule papered over the visible cause; the rendering function was the actual cause. The fix rendered the relevant `value` field in the prompt; the SYSTEM addition was removed.

The second example concerned the synonym-recall query against the indexed papers. On the third iteration of the run, Decision was looping on `search_knowledge` calls. The first attempt at a fix added an anti-loop rule to Decision's SYSTEM saying that the same tool with the same arguments must not be called twice in a row. The rule was wrong. The actual cause was that the memory hits returned by `search_knowledge` contained `value.chunk` fields with the chunk text, but `_format_hits` was rendering only the descriptors, which contained the source labels and chunk indices but not the chunk content. Decision saw "five chunks were found in the corpus" but had no way to tell what those chunks said. It concluded that the corpus must not contain the answer yet and asked for more chunks. The same five descriptors came back. The loop was rational given what Decision saw. The fix rendered `value.chunk` in `_format_hits` so Decision could read the content of the chunks attached to the goal. The loop disappeared without an anti-loop rule.

A general template for the procedure follows. The template is meant to be a checklist you can apply when they hit a role-level failure during their own assignment work.

```
Step 1. Capture the failure. Save the full agent trace from the
        iteration where the misbehaviour appeared.

Step 2. Identify the role. Which of Perception, Decision, Action,
        or Memory produced the output you consider wrong?

Step 3. Reconstruct the input. From the source code that builds
        the role's prompt or input dict, write out the exact text
        the role received on that turn. Render every typed object
        that was passed into the prompt. Pay particular attention
        to fields that may have been dropped by truncation or by
        the rendering function not addressing them.

Step 4. Ask the diagnostic question. Given the input you
        reconstructed, was the role's output rational?

           If yes, the bug is upstream in the rendering. Locate
           the rendering function and fix it to expose the field
           the role needed.

           If no, the bug is in the role itself. The role's
           SYSTEM is the right place to fix it, or the model size
           is too small for the task and the role needs a more
           capable worker through the gateway.

Step 5. Apply the fix at the right boundary. Do not patch the
        role's SYSTEM with a rule that compensates for a
        rendering bug. The rule will accumulate as the system
        grows and the rendering bug will surface again under a
        different query.
```

The procedure is short and the cases that follow it cleanly are common.

## **Worked queries**

Eight queries exercise the Session 7 implementation. The first four are the Session 6 carryover queries; they verify that the new vector machinery has not regressed the existing behaviour. The second four exercise the new capabilities: single-document indexing, cross-run persistence of the index, synonym recall through the vector path, and cross-document synthesis.

All eight queries were run verbatim against `agent7.py` after the architectural correction described above. The traces below are real and lightly cleaned for readability.

**Query A. Shannon Wikipedia (artifact attach, carryover)**

```
Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his
birth date, death date, and three key contributions to information
theory.
```

Three iterations. Decision picks `fetch_url`. Action pushes 263 KB of Wikipedia markdown to the artifact store. Perception attaches the artifact to the extraction goal in iteration two. Decision answers with the three contributions and the dates. The vector machinery is uninvolved; the answer comes from the attached artifact.

**Query B. Tokyo activities and weather (multi-goal, memory carryover, carryover)**

```
Find 3 family-friendly things to do in Tokyo this weekend.
Check Saturday's weather forecast there and tell me which one
is most appropriate.
```

Eight iterations. Perception decomposes into three goals: find activities, fetch the weather, select an activity given the weather. Memory carries the weather forecast from the second goal's tool outcome into the third goal's decision through the standard keyword path. The vector path participates but its results overlap with what keyword search would have returned.

**Query C. Mom's birthday (durable memory across runs, carryover)**

```
Run 1: My mom's birthday is 15 May 2026. Remember that and create
       reminders for two weeks before and on the day.
Run 2: When is mom's birthday?
```

Run 1 takes four iterations. The user's query is passed through `memory.remember`, the classifier extracts a `fact` item with the date in both the descriptor and the value, and two `create_file` calls produce reminder files in the sandbox. The fact item carries an embedding.

Run 2 takes three iterations and zero tool calls. The agent starts with empty in-process state. Memory's read on iteration one runs the query 