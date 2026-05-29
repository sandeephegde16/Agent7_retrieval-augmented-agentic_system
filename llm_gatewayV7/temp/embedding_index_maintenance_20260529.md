# Embedding Index Maintenance

## Overview

- An embedding index is a derived data structure and should be treated like a cache with provenance.
- Every vector should map back to a stable source id, chunk id, and text span.
- If a source document changes, old chunks should be retired or versioned before new chunks are added.
- Without deduplication, repeated indexing creates duplicate vectors that distort search results.
- A simple dedupe key can combine source path, chunk hash, chunk size, overlap, and indexer version.
- Chunk hashes are useful because they remain stable even when indexing is retried.
- The metadata store and FAISS index must stay in sync.
- If vector ids and memory records diverge, search results may point to missing records.

## Note 1

- Periodic consistency checks should compare vector id count, memory record count, and source distribution.
- Large corpora should be indexed in batches with progress reporting.
- Embedding calls should be rate-limited and retried with backoff for transient failures.
- A failed batch should not corrupt already committed vectors.
- For local agents, a rebuild command is often simpler than complex migration logic.
- For production systems, incremental indexing saves time but requires stronger metadata discipline.
- Index quality depends on chunking, embedding model, query rewriting, and reranking.
- Maintenance dashboards should show largest sources, newest sources, duplicate rates, and failed documents.

## Note 2

- Deleting a source should remove or tombstone all vectors derived from it.
- Search evaluation should be rerun after major index changes.
- Vector stores are easy to fill and harder to clean, so prevention is cheaper than cleanup.
- The safest indexing pipeline is idempotent: running it twice should not double the corpus.
- An embedding index is a derived data structure and should be treated like a cache with provenance.
- Every vector should map back to a stable source id, chunk id, and text span.
- If a source document changes, old chunks should be retired or versioned before new chunks are added.
- Without deduplication, repeated indexing creates duplicate vectors that distort search results.

## Note 3

- A simple dedupe key can combine source path, chunk hash, chunk size, overlap, and indexer version.
- Chunk hashes are useful because they remain stable even when indexing is retried.
- The metadata store and FAISS index must stay in sync.
- If vector ids and memory records diverge, search results may point to missing records.
- Periodic consistency checks should compare vector id count, memory record count, and source distribution.
- Large corpora should be indexed in batches with progress reporting.
- Embedding calls should be rate-limited and retried with backoff for transient failures.
- A failed batch should not corrupt already committed vectors.

## Note 4

- For local agents, a rebuild command is often simpler than complex migration logic.
- For production systems, incremental indexing saves time but requires stronger metadata discipline.
- Index quality depends on chunking, embedding model, query rewriting, and reranking.
- Maintenance dashboards should show largest sources, newest sources, duplicate rates, and failed documents.
- Deleting a source should remove or tombstone all vectors derived from it.
- Search evaluation should be rerun after major index changes.
- Vector stores are easy to fill and harder to clean, so prevention is cheaper than cleanup.
- The safest indexing pipeline is idempotent: running it twice should not double the corpus.

## Note 5

- An embedding index is a derived data structure and should be treated like a cache with provenance.
- Every vector should map back to a stable source id, chunk id, and text span.
- If a source document changes, old chunks should be retired or versioned before new chunks are added.
- Without deduplication, repeated indexing creates duplicate vectors that distort search results.
- A simple dedupe key can combine source path, chunk hash, chunk size, overlap, and indexer version.
- Chunk hashes are useful because they remain stable even when indexing is retried.
- The metadata store and FAISS index must stay in sync.
- If vector ids and memory records diverge, search results may point to missing records.

## Note 6

- Periodic consistency checks should compare vector id count, memory record count, and source distribution.
- Large corpora should be indexed in batches with progress reporting.
- Embedding calls should be rate-limited and retried with backoff for transient failures.
- A failed batch should not corrupt already committed vectors.
- For local agents, a rebuild command is often simpler than complex migration logic.
- For production systems, incremental indexing saves time but requires stronger metadata discipline.
- Index quality depends on chunking, embedding model, query rewriting, and reranking.
- Maintenance dashboards should show largest sources, newest sources, duplicate rates, and failed documents.

## Note 7

- Deleting a source should remove or tombstone all vectors derived from it.
- Search evaluation should be rerun after major index changes.
- Vector stores are easy to fill and harder to clean, so prevention is cheaper than cleanup.
- The safest indexing pipeline is idempotent: running it twice should not double the corpus.
- An embedding index is a derived data structure and should be treated like a cache with provenance.
- Every vector should map back to a stable source id, chunk id, and text span.
- If a source document changes, old chunks should be retired or versioned before new chunks are added.
