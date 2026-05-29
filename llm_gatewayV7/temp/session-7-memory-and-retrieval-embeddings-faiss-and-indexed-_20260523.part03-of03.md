"When is mom's birthday?" through the gateway's embed endpoint, FAISS returns the fact item from run 1, Perception sees the date in the rendered hit, and Decision answers from memory.

**Query D. Asyncio research (multi-source synthesis, carryover)**

```
Search for "Python asyncio best practices", read the top 3 results,
and give me a short numbered list of the advice they agree on.
```

Six iterations. The agent searches, fetches three pages, and synthesises the common advice. Vector retrieval does not contribute; the three pages are attached to the synthesis goal as artifacts produced inside the same run.

**Query E. Single-document index and extract**

```
Index the file papers/attention.md and tell me what the three key
contributions of the Transformer architecture are according to this
paper.
```

Five iterations. Perception decomposes into two goals: index the file, then answer from the indexed content. Decision dispatches `index_document` on iteration one. Action reads the markdown file from the sandbox, chunks it into eleven 400-word windows with 80-word overlaps, embeds each chunk, and writes the chunks as fact items. Iteration two finds Perception scanning the memory hits, recognising the indexed chunks by their `[sandbox:papers/attention.md ...]` descriptors, and emitting an attach hint on the answer goal. Decision calls `search_knowledge` with a focused query and receives chunks describing self-attention, parallel computation, and positional encoding. The answer cites all three.

This is the simplest demonstration of the new tools. Indexing happens once. Retrieval happens once. The pattern composes naturally with everything else the agent already does.

**Query F. Cross-run document recall (FAISS persistence)**

```
Run 1: Index every .md file under papers/. Confirm how many chunks
       were indexed in total.
Run 2 (fresh process, persisted state):
       Across the papers I have indexed, what do they say about
       chain-of-thought reasoning?
```

Run 1 takes eleven iterations. Perception's first iteration emits a discovery goal that calls `list_dir` to enumerate the directory. The directory contains five paper files. Iteration two finds Perception appending five new goals at the end of the goal list, one per concrete file, and re-appending the original count-report goal as the final step. The append-after-discovery mechanism, established in Session 6's Perception SYSTEM, handles this gracefully. The five `index_document` calls run on iterations three through seven. Iteration eight reports the chunk count (fifteen chunks across the five papers). Iterations nine through eleven finalise.

Run 2 begins with a fresh agent process and intact persistent state. `memory.read` runs its first call against the persisted FAISS index. Perception observes that memory hits contain fact items with chunk descriptors, recognises the indexed corpus, and emits a single `search_knowledge` goal followed by a synthesis goal. Three iterations total. The agent answers from the persisted corpus without re-fetching any paper.

The architectural point lands here. The same agent code running in a different process arrives cold and reads its memory off disk. The FAISS index file on disk is the medium that crosses the process boundary. The `state/` directory between the two runs contains `memory.json` (twenty-three items, fifteen of them chunk facts), `index.faiss` (twenty-three vectors at dimension 768), and `index_ids.json` (twenty-three identifier strings in insertion order).

**Query G. Synonym recall (vector beats keyword)**

```
Across these papers, how do they handle the credit assignment
problem?
```

Four iterations. The phrase "credit assignment" appears in none of the indexed chunks; a grep over the five paper files returns zero hits. Pure keyword search returns nothing. The vector path, given an embedding of the query, surfaces chunks from four of the five papers that discuss conceptually related ideas: backpropagation through reasoning steps in the chain-of-thought paper, reward shaping in the DPO paper, the role of intermediate signals in the ReAct paper, and the parameter-efficient credit distribution argument in the LoRA paper. The synthesis goal pulls these four threads into an answer that attributes each claim to its source.

This is the strongest pedagogical demonstration in the set. Vector retrieval performs a search that keyword retrieval cannot. The architectural argument for embeddings in this session rests on this query.

**Query H. Cross-document synthesis**

```
Compare how the ReAct paper and the Chain-of-Thought paper differ
in their treatment of intermediate reasoning.
```

Three iterations. `search_knowledge` returns chunks from both papers. Decision reads the attached chunks and produces a comparison that distinguishes ReAct's interleaving of reasoning and tool actions from the chain-of-thought paper's emphasis on linear stepwise reasoning. The agent attributes each claim correctly.

The eight queries together cover the architectural surface that Session 7 introduces. The state on disk after the F-run-1 to F-run-2 sequence is documented in `S7/NOTES_RUNS.md` and is reproducible by running the same eight queries in the same order.

## **State on disk and what crosses the process boundary**

The persistence story is worth making explicit because it is what enables query F.

After indexing the five-paper corpus, the agent's `state/` directory contains three files:

```
state/
  memory.json        24 items: 15 chunk facts, 7 tool_outcomes, 2 classifier facts
  index.faiss        23 vectors at dimension 768
  index_ids.json     23 identifier strings, one per row of the FAISS index
```

The discrepancy between the twenty-four items in `memory.json` and the twenty-three vectors in the FAISS index is the scratchpad item that the user query produces; scratchpad items skip embedding by design. The remaining twenty-three items all carry vectors and appear in the FAISS index.

