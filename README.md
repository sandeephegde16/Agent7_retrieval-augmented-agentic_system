# EAG V3 Week 7 - S7 RAG Agent Submission

This repository contains the Session 7 agent in `S7code/`. The submitted application is a local document RAG chat app over the Markdown corpus in `S7code/sandbox/papers/`, backed by a FastAPI UI and an MCP tool server.

## Application

Chosen path: desktop/cloud-style document app over a selected local document corpus.

The user chats with the S7 UI, the agent retrieves from the persisted FAISS-backed memory index, and Decision answers from indexed chunks or calls the MCP retrieval tool when more evidence is needed.

Run the gateway:

```bash
cd llm_gatewayV7
uv run main.py
```

Run the S7 UI:

```bash
cd S7code
uv run web_app.py
```

Default URLs:

```text
Gateway: http://127.0.0.1:8107
UI:      http://127.0.0.1:8707
```

## Architecture

The agent loop remains the Session 6 four-role architecture:

```text
memory.read -> perception.observe -> decision.next_step -> action.execute -> memory.record_outcome
```

Role ownership:

- `Memory`: durable typed records, vector embeddings, FAISS search, keyword fallback.
- `Perception`: goal list, goal completion, artifact attachment intent.
- `Decision`: exactly one next step: answer or one MCP tool call.
- `Action`: pure MCP dispatch and artifact persistence.

The RAG-specific pieces are:

- `S7code/memory.py`: persists `memory.json`, `index.faiss`, and `index_ids.json`.
- `S7code/mcp_server.py`: exposes `index_document`, `index_directory`, and `search_knowledge`.
- `S7code/artifacts.py`: stores large tool outputs outside the prompt and exposes handles.
- `S7code/web_app.py`: FastAPI chat UI with live logs and a stop-query endpoint.

## Architecture Gates

Perception must stay tool-blind. The gate is a grep over the Perception `SYSTEM` prompt for concrete MCP tool names:

```bash
awk '/^SYSTEM = /,/^\)/' S7code/perception.py | rg 'web_search|fetch_url|get_time|currency_convert|read_file|list_dir|create_file|update_file|edit_file|index_document|index_directory|search_knowledge'
```

Expected output:

```text
(empty)
```

Focused Perception verification:

```bash
cd S7code
PYTHONDONTWRITEBYTECODE=1 uv run pytest -q -p no:cacheprovider test_perception.py
```

Observed output:

```text
...                                                                      [100%]
3 passed in 0.07s
```

## Corpus Manifest

Corpus path:

```text
S7code/sandbox/papers/
```

Corpus size:

```text
56 Markdown files
641650 total bytes
```

Files:

```text
5667   ai_agent_tool_safety_notes_20260529.md
5665   ai_memory_system_patterns_20260529.md
10492  attention.md
10210  bm25_20260524.md
19996  building-agentic-systems-with-llms-the-four-roles_20260519.part01-of02.md
5728   building-agentic-systems-with-llms-the-four-roles_20260519.part02-of02.md
3984   chain of thought.md
20000  chatgpt_20260511.part01-of02.md
2728   chatgpt_20260511.part02-of02.md
10235  cot.md
10148  dpo.md
15518  eag-v3-curriculum-the-school-of-ai_20260523.md
20000  embedding-models-faiss-rebuilds-and-vector-consistency_20260524.part01-of02.md
1704   embedding-models-faiss-rebuilds-and-vector-consistency_20260524.part02-of02.md
5655   embedding_index_maintenance_20260529.md
19998  faiss_20260524.part01-of02.md
1641   faiss_20260524.part02-of02.md
5635   llm_gateway_routing_notes_20260529.md
10564  lora.md
5673   model_context_protocol_design_notes_20260529.md
16740  prefab-dynamic-ui_20260508.md
5674   prompt_contracts_for_agent_roles_20260529.md
2839   python-project-setup_20260508.md
5604   rag_failure_modes_catalog_20260529.md
10046  react.md
5699   retrieval_evaluation_playbook_20260529.md
11628  s6-agentic-architecture-tldr_20260517.md
19995  session-1-foundations-of-the-transformer-architecture_20260510.part01-of02.md
973    session-1-foundations-of-the-transformer-architecture_20260510.part02-of02.md
19998  session-2-modern-llm-internals-the-2026-model-landscape_20260510.part01-of02.md
1045   session-2-modern-llm-internals-the-2026-model-landscape_20260510.part02-of02.md
19999  session-3-developer-foundations-introduction-to-agentic-ai_20260510.part01-of03.md
19999  session-3-developer-foundations-introduction-to-agentic-ai_20260510.part02-of03.md
15617  session-3-developer-foundations-introduction-to-agentic-ai_20260510.part03-of03.md
4114   session-3-developer-foundations-your-first-agent-eag-v3_20260420.md
18985  session-4-model-context-protocol-mcp_20260510.md
14218  session-5-concepts_20260512.md
19993  session-5-planning-and-reasoning-with-language-models_20260510.part01-of03.md
19997  session-5-planning-and-reasoning-with-language-models_20260510.part02-of03.md
17973  session-5-planning-and-reasoning-with-language-models_20260510.part03-of03.md
20000  session-5_20260512.part01-of03.md
19800  session-5_20260512.part02-of03.md
11793  session-5_20260512.part03-of03.md
19999  session-6-agentic-architecture_20260517.part01-of03.md
19998  session-6-agentic-architecture_20260517.part02-of03.md
13739  session-6-agentic-architecture_20260517.part03-of03.md
8651   session-6-learnings_20260523(1).md
11977  session-6-learnings_20260523.md
19999  session-7-memory-and-retrieval-embeddings-faiss-and-indexed-_20260523.part01-of03.md
19995  session-7-memory-and-retrieval-embeddings-faiss-and-indexed-_20260523.part02-of03.md
12460  session-7-memory-and-retrieval-embeddings-faiss-and-indexed-_20260523.part03-of03.md
3804   session5-assignment-learning_20260516.md
5691   small_language_model_deployment_20260529.md
2421   thought-03-05-2026_20260503.md
5672   transformer_attention_implementation_notes_20260529.md
3274   transformers-ai-and-more_20260420.md
```

