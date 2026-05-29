---
title: "Embedding Models, FAISS Rebuilds, and Vector Consistency"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-24T12:44:40.474Z"
tags: []
word_count: 3270
---
Detailed Notes: Embedding Models, FAISS Rebuilds, and Vector Consistency
1. Who stores vectors into FAISS?

FAISS does not automatically read documents, create chunks, or generate embeddings.

The component that stores vectors into FAISS is usually called the:

indexing pipeline

or:

ingestion service

Its job is to take documents and prepare them for search.

Typical flow:

Documents
   ↓
read document
   ↓
split into chunks
   ↓
create embeddings for each chunk
   ↓
store vectors in FAISS
   ↓
store chunk text + metadata separately

So the responsible parts are:

Document loader      → reads files
Chunker              → splits text
Embedding model      → converts text to vector
Indexing code        → adds vector to FAISS
Metadata store       → stores chunk text, source, IDs, etc.

Example:

chunk_id = 101

chunk_text =
"FAISS is a library for vector similarity search."

embedding model creates:
[0.12, -0.44, 0.91, ...]

indexing service stores:
101 → [0.12, -0.44, 0.91, ...] in FAISS

database stores:
101 → actual chunk text + metadata

Important distinction:

Indexing time = store vectors into FAISS
Query time    = search vectors from FAISS
2. What is an embedding model?

An embedding model converts text into a numeric vector.

Example:

"What is FAISS?"
        ↓
[0.12, -0.44, 0.91, ...]

This vector represents the text’s meaning in a mathematical space.

The goal is:

similar meaning    → nearby vectors
different meaning  → faraway vectors

Example:

"How does FAISS search vectors?"
"How does vector similarity search work?"

These should have similar embeddings.

But:

"How does FAISS search vectors?"
"What is the capital of France?"

These should be far apart.

In RAG:

text chunk
   ↓
embedding model
   ↓
vector
   ↓
FAISS
   ↓
similarity search

So:

Embedding model = creates vectors
FAISS           = stores/searches vectors
LLM             = reads retrieved text and answers
3. What is Nomic?

You were introduced to:

nomic-embed-text

This is an embedding model commonly used locally through Ollama.

In your setup, Nomic produces:

768-dimensional vectors

That means every text input becomes a list of 768 numbers.

Example:

"FAISS stores embeddings."
        ↓
[0.1, -0.2, 0.5, ... 768 numbers]

Nomic is useful because it is:

open-source friendly
local through Ollama
good for learning RAG
good for small/medium local retrieval
reasonably lightweight
4. Pros of Nomic
4.1 Runs locally

Nomic can run through Ollama, so you do not need to call an external API.

Benefits:

no embedding API cost
better privacy
works offline once model is downloaded
good for learning and experiments

This is especially useful when building local RAG applications.

4.2 Good default for learning FAISS

For a FAISS learning project, Nomic is a strong default because:

it is simple to use
it outputs manageable 768-dimensional vectors
it works locally
it is designed for embeddings
4.3 768 dimensions are manageable

A 768-dimensional vector is not too large.

Memory calculation:

1 vector = 768 numbers
1 float32 number = 4 bytes

768 × 4 = 3,072 bytes

So one vector is about:

3 KB

For 10,000 vectors:

10,000 × 768 × 4
= 30,720,000 bytes
≈ 30 MB

So Nomic-768 is lightweight enough for local FAISS experiments.

4.4 Good for semantic search

Nomic can retrieve chunks even when exact keywords do not match.

Example query:

"How do these papers handle credit assignment?"

Even if the phrase “credit assignment” does not appear in the chunks, a good embedding model may retrieve related chunks about:

backpropagation
reward shaping
reasoning steps
intermediate signals

This is the main value of embeddings over pure keyword search.

5. Cons of Nomic
5.1 You must use it consistently

Once you build a FAISS index using Nomic vectors, you should continue using Nomic for that index.

Bad idea:

first 5,000 chunks  → Nomic-768
next 5,000 chunks   → Gemini-768
same FAISS index

Even if both are 768-dimensional, they are from different embedding spaces.

More on this below.

5.2 Not always best for every domain

Nomic may work well generally, but your corpus may contain:

banking terms
internal project names
JIRA tickets
code snippets
regression logs
tables
legal/financial language
domain-specific acronyms

For those cases, you should test retrieval quality on your actual data.

A model that works well on general benchmarks may not always be best for your internal documents.

5.3 May not be best for multilingual use

Nomic is commonly used for English retrieval.

If your corpus has many languages, you may want a stronger multilingual model such as:

BGE-M3
multilingual E5
Gemini embeddings
Cohere multilingual embeddings
5.4 Prefix handling can matter

Some embedding models expect prefixes.

For Nomic-style retrieval, you may see prefixes like:

search_document: ...
search_query: ...

The idea is:

search_document = this text is a stored document/chunk
search_query    = this text is a user query

This helps the model place queries and documents correctly in the same retrieval space.

6. Other embedding models

There are many embedding models apart from Nomic.

6.1 Open-source / local models

Common local or open-source embedding model families:

Nomic Embed
BGE
E5
mxbai-embed-large
all-MiniLM
BGE

BGE models are popular for retrieval.

Examples:

bge-small-en
bge-base-en
bge-large-en
bge-m3

bge-m3 is useful when you need multilingual retrieval or more advanced retrieval behavior.

E5

E5 models are also strong embedding models.

They often use prefixes like:

query: ...
passage: ...

Example:

query: What is FAISS?

passage: FAISS is a library for similarity search over dense vectors.
mxbai-embed-large

This is another strong open embedding model.

It is useful for high-quality local retrieval, but it may be heavier than smaller models.

all-MiniLM

This is small and fast.

Good for:

demos
lightweight apps
small projects
fast experiments

But it may be weaker than newer/larger embedding models.

6.2 Hosted / paid embedding models

Common hosted embedding providers include:

OpenAI
Google Gemini
Cohere
Voyage AI

These may give strong quality and easy APIs, but they involve:

API calls
cost
network dependency
data/privacy considerations
vendor dependency
7. Why not use any small Ollama/open-source LLM for embeddings?

This was an important question.

You asked:

Why can’t we use any small Ollama/open-source model for embedding?

The answer:

You can use small open-source embedding models, but you should not randomly use a normal chat/generation model as an embedding model.

A normal LLM and an embedding model are trained for different jobs.

7.1 Normal LLM training

A normal LLM is usually trained to predict the next token.

Example:

The capital of France is ___

The model learns to generate:

Paris

So its main job is:

input text → generated output text
7.2 Embedding model training

An embedding model is trained to create useful vector representations.

Its job is:

input text → vector

And the vector should satisfy:

related texts   → close vectors
unrelated texts → far vectors

So the training goal is different.

7.3 A chat model’s hidden vectors are not automatically good embeddings

A generative LLM internally has hidden states, but those are not necessarily optimized for cosine similarity search.

To use a chat model as an embedding model, you would need to decide:

Which token vector should I use?
First token?
Last token?
Mean of all token vectors?
Some pooling method?

Even then, unless the model was trained for embedding/retrieval, the results may be poor.

So:

small LLM that can chat well
≠
good embedding model
7.4 Use embedding models, not random chat models

Good rule:

Use a model specifically trained for embeddings/retrieval.

Good local choices:

nomic-embed-text
bge-small/base/large
e5-small/base/large
mxbai-embed-large
all-minilm

Avoid:

using random Llama/Mistral/Gemma/Phi chat model hidden states as embeddings

unless you know exactly what you are doing and have tested retrieval quality.

8. Contrastive learning

Contrastive learning is the training idea behind many embedding models.

Simple meaning:

Teach the model which texts should be close and which texts should be far.

Example:

Query:
"How does FAISS search similar vectors?"

Positive document:
"FAISS performs nearest-neighbor search over dense embeddings."

Negative document:
"Paris is the capital of France."

The model is trained so that:

query vector close to positive document vector
query vector far from negative document vector
8.1 Positive pairs

A positive pair means two texts should be close.

Example:

Query:
"What is self-attention?"

Relevant chunk:
"Self-attention lets each token attend to other tokens in the sequence."

The model is rewarded if:

similarity(query, relevant_chunk) is high
8.2 Negative pairs

A negative pair means two texts should be far.

Example:

Query:
"What is self-attention?"

Irrelevant chunk:
"Photosynthesis converts light energy into chemical energy."

The model is rewarded if:

similarity(query, irrelevant_chunk) is low
8.3 Easy negatives vs hard negatives
Easy negative

Clearly unrelated:

Query:
"What is cosine similarity?"

Negative:
"How to bake chocolate cake?"

This is easy for the model to separate.

Hard negative

Looks related but does not answer the query:

Query:
"What is cosine similarity?"

Hard negative:
"Euclidean distance measures straight-line distance between points."

This is harder because both are about vector distance.

Hard negatives make embedding models better for real RAG because real document collections often contain many chunks that are related but not exactly the answer.

8.4 Why contrastive learning matters for FAISS

FAISS does not understand language.

FAISS only does:

query vector → nearest stored vectors

The embedding model creates the useful semantic space.

So:

contrastive learning = creates meaningful vector space
FAISS                = searches inside that vector space