Both the agent process and the MCP subprocess write to these files. The agent's `memory.remember` and `memory.record_outcome` calls append to `memory.json` and to the FAISS index during the agent's main loop. The MCP subprocess's `index_document` tool, invoked through Decision via Action, runs in a separate Python process and writes to the same files. The agent's next memory read sees both kinds of writes because the index is reloaded from disk on every call.

The cross-process contract is simple. Whatever lives on disk after a write is what the next read sees. Caching the FAISS index in memory anywhere along the chain would break this contract. The Session 7 implementation makes the trade explicit: a few milliseconds of disk read per memory query in exchange for cross-process consistency without locking or shared-memory machinery.

A query against a process that has never been run before but starts with a populated `state/` directory works correctly. The agent has no in-process state to lose. It reads its memory off disk on iteration one. This is the property query F-run-2 exercises and the property you need to understand before you trust the agent to persist anything important.

## **Honest design choices for Session 7**

The first is that vector retrieval has no hybrid sparse partner. Production retrieval systems run a sparse retriever (BM25 or learned-sparse) and a dense retriever in parallel and combine the ranked lists with Reciprocal Rank Fusion. The current session uses dense retrieval alone. Hybrid retrieval will arrive in a later session.

The second is that chunking is heuristic. The sliding window splits documents at arbitrary word boundaries. Semantic chunking, which uses an LLM-aware boundary detector to respect sentences, paragraphs, and section breaks, will arrive in Session 8.

The third is that the FAISS index is reloaded from disk on every call. The cost is small at the scale a single student will reach during their assignment. At higher scale, a memory-mapped index with file-modification-time invalidation, or an inter-process lock, becomes the right pattern. The session does not attempt to model that scale.

The fourth is the fixed-embedding-model constraint. The gateway pins the embedding model to ensure that all vectors in the FAISS index live in the same semantic space. Changing the model silently invalidates every vector previously stored. The gateway README states this in bold; the session text restates it. Students who try to substitute a different model mid-project will lose all their indexed knowledge silently. The remedy is to delete the FAISS files and rebuild from `memory.json`, which still contains the original text in every descriptor.

Each of these simplifications has a forward pointer to the session that addresses it properly. The deferrals are deliberate. Adding all of them in this session would push the cognitive load past where students can integrate the changes with what they built in Session 6.

## **Forward pointers**

Session 8 introduces multi-agent DAG architecture and three retrieval upgrades that are natural extensions of what lands here.

Semantic chunking replaces the sliding window in `index_document`. The chunk boundaries are placed by an LLM-aware detector that recognises sentence boundaries, paragraph breaks, and structural markers. The chunker becomes its own small module with its own typed contract.

Hybrid retrieval with Reciprocal Rank Fusion combines the dense path from Session 7 with a sparse path implemented either as BM25 or as a learned-sparse model. The Memory read function gains a second retriever and a fusion step. The interface that the rest of the agent sees does not change.

Parallel fan-out at the agent loop level addresses the inefficiency surfaced by query F-run-1, which dispatches five `index_document` calls sequentially across eleven iterations. A DAG-based agent expresses these five calls as parallel nodes that execute concurrently inside an `asyncio.TaskGroup`. The eleven-iteration run compresses to four.

Skills arrive when the tool catalogue grows past what fits naturally inside Decision's prompt. A skill is an enumerated capability label that Perception can attach to a goal. Decision is invoked with the goal and a tool subset filtered by the skill. The skill abstraction is the architectural answer to the Perception tool-blindness rule established in this session: Perception influences which tools are available through a coarse label, never through specific tool names. The skill abstraction will land alongside the multi-agent architecture in Session 8.

Cross-encoder reranking is a candidate for a session beyond Session 8. The reranker is a small encoder that takes a query and a candidate chunk and produces a relevance score, used as a second-stage ranker over the top candidates returned by hybrid retrieval. The implementation is small but its placement in the architecture deserves its own treatment.

Knowledge-graph augmented retrieval and entity-level memory consolidation are further extensions, mentioned here only as forward-pointers.

## **Code**

[S6 and S7 Code](https://axiom.theschoolofai.in/uploads/0139d9cd-4de9-42e4-ab8e-b2fc7e1a3a1d.zip) [LLM Gateway V7](https://axiom.theschoolofai.in/uploads/867f0685-8fc1-48fc-aba7-2f61c0e8e180.zip)

## **Assignment**

Build something that uses RAG well, and prove the architecture is intact.

1.  Pass the eight base queries (A through H) from this session. Verbatim, within the iteration bounds named alongside each.
    
2.  Build a real RAG application over a corpus of fifty or more items. Pick a path:
    
    -   a Chrome plugin that indexes pages you visit;
    -   a desktop or cloud app over documents you choose;
    -   any application that needs retrieval to work.
3.  Design five queries against your corpus. Each must answer correctly with the index and fail without it. At least two must require semantic recall, where the query's words do not appear in the chunks that answer it.
    

Architectural rules carry over from this session. The grep test on Perception's SYSTEM stays the gate: zero MCP tool names inside. Adding a new MCP tool for a file format your corpus needs is welcome; its docstring is where Decision learns about it.

Submit a GitHub repository (README with the corpus manifest, the eight base traces, and the five custom traces with their no-corpus comparison), and a short video.

## **Video**

**Studio**