## Eight Base Queries

The base-query sections below keep the assignment's A-H structure. Captured local logs currently exist for B, D, E, F-run-1, and F-run-2. A and C outputs were captured manually and are included below. G and H observed iteration counts are recorded in the table.

| Query | Purpose | Expected Bound | Local Trace                | Observed Iterations | Status |
| --- | --- | ---: |----------------------------| ---: | -- |
| A | Shannon Wikipedia artifact attach | 3 | Manual output              | 3 | Captured |
| B | Tokyo activities plus weather | 8 | `S7code/logs/query2.log`   | 5 | Captured |
| C | Mom birthday durable memory | Run 1: 4, Run 2: 3 | Manual output              | - | Captured |
| D | Asyncio multi-source synthesis | 6 | `S7code/logs/query4.log`   | 5 | Captured |
| E | Single-document index and answer | 5 | `S7code/logs/query5.log`   | 3 | Captured |
| F1 | Index all Markdown files | 11 | `S7code/logs/query6.log`   | 4 | Captured |
| F2 | Fresh-process recall from persisted index | 3 | `S7code/logs/query6.1.log` | 11 | Captured |
| G | Semantic recall: credit assignment | 4 | -                          | 11 | Captured |
| H | Cross-document ReAct vs CoT comparison | 3 | -                          | 4 | Captured |

### Base Query A Output

Query:

```text
Fetch https://en.wikipedia.org/wiki/Claude_Shannon and tell me his
birth date, death date, and three key contributions to information
theory.
```

Iterations: 3

Output:

```text
Claude Shannon was born on April 30, 1916, and passed away on February 24, 2001.

His three key contributions to information theory include:

*   **Development of Information Entropy:** He introduced the concept of information entropy as a measure of the information content in a message, which quantifies the reduction of uncertainty.
*   **Founding of Information Theory:** Through his 1948 paper, "A Mathematical Theory of Communication," he established the field of information theory, providing the fundamental framework for the digital era.
*   **Introduction of the "Bit":** He formally introduced the term "bit" as the basic unit of information, which became the standard for measuring data.
```

### Base Query B Output

Query:

```text
Find 3 family-friendly things to do in Tokyo this weekend.
Check Saturday's weather forecast there and tell me which one
is most appropriate.
```

Iterations: 5

Output:

```text
Based on the weather forecast for Tokyo this Saturday, which indicates a high of 82°F (28°C) and sunny conditions, the most appropriate activity is **visiting the Ghibli Museum**.
While the museum is primarily indoors, its location in Mitaka and the surrounding Inokashira Park are perfect for enjoying the pleasant, warm weather. The other common family-friendly activities, such as exploring outdoor markets or visiting large public parks, would also be enjoyable, but the Ghibli Museum offers a unique, immersive experience that is well-suited for a sunny weekend day.
```

### Base Query C Output

Run 1 query:

```text
My mom's birthday is 15 May 2026. Remember that and create
reminders for two weeks before and on the day.
```

Run 1 output:

```text
Done
```

Run 2 query:

```text
When is mom's birthday?
```

Run 2 output:

```text
Mom's birthday is on May 15, 2026.
```

Iterations: 3 + 3

### Base Query D Output

Query:

```text
Search for "Python asyncio best practices", read the top 3 results,
and give me a short numbered list of the advice they agree on.
```

Iterations: 5

Output:

```text
Based on common industry guidance for Python's `asyncio`, here is a numbered list of best practices that are widely agreed upon:
1.  **Avoid Blocking the Event Loop:** Never perform CPU-intensive tasks or synchronous I/O operations (like `time.sleep()` or standard `requests` calls) directly inside an `async` function. Doing so halts the entire event loop, preventing other tasks from running. Use `run_in_executor` for blocking code or use asynchronous libraries (e.g., `aiohttp` instead of `requests`).
2.  **Use `asyncio.gather` or `TaskGroup` for Concurrency:** Instead of awaiting tasks one by one, use `asyncio.gather()` or the newer `asyncio.TaskGroup` (introduced in Python 3.11) to run multiple coroutines concurrently. This significantly improves performance by allowing I/O-bound operations to overlap.
3.  **Properly Manage Task Lifecycles:** Always ensure that tasks are properly awaited or cancelled. Leaving "dangling" tasks (tasks that are created but never awaited or tracked) can lead to resource leaks, silent failures, or unexpected behavior when the event loop closes.
4.  **Use Timeouts:** Always wrap network requests or long-running operations in `asyncio.wait_for()` to prevent your application from hanging indefinitely if a remote service or resource becomes unresponsive.
5.  **Prefer `asyncio.run()`:** For the entry point of your application, use `asyncio.run()` rather than manually creating and closing the event loop. It handles the setup and teardown of the loop, including the proper closing of asynchronous generators, in a standard and safe way.
```

### Base Query E Output

Query:

```text
Index the file papers/attention.md and tell me what the three key
contributions of the Transformer architecture are according to this
paper.
```

Iterations: 3

Output:

```text
According to the paper "Attention Is All You Need," the Transformer architecture introduces three key contributions:
1.  **Dispensing with Recurrence and Convolutions:** Unlike dominant sequence transduction models that rely on complex recurrent or convolutional neural networks, the Transformer is based solely on attention mechanisms.
2.  **Superior Quality and Performance:** Experiments on machine translation tasks demonstrate that the Transformer model achieves superior quality, establishing new state-of-the-art BLEU scores (e.g., 41.8 on WMT 2014 English-to-French) while outperforming existing best models.
3.  **Efficiency and Parallelization:** The architecture is significantly more parallelizable and requires much less time to train compared to previous models, achieving high-quality results with a fraction of the training costs.
```

### Base Query F1 Output

Query:

```text
Index every .md file under papers/. Confirm how many chunks
were indexed in total.
```

Iterations: 4

Output:

```text
A total of 15 chunks were indexed across all 5 files in the `papers/` directory.
```

### Base Query F2 Output

Query:

```text
Across the papers I have indexed, what do they say about
chain-of-thought reasoning?
```

Iterations: 11

Output:

```text
Based on the indexed papers, the primary discussion regarding chain-of-thought reasoning is found in the paper *ReAct: Synergizing Reasoning and Acting in Language Models*.
The paper highlights that the ReAct approach generates human-like task-solving trajectories that are more interpretable than baselines that lack these reasoning traces. By incorporating reasoning, the model is able to perform better on interactive decision-making benchmarks, such as ALFWorld and WebShop, compared to methods that do not utilize such reasoning traces. The other indexed papers, *Direct Preference Optimization* and *LoRA: Low-Rank Adaptation of Large Language Models*, focus on model alignment and parameter-efficient fine-tuning, respectively, and do not explicitly discuss chain-of-thought reasoning.
```

Note: F2 output is captured, but the run exceeded the assignment's 3-iteration bound and should be rerun after the indexed-corpus path is verified.

## Five Custom Corpus Queries

These five queries are designed against `S7code/sandbox/papers/`. They require the indexed corpus to answer well. At least two are semantic-recall queries where the wording is intentionally indirect.

### Custom Query 1: Retrieval Comparison

Trace: `S7code/logs/custom_query_1`

Iterations: 4

Query:

```text
When should dense vectors be preferred over BM25-style retrieval, and why is it recommended to combine both?
```

Output:

