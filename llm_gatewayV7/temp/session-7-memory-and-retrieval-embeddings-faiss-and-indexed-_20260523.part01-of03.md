---
title: "Session 7 - Memory and Retrieval: Embeddings, FAISS, and Indexed Knowledge"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmpgp92wy0e5608pc9q9bgf1k/lesson"
brain: "AI"
source_type: "article"
captured_at: "2026-05-23T12:56:56.161Z"
tags: []
word_count: 7854
images: 1
---
## **Session 7 - Memory and Retrieval: Embeddings, FAISS, and Indexed Knowledge**

Session 6 left us with a four-role agent that read its memory by keyword overlap/search. **Session 7** adds vector retrieval underneath that interface. The architecture from Session 6 is preserved without revision. `MemoryItem` gains one optional field. The Memory service learns one new code path. Two new MCP tools added for **document ingestion** (New in V3) and **vector search** to the model. The gateway gains one endpoint. Those are the only changes!

The changes is modest. Session 6 was already a heavy lift. Session 7 is a one-step extension that turns the same agent into a retrieval-aware one. *Hybrid retrieval with reciprocal rank fusion, cross-encoder reranking, semantic chunking, and graph-aware retrieval all wait for later sessions where they can each receive proper treatment.* What is added here is the smallest amount of vector science that justifies a real RAG demonstration and exposes us to FAISS as the canonical vector index.