If the embedding model is bad:

bad embeddings → bad retrieval → wrong context → bad LLM answer
9. Matryoshka embeddings

Matryoshka support means:

A model can produce a large embedding, but smaller prefixes of that embedding are still useful.

It is named after Russian Matryoshka dolls:

big doll
  contains smaller doll
    contains smaller doll
      contains smaller doll

For embeddings:

3072-dimensional vector
  first 1536 dimensions are useful
    first 768 dimensions are useful
      first 384 dimensions are useful
9.1 Why this is useful

Vector size affects memory and speed.

Formula:

number_of_vectors × dimensions × 4 bytes

For 10,000 vectors:

3072 dims → about 123 MB
1536 dims → about 61 MB
768 dims  → about 30 MB
384 dims  → about 15 MB

So Matryoshka embeddings allow tradeoffs:

larger vector  → better retrieval quality, more memory
smaller vector → cheaper/faster, maybe less accurate
9.2 Important FAISS rule

Even with Matryoshka support, one FAISS index must use one fixed dimension.

So this is valid:

all vectors = 768 dimensions
FAISS index = 768 dimensions

This is invalid:

some vectors = 768 dimensions
some vectors = 3072 dimensions
same FAISS index
10. Cosine similarity

Cosine similarity measures how similar two vectors are by looking at the angle between them.

Simple meaning:

Are these two meaning-arrows pointing in the same direction?

Example:

Text A: "How does FAISS search vectors?"
Text B: "How does vector similarity search work?"

These should have high cosine similarity.

But:

Text C: "What is the capital of France?"

should have low cosine similarity to Text A.

10.1 Range

Cosine similarity usually ranges from:

-1 to +1

Meaning:

+1  → same direction, very similar
 0  → unrelated / orthogonal
-1  → opposite direction

For many text embedding models, scores often appear mostly between 0 and 1.

10.2 Cosine similarity in FAISS

FAISS can use inner product.

If vectors are normalized, then:

inner product = cosine similarity

So a common setup is:

normalize all document vectors
normalize query vector
use FAISS IndexFlatIP

Then FAISS returns highest cosine-style matches.

11. Can you mix Nomic-768 and Gemini-768 in one FAISS index?

You asked:

If I built vectors for 5k documents using Nomic-768, can I keep this and build remaining 5k using Gemini-768?

Answer:

No, not safely.

There are two constraints.

11.1 Constraint 1: same dimension

FAISS requires vectors in one index to have the same dimension.

So if your FAISS index is 768-dimensional:

Nomic-768  → dimension-compatible
Gemini-768 → dimension-compatible

But:

Gemini-3072 → not dimension-compatible with FAISS-768

So yes, your FAISS index must be created at 768 if your vectors are 768.

11.2 Constraint 2: same embedding space

This is the more important point.

Same dimension does not mean same meaning space.

Nomic-768 space  ≠  Gemini-768 space

Think of them as two different maps.

Nomic may place concepts in one coordinate system.

Gemini may place concepts in another coordinate system.

Even if both have 768 coordinates, the coordinates do not mean the same thing.

So this is dangerous:

first 5k vectors → Nomic-768
next 5k vectors  → Gemini-768
same FAISS index

Because FAISS will compare them as if they belong to the same space, but they do not.

11.3 Safe rule

Use:

one FAISS index
=
one embedding model
+
one dimension
+
one normalization method
+
one embedding configuration

Safe options:

Option A:
all 10k vectors with Nomic-768

Option B:
rebuild all 10k vectors with Gemini-768

Option C:
keep two separate indexes:
  one Nomic index
  one Gemini index

If you use two indexes, you should merge results carefully, usually by rank rather than raw scores.

12. Can cosine scores show same topic/category?

You asked:

Can I say two chunks with cosine similarity 0.90 and 0.96 belong to a similar topic, and two chunks with 0.1 and 0.12 belong to similar category?

Answer:

High similarity usually indicates similar meaning. Low similarity to the same query does not mean the chunks are similar to each other.

12.1 Direct chunk-to-chunk comparison

If you directly compare two chunks:

cosine(chunk_A, chunk_B) = 0.90

That usually means they are very similar.

If:

cosine(chunk_A, chunk_B) = 0.96

They may be near-duplicates or strongly about the same thing.

If:

cosine(chunk_A, chunk_B) = 0.10

They are probably unrelated.

12.2 Query-to-chunk comparison

Suppose query is:

"What is FAISS?"

And scores are:

chunk_1 = 0.96
chunk_2 = 0.90
chunk_3 = 0.12
chunk_4 = 0.10

You can say:

chunk_1 and chunk_2 are highly relevant to the query
chunk_3 and chunk_4 are weakly relevant or irrelevant to the query

But you cannot say:

chunk_3 and chunk_4 are in the same category

Why?

Because both may be unrelated to the query in completely different ways.

Example:

chunk_3 = "Paris is the capital of France."
chunk_4 = "Bananas contain potassium."

Both may score low against “What is FAISS?”, but they are not the same category.

12.3 Correct way to check category similarity

To know whether two chunks are similar to each other, compare them directly:

cosine(chunk_3, chunk_4)

Do not infer similarity only because both are far from the same query.

12.4 Rough score interpretation

Assuming:

same embedding model
same dimension
same normalization
cosine similarity

A rough guide:

0.85 – 1.00  → very similar / possibly same topic
0.65 – 0.85  → related
0.40 – 0.65  → somewhat related
0.20 – 0.40  → weak relation
0.00 – 0.20  → likely unrelated

But thresholds are not universal.

You should test with your own corpus.

13. Rebuilding FAISS index

You asked:

For rebuilding, are stored chunks enough or do we need to feed documents again?

Answer:

For rebuilding embeddings, stored chunks are enough. For rebuilding chunking, original documents are needed.

13.1 Rebuilding with same chunks

Suppose you already stored:

chunk_id
chunk_text
source
metadata

Then you can rebuild FAISS without original documents.

Example:

chunk_id: 101
text: "FAISS is a library for similarity search..."
source: "papers/faiss.md"
old_embedding: Nomic-768

To rebuild with Gemini:

1. Read stored chunk text.
2. Embed chunk text using Gemini.
3. Create new FAISS index.
4. Add new Gemini vectors.
5. Save index.faiss and mapping.

Original documents are not needed because the chunk text is already stored.

13.2 Rebuilding with different chunking

If you want to change chunking strategy, you should use original documents again.

Example:

old chunking:
400 words with 80-word overlap

new chunking:
semantic chunking by section/paragraph

Existing chunks are already cut. They may have overlaps and missing structure.

To create better chunks, use original documents again.

So:

To rebuild embeddings → stored chunks are enough.
To rebuild chunks     → original documents are needed.
14. Why storing only vectors is bad for RAG

You asked:

This never happens right? Why would anyone store only vectors without chunks?

In a proper RAG system, storing only vectors is usually a bad design.

For RAG, you need the actual text to send to the LLM.

FAISS returns:

chunk_id or vector position

But the LLM needs:

actual chunk text

So the correct design is:

chunk text + metadata = source of truth
FAISS vectors         = rebuildable search index
14.1 Can text be recovered from vector?

No.

This is important:

text → embedding vector

is mostly one-way.

You cannot reliably do:

embedding vector → original text

A vector is a semantic fingerprint, not a compressed copy of the text.

So if you lose:

original documents
stored chunks

and only keep:

vectors

then you cannot rebuild with another embedding model.

14.2 Why might someone store only vectors?

It can happen in special cases.

Case 1: Non-RAG systems

Recommendation systems may only need IDs and vectors.

Example:

product_id → vector
user_id    → vector

The actual product details may live in another database.

FAISS does not need the text.

Case 2: Text is stored elsewhere

A system might store:

FAISS          → vectors
Postgres       → chunk metadata
Object storage → original documents

FAISS itself has only vectors, but the system still has text elsewhere.

This is fine as long as the mapping is reliable.

Case 3: Privacy/security separation

Some systems may deliberately keep text outside the vector-search service.

Example:

FAISS service stores only vectors
secure document service stores actual text

But the text must still exist somewhere.

Case 4: Bad prototype

A beginner may accidentally do:

embed documents
store vectors
forget to store chunks

Then FAISS can return similar vectors, but the system cannot recover the original text.

For RAG, that is broken.

15. Best practice for your project

Store records like this:

chunk_id
document_id
chunk_index
chunk_text
source_path
metadata
embedding_model
embedding_dimension
created_at
active

FAISS stores:

chunk_id → vector

Database or JSON stores:

chunk_id → actual text + metadata

This makes FAISS disposable.

Meaning:

delete index.faiss
rebuild from stored chunks

No problem.

16. Important source-of-truth rule

Never treat FAISS as the source of truth.

Use this mental model:

documents/chunks database = source of truth
FAISS index               = disposable search index

So:

memory.json / chunks table = important
index.faiss                = rebuildable
index_ids.json             = rebuildable mapping

If you have chunk text and metadata, you can regenerate vectors.

If you only have vectors, you cannot regenerate text.

17. Final consolidated mental model
Indexing
document
   ↓
chunking
   ↓
chunk text
   ↓
embedding 