```text
Dense vectors and BM25-style (sparse) retrieval serve complementary roles in information retrieval, and they are best used together in production RAG systems to maximize accuracy.
**When to prefer dense vectors:**
Dense vectors should be preferred when your query is conceptual or semantic in nature. Because dense embedding models are trained to place semantically similar texts close together in vector space, they excel at understanding the intent behind a query even when the exact keywords do not match. For example, a query like "Why do solar supports corrode near the sea?" is best handled by dense retrieval because the model can map the concepts of "corrosion," "solar supports," and "sea" to relevant documents that may use different terminology.
**When to prefer BM25-style (sparse) retrieval:**
Sparse retrieval is superior when your query relies on exact terms, such as specific product codes, technical identifiers, or precise jargon. Because sparse models operate on exact token matching, they are highly effective for queries like "ASTM B117 HDG Z275 FRP 6061-T6," where the specific characters and numbers are critical and semantic approximation would likely lead to irrelevant results.
**Why combine both (Hybrid Retrieval):**
It is recommended to combine both approaches in production because they cover each other's weaknesses:
*   **Robustness:** Hybrid systems leverage the semantic breadth of dense vectors while maintaining the precision of sparse keyword matching.
*   **Coverage:** This combination ensures that the system can successfully retrieve documents whether the user is asking a broad conceptual question or searching for a specific technical identifier.
*   **Performance:** By using a fusion step to combine the results from both indices, production systems can provide a more comprehensive and reliable context to the LLM, significantly reducing the likelihood of missing critical information due to the limitations of a single retrieval method.
```

### Custom Query 2: Semantic Recall - Delayed Feedback

Trace: `S7code/logs/Custom_query_2`

Iterations: 4

Query:

```text
When useful feedback arrives only after a model has produced intermediate thoughts, preferences, or actions, what strategies in these papers make earlier choices trainable or controllable?
```

Output:

```text
To make early choices trainable and controllable when feedback is delayed, the papers advocate for strategies that enforce structure, validate outputs at boundaries, and decompose complex tasks into manageable sub-goals. These strategies enable models to operate predictably even before final outcomes are known:
*   **Structured Output and Validation (Pydantic on Boundaries):** By using typed schemas (e.g., Pydantic `BaseModel`) for all tool inputs and intermediate outputs, developers create a "source of truth" that the model must adhere to. This ensures that even if the final feedback is delayed, the intermediate actions are constrained to valid, predictable formats, preventing the model from drifting into unmanageable states.
*   **Goal Decomposition and Hierarchical Planning:** Complex tasks are broken down into smaller, solvable sub-goals. By forcing the model to plan explicitly (e.g., "What steps are needed to solve this?"), the agent creates a chain of intermediate milestones. Each milestone acts as a check-point where the model's reasoning can be evaluated or corrected before it proceeds to the next step, effectively shortening the feedback loop.
*   **Supervised Fine-Tuning (SFT) for Behavior Shaping:** SFT is used to train models on specific instruction-response pairs, structured outputs, and tool-usage patterns. This "shapes" the model's behavior so that its intermediate reasoning and action-selection processes are aligned with desired patterns, making the model inherently more controllable during the execution of multi-step tasks.
*   **System 2 Reasoning and Self-Validation:** Agents are designed with "Draft-Verify-Refine" loops where they are prompted to check their own work. By interleaving reasoning with tool actions (ReACT patterns) and requiring the model to validate its own intermediate results against a goal, the agent maintains control over its trajectory, allowing it to detect and correct errors before they propagate to the final output.
```

### Custom Query 3: Semantic Recall - Cold-Start Retrieval

Trace: `S7code/logs/Custom_query_3`

Iterations: 4

Query:

```text
When a fresh agent process starts, how does it avoid beginning from zero on documents that were already ingested?
```

Output:

```text
Done. Agent processes avoid starting from zero by persisting their state to a local `state/` directory. This directory acts as a durable store where facts, preferences, and memory items are saved as JSON files, allowing the agent to load its previous context and resume ongoing objectives across different runs. Additionally, for larger data payloads, the agent uses a content-addressable artifact store under `state/artifacts/`, which keeps raw bytes separate from the primary memory state to maintain efficiency while ensuring that all necessary information remains accessible for future iterations.
```

### Custom Query 4: Agent Architecture

Trace: `S7code/logs/Custom_Query_4`

Iterations: 3

Query:

```text
In the four-role agent design, what does each role own, and what failure does this separation prevent?
```

Output:

```text
The four-role agent design decomposes complex tasks into specialized responsibilities to prevent the performance degradation that occurs when a single LLM call attempts to handle too many concerns simultaneously. By splitting the work, the system avoids common failures such as conflating goals, hallucinating state, or exceeding context limits.
Each role owns a specific, narrow responsibility:
*   **Memory:** Owns the "What is true?" question. It acts as a service for storing and retrieving typed records (facts, preferences, tool outcomes). By performing classification at write-time, it ensures that future reads remain cheap and deterministic.
*   **Perception:** Owns the "What do I want to do, and what is still open?" question. It evaluates the current state, history, and memory hits to maintain goals and determine completion status.
*   **Decision:** Owns the "What is the next move?" question. It is responsible for choosing exactly one action—either a final answer or a specific tool call—based on the current goal.
*   **Action:** Owns the "Do it" responsibility. It is a pure dispatch layer that executes tools without adding "intelligence" or hidden logic, ensuring that the execution remains predictable.
This separation is reinforced by **typed contracts** (typically Pydantic models) at every boundary. These contracts ensure that data flowing between roles is validated, preventing silent failures and providing clear documentation of the system's state. By keeping each role within a manageable complexity envelope, the design ensures that the model remains reliable and the architecture remains auditable.
```

### Custom Query 5: Semantic Recall - Memory Boundaries

Trace: `S7code/logs/Custom_Query_5`

Iterations: 4

Query:

```text
What mechanism keeps yesterday's scratch work from becoming tomorrow's remembered truth, and how should large byte payloads be handled?
```

Output:

```text
To isolate temporary workspace from persistent knowledge and handle large byte payloads effectively, agentic architectures rely on a combination of stateless inference, explicit memory management, and structured data handling.
### Mechanisms for Isolating Temporary Workspace
The primary mechanism for preventing "yesterday's scratch work" from becoming "tomorrow's remembered truth" is the **stateless nature of LLM inference**. Because every API call is independent and the model has no inherent memory of previous requests, the application must explicitly manage context.
*   **Statelessness as Isolation:** The model sees a fresh context window for every request. If you do not explicitly include previous scratch work in the prompt, the model cannot "remember" it.
*   **Durable vs. Transient Memory:** Systems distinguish between these by using a dedicated `state/` directory or a persistent database.
    *   **Transient:** Scratch work generated during an agent loop is kept in the immediate `history` list, which is discarded or reset between distinct tasks or sessions.
    *   **Durable:** Facts that must persist are explicitly extracted (e.g., via a `memory.remember` call) and stored in a persistent, searchable database.
*   **Workspace Cleanup:** To ensure isolation, the `state/` directory is designed to be cleanable between assignment attempts, ensuring that no residual files from previous runs interfere with new tasks.
### Best Practices for Byte Payload Handling
Handling large payloads requires moving away from passing raw, unstructured data directly into the LLM context, which is both expensive and prone to failure.
*   **Use Artifacts and Handles:** Instead of embedding large byte payloads directly into the prompt, use an artifact system. The agent should receive a handle (e.g., an ID or reference) to the payload. The system then retrieves the bytes only when needed, keeping the LLM's context window focused on the task rather than the raw data.
*   **Typed Contracts (Pydantic):** Never pass free-form dictionaries or raw strings between roles. Use Pydantic models to enforce strict schemas on all inputs and outputs. This ensures that even when handling complex data, the structure is validated at every boundary, preventing malformed data from propagating.
*   **Constrained Decoding:** When the model must output structured data (like JSON), use constrained decoding (grammar-constrained generation) to enforce format compliance at the token level. This turns probabilistic output into near-deterministic compliance.
*   **Caching Strategies:** For large, static payloads (like system prompts or reference documents), utilize caching to amortize costs.
    *   **Implicit Caching:** Rely on byte-stable prefixes to allow providers to automatically reuse the KV cache.
    *   **Explicit Caching:** For providers like Gemini or Anthropic, use explicit cache handles to manage the lifecycle of large, frequently reused content, significantly reducing latency and costs.
```

## No-Corpus Comparison

![No-corpus comparison](docs/no-corpus-comparison.png)

The same five custom corpus queries were also tested with the indexed corpus unavailable. In that mode, the agent does not have retrieved paper chunks to ground the response, so the RAG-specific questions cannot be answered reliably. This comparison demonstrates that the successful custom-query answers above depend on the persisted corpus index rather than only on the base model.

## Video

https://youtu.be/-tEAFThdI2E

## Operational Notes

- Do not run tests that clean `S7code/sandbox/` against the real corpus.
- `search_knowledge` results can exceed the artifact threshold; Perception must be able to attach recent history artifacts so Decision can consume them.
- `index_directory` is a bulk ingestion tool, not a fallback for answering corpus questions when the corpus is already indexed.
- Repeated indexing without dedupe can duplicate vector entries.