The session also documents a small but consequential moment of architectural drift and the correction that followed (intentially to replicate how things would surface if you were in production, this is taken from V1/V2/V3 actual code devleopment experience). The first implementation of the new tools (would) accidentally moved tool-selection responsibility from Decision into Perception. The eight (four new added for S7) queries passed; but the role boundary was breached. The discovery (as you'd later in your journey), the diagnostic discipline that surfaced it (how to find it), and the diff that restored the boundary are part of the session's substance (sticking to the primciple of *separation of concerns*). They illustrate a class of bug that this course (and your production cycles) will see again, and a habit of inquiry that prevents it.

## Where the course stands

By the end of Session 6 the agent had **four named roles** communicating through Pydantic contracts. Memory was a typed service with keyword search. Perception ran every iteration and maintained the goal list. Decision chose between answering and dispatching one MCP tool call. Action ran the dispatch. An artifact store sat alongside Memory for raw byte payloads (actually saved for later-use/bedugging/cache in the code, against me telling you that its not long term, and its actually not. In production you'll delete is sooner). The whole system was wired to the LLM gateway introduced in Session 5.

The four target queries in that session allowed for artifact attachment, multi-goal decomposition with memory carryover, durable preferences across runs, and multi-source synthesis. The queries worked because the agent could see, plan, dispatch, and remember. They did not require any deeper retrieval than keyword search/overlap.

Session 7's queries require more. Indexing a corpus of research papers and answering questions whose surface tokens do not appear in any single chunk is the workload that justifies an embedding model and a vector index. The agent that ran the Session 6 queries cannot answer "How do these papers handle the credit assignment problem?" against a corpus that talks about backpropagation through reasoning steps and reward shaping. The phrase "credit assignment" appears in none of the chunks. Keyword search returns nothing. Vector retrieval, given an embedding of the query and embeddings of the chunks, surfaces relevant material from four out of five documents in the indexed corpus. That demonstration is the architectural upgrade for Session 7.

## What this session adds

Four changes. Each is local. None requires modifying the agent loop or the Pydantic contracts developed in Session 6.

The first change is to the gateway. A new endpoint, `POST /v1/embed`, accepts a piece of text and returns a 768-dimensional vector. The default provider is Ollama with the `nomic-embed-text` model. A fallback provider is configured via environment variables; the current deployment uses Gemini's `gemini-embedding-001` with `outputDimensionality=768` so the fallback vector lives in the same space as the default. The endpoint exposes nothing about the agent's prompts to the embedding model; it is a deterministic function from text to vector.

The second change is to the `MemoryItem` schema. One optional field, `embedding: list[float] | None`, is added. Memory writes for items of kind `fact`, `preference`, and `tool_outcome` compute an embedding at insert time and store it on the item. Scratchpad items skip embedding.

The third change is to the Memory service. Reads first run a vector search through FAISS over the items that carry embeddings. When the vector path returns at least one hit, the read returns those items. When the vector path returns nothing, the read falls back to the keyword overlap from Session 6. The vector path dominates in practice once any embeddings exist on disk. The keyword fallback exists for cold-start runs and for partial-availability cases where the gateway's embed endpoint is unreachable.

The fourth change is to the MCP server. Two new tools, `index_document(path)` and `search_knowledge(query, k)`, expose the same machinery to the model. The first tool reads a sandbox file or an artifact, chunks it with a sliding window, embeds each chunk, and writes the chunks into Memory as `fact` items. The second tool runs the Memory read path explicitly when Decision wants to query the indexed corpus without waiting for the implicit retrieval inside Perception's input.

The full set of changes is around two hundred lines of code across five files. Schemas, contracts, and the agent loop are unchanged. Session 6's eight failure-mode safety nets remain in place. Students who built a working Session 6 agent can land Session 7 without rewriting any role.

## **RAG**

![RAG](images/ragdiagram-ezgif.com-resize-90918383.gif)

## Embeddings as a vector

An embedding is a fixed-length numerical vector that represents the meaning of a piece of text. The vector is produced by a neural network trained to put semantically similar texts close together in vector space and dissimilar texts far apart. The geometry of the space carries the semantic structure. Two paragraphs about photosynthesis sit near each other; a paragraph about photosynthesis and a paragraph about cricket sit far apart. The distance metric most commonly used for text embeddings is cosine similarity, which measures the angle between two vectors and ignores their magnitudes.

The model used in this session is `nomic-embed-text`, run locally through Ollama. The model produces a 768-dimensional vector for each input. The dimensionality is the same for every input, regardless of text length. A one-word query and a thousand-word document both come back as 768 floats. The vector is not interpretable position by position; the 412th element has no semantic name. The space is interpretable only relationally, through distances and angles.

A small similarity matrix illustrates the geometry. Given four sentences, the model produces four vectors. The cosine similarity between two vectors is a number in the interval from negative one to positive one, where one is identical, zero is orthogonal, and negative one is opposite.

```
                                                cosine similarity
"How does AlphaFold work?"
  vs "How do proteins fold?"                          0.78
  vs "What is the capital of France?"                 0.18
  vs "Explain how neural networks learn."             0.42

"How do proteins fold?"
  vs "What is the capital of France?"                 0.15
  vs "Explain how neural networks learn."             0.39
```

The values above are illustrative; running the same comparison with `embeddings_compare_ollama.py` from the Session 7 reference code on a particular Ollama install produces numbers within a few percentage points. The structure holds. Questions about protein folding and AlphaFold cluster. Questions about neural networks sit at moderate distance from both. The unrelated capital-of-France query sits far from everything.

Embeddings come in two families. The model used here is a dense embedding model: every position in the output vector carries a real number, and the vector has no zeros. Sparse embedding models produce vectors of higher dimension where most positions are zero and the non-zero positions correspond to specific tokens or learned features.

## Dense Embedding vs Sparse Embedding

Feature

Dense Embedding

Sparse Embedding

Captures meaning

Strong

Weak

Captures exact words

Medium/Weak

Strong

Vector size

Small fixed size

Very large

Mostly zeros

No

Yes

Good for RAG

Yes

Yes, as hybrid

Handles synonyms

Good

Poor

Handles codes/IDs

Weak

Strong

Example system

FAISS, Milvus dense vectors

BM25, Elasticsearch

## BM25 or *Best Matching function number 25*

BM25 is the most familiar sparse representation; SPLADE and similar learned-sparse models are recent additions. Dense embeddings excel at semantic similarity and synonymy. Sparse embeddings excel at exact-token recall and at queries that hinge on a rare keyword. Production retrieval systems often combine the two through a fusion algorithm such as Reciprocal Rank Fusion, in which each retriever returns a ranked list and the fused score for a document is the sum across retrievers of one over `k` plus the rank. The constant `k` is small, commonly sixty. Documents that rank highly in either retriever rise in the fused list.

## Dense Embedding vs BM25

Feature

BM25

Dense Embedding

Search type

Keyword / lexical

Semantic

Understands synonyms

Weak

Strong

Handles exact terms

Strong

Medium/weak

Handles codes and IDs

Strong

Weak

Needs training

No

Usually yes/pretrained

Good for technical docs

Very good

Good but risky alone

## In RAG, best answer: use hybrid retrieval

For serious RAG, use both:

```
Dense retrieval + Sparse retrieval + Reranker
```

Architecture:

```
User Query
   ↓
Dense Search: finds semantic matches
Sparse Search: finds keyword/exact matches
   ↓
Merge results
   ↓
Reranker
   ↓
Top chunks sent to LLM
```

Example:

```
Query:
"What does ASTM B117 say about salt spray corrosion?"

Dense search may retrieve:
"marine corrosion testing procedures"

Sparse search retrieves:
"ASTM B117 salt spray test specification"

Hybrid retrieval gives both.
```

## Practical rule

Use **dense embeddings** when your query is conceptual:

```
"Why do solar supports corrode near the sea?"
```

Use **sparse embeddings** when your query has exact terms:

```
"ASTM B117 HDG Z275 FRP 6061-T6"
```

Use **hybrid** for production RAG.

Session 7 uses dense embeddings only. The vocabulary above is provided so you can read papers and production systems that combine the two paths. The implementation of hybrid retrieval, with both a dense index and a sparse index and a fusion step, waits for a later session.

## **FAISS**

FAISS is the library this course uses for vector indexing. The name expands to Facebook AI Similarity Search. The library is a C++ implementation with a Python binding that handles dense vectors at a scale this course will not approach for several sessions. For Session 7 the relevant subset is small.

A FAISS index is an in-memory data structure that stores vectors and supports nearest-neighbor search. The index is constructed for a fixed dimension. Adding a vector of a different dimension to an existing index raises an error. The session pins the embedding model precisely so that this never happens silently.

The simplest index type is `IndexFlatL2`, which stores vectors in their natural form and computes the Euclidean distance between the query and every stored vector at search time. Search is exact but scales linearly in the size of the index. The session uses a close relative, `IndexFlatIP`, which computes the inner product rather than the Euclidean distance. When the vectors stored in the index and the query vectors are both L2-normalized, the inner product equals the cosine similarity exactly. The session normalizes every vector at insertion and at query time so that cosine similarity is what FAISS actually returns.

A canonical interaction with the index has four steps. The index is constructed with a known dimension. Vectors are added by calling `add` with a two-dimensional numpy array. A query vector is passed to `search` along with a value of `k`. The library returns the top `k` vectors ranked by similarity, along with their similarity scores. FAISS stores vectors by their order of insertion. The integer position returned by `search` is the position at which the vector was added. The application is responsible for maintaining a parallel mapping from the integer position back to whatever identifier the application uses. In the Session 7 implementation, the mapping is a `list[str]` of `MemoryItem.id` values; the parallel list is serialized to disk alongside the index file.

add(vec)

ids.append(item\_id)

search(qvec, k)

via parallel list

application

IndexFlatIP

list\[str\]

scores, positions

resolve positions -> ids

Persistence is two file-system writes. `faiss.write_index(index, path)` saves the binary index to disk. The parallel list of identifiers is saved as JSON. Reading the pair back on startup is one call to `faiss.read_index` and one `json.loads`. The session keeps these two files under `state/index.faiss` and `state/index_ids.json`. They are read at every Memory invocation. The reload cost is modest at the scale this session reaches; rebuilding the index entirely from `memory.json` on cold start takes under one second for the five-paper corpus.

FAISS is a similarity index. There is no query language, no metadata filter at the FAISS layer, no transaction model; FAISS is responsible for finding nearest neighbours in vector space and for nothing else. Filtering by metadata happens in Python after FAISS returns its `k` candidates. For workloads larger than a single student's laptop, the session does not change. FAISS supports compressed indices, sharded indices, GPU indices, and several approximate-nearest-neighbor algorithms; none of those are required here.

## FAISS SELF LEARNING NOTES

Talk to ChatGPT/Gemini/Claude etc about FAISS and learn more about the below section

**FAISS** stands for:

```
Facebook AI Similarity Search
```

It is a library for doing **fast vector similarity search**.

In RAG, FAISS is commonly used to store and search **dense embeddings**.

## Simple meaning

Suppose you convert text into embeddings:

```
"FRP support for solar panels" 
→ [0.12, -0.44, 0.09, ...]
```

```
"corrosion resistant mounting structure"
→ [0.10, -0.41, 0.13, ...]
```

FAISS helps you quickly find:

> “Which stored vectors are closest to this query vector?”

So when a user asks:

```
"What material should I use for solar panel supports in salty areas?"
```

You embed the query, then FAISS searches the stored document embeddings and returns the closest chunks.

## Where FAISS fits in RAG

Typical RAG pipeline:

```
Documents
   ↓
Split into chunks
   ↓
Create embeddings
   ↓
Store embeddings in FAISS
   ↓

User query
   ↓
Create query embedding
   ↓
Search FAISS
   ↓
Retrieve top matching chunks
   ↓
Send chunks to LLM
   ↓
Final answer
```

FAISS is the **vector search engine** part.

## What FAISS stores

FAISS stores vectors like this:

```
chunk_1 → [0.21, -0.11, 0.87, ...]
chunk_2 → [0.05,  0.72, -0.31, ...]
chunk_3 → [-0.44, 0.18, 0.09, ...]
```

But usually you separately keep metadata:

```
chunk_id
document_name
page_number
original_text
source_url
```

FAISS itself mainly handles the vector search. Your application usually maps the returned vector IDs back to text chunks.

## What FAISS is good at

FAISS is good when you have many vectors:

```
10,000 chunks
1 million chunks
100 million chunks
```

Instead of comparing the query vector with every stored vector slowly, FAISS uses optimized indexing methods.

## Similarity search

FAISS can search using metrics like:

### 1\. L2 distance

Measures geometric distance:

```
smaller distance = more similar
```

### 2\. Inner product

Often used for cosine-style similarity if vectors are normalized:

```
larger score = more similar
```

### 3\. Cosine similarity

Usually done by normalizing vectors first, then using inner product.

```
faiss.normalize_L2(embeddings)
faiss.normalize_L2(query)
```

## Common FAISS index types

### 1\. `IndexFlatL2`

Exact search.

```
Slow for huge data, but accurate.
```

Good for small/medium datasets.

```
index = faiss.IndexFlatL2(dimension)
```

### 2\. `IndexFlatIP`

Exact inner-product search.

Often used with normalized embeddings.

```
index = faiss.IndexFlatIP(dimension)
```

### 3\. `IndexIVFFlat`

Approximate search using clusters.

```
Faster, but needs training.
```

Good for larger datasets.

### 4\. `IndexHNSWFlat`

Graph-based approximate search.

```
Very fast search, strong recall.
```

### 5\. `IndexIVFPQ`

Compressed approximate search.

```
Useful when you have massive vector collections and memory pressure.
```

## FAISS vs BM25

Feature

FAISS

BM25

Retrieval type

Dense vector search

Sparse keyword search

Captures semantic meaning

Strong

Weak

Captures exact words

Medium/weak

Strong

Needs embeddings

Yes

No

Good for synonyms

Yes

No

Good for codes/IDs

Risky

Strong

Example query

“salt damage near sea”

“ASTM B117 Z275 HDG”

For production RAG, use both:

```
FAISS dense search + BM25 sparse search + reranker
```

## Minimal FAISS example

```
import faiss
import numpy as np

# Suppose each embedding has 384 dimensions
dimension = 384

# Create sample document embeddings
embeddings = np.random.random((1000, dimension)).astype("float32")

# Create FAISS index
index = faiss.IndexFlatL2(dimension)

# Add vectors to index
index.add(embeddings)

# Create query embedding
query = np.random.random((1, dimension)).astype("float32")

# Search top 5 nearest vectors
distances, ids = index.search(query, 5)

print(ids)
print(distances)
```

Output:

```
ids       → IDs of closest chunks
distances → similarity/distance scores
```

Then your app uses those IDs to fetch the original text chunks.

## Practical mental model

Think of FAISS as:

```
A database index for embeddings
```

Not a full database.

It does not automatically understand documents, pages, metadata, citations, permissions, or chunking. It just helps you do fast nearest-neighbor search over vectors.

For RAG, FAISS is usually one component inside a larger retrieval system.

## **Chunking for retrieval**

An embedding model produces one vector per input. A book and a one-line definition both come back as 768 floats. The longer the input, the more semantic content gets averaged into the single vector, and the less precise retrieval becomes. The standard remedy is chunking. The document is split into shorter passages and each passage is embedded separately. Retrieval returns a chunk rather than a whole document.

The chunker in `index_document` uses a sliding window over words. The default chunk size is 400 words with an 80-word overlap. The overlap matters because semantic units rarely align with arbitrary word counts. A sentence that explains the key idea of a section may begin near the end of one chunk and continue into the next. Overlap ensures that the explanation is preserved intact in at least one chunk.

The default values are conservative and heuristic. Smaller chunks improve precision; larger chunks preserve context. The right value depends on the corpus and the queries. For research papers in 