model
   ↓
vector
   ↓
FAISS
Storage
FAISS:
chunk_id → vector

Database / memory.json:
chunk_id → text + metadata
Query
user question
   ↓
embedding model
   ↓
query vector
   ↓
FAISS search
   ↓
candidate chunk IDs
   ↓
fetch chunk text from DB
   ↓
LLM answers using retrieved chunks
Rebuild
stored chunk text
   ↓
new embedding model
   ↓
new vectors
   ↓
new FAISS index
Safe rule
One FAISS index should use:
one embedding model
one dimension
one normalization method
one embedding configuration
Do not mix
Nomic-768 + Gemini-768 in same FAISS index

Same dimension is not enough.

You need same semantic space.

18. Key takeaways
The indexing pipeline stores vectors into FAISS.
The embedding model creates vectors from text.
FAISS only searches vectors; it does not understand documents.
Nomic is a good local embedding model for learning RAG.
Normal small LLMs are not automatically good embedding models.
Embedding models are trained so related texts are close and unrelated texts are far.
This training idea is called contrastive learning.
Matryoshka embeddings allow smaller prefixes of a larger vector to remain useful.
Cosine similarity measures whether two vectors point in the same direction.
High cosine similarity usually means semantic closeness.
Low similarity to the same query does not mean two chunks are similar to each other.
Do not mix Nomic and Gemini vectors in the same FAISS index, even if both are 768-dimensional.
To rebuild embeddings, stored chunks are enough.
To change chunking, original documents are needed.
FAISS should be treated as a rebuildable index, not the source of truth.
The source of truth should be stored chunk text plus metadata