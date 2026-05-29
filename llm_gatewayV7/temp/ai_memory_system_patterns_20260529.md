# AI Memory System Patterns

## Overview

- Agent memory is useful only when records are typed, scoped, and retrievable at the right time.
- A durable fact should be different from a temporary scratchpad note.
- A user preference should be stored with source and confidence because preferences can change.
- Tool outcomes should be recorded for traceability but not always embedded for semantic search.
- Embedding every log line can pollute retrieval with operational noise.
- A memory read should combine recency, lexical overlap, vector similarity, and structured filters.
- Run-scoped memory helps the agent coordinate within one task without contaminating future tasks.
- Long-term memory should be harder to write than short-term memory.

## Note 1

- A classifier can decide whether user text is a fact, preference, task instruction, or irrelevant chatter.
- The classifier should have a deterministic fallback when the model is unavailable.
- Memory records should include descriptors that humans can inspect quickly.
- Raw large documents should live in artifacts or files, not directly in memory records.
- Indexed chunks should include source paths and chunk positions.
- For privacy, memory deletion needs to remove both metadata and vector entries or rebuild the index.
- A memory system should avoid returning stale facts without showing timestamps.
- Goal-aware filters can prevent unrelated prior runs from steering the current task.

## Note 2

- Good memory improves continuity, but bad memory creates confident mistakes.
- Debugging memory requires visibility into what was read and why it ranked highly.
- The safest default is to use memory as evidence, not as unquestioned truth.
- A mature memory layer is an API with contracts, not a list of strings appended forever.
- Agent memory is useful only when records are typed, scoped, and retrievable at the right time.
- A durable fact should be different from a temporary scratchpad note.
- A user preference should be stored with source and confidence because preferences can change.
- Tool outcomes should be recorded for traceability but not always embedded for semantic search.

## Note 3

- Embedding every log line can pollute retrieval with operational noise.
- A memory read should combine recency, lexical overlap, vector similarity, and structured filters.
- Run-scoped memory helps the agent coordinate within one task without contaminating future tasks.
- Long-term memory should be harder to write than short-term memory.
- A classifier can decide whether user text is a fact, preference, task instruction, or irrelevant chatter.
- The classifier should have a deterministic fallback when the model is unavailable.
- Memory records should include descriptors that humans can inspect quickly.
- Raw large documents should live in artifacts or files, not directly in memory records.

## Note 4

- Indexed chunks should include source paths and chunk positions.
- For privacy, memory deletion needs to remove both metadata and vector entries or rebuild the index.
- A memory system should avoid returning stale facts without showing timestamps.
- Goal-aware filters can prevent unrelated prior runs from steering the current task.
- Good memory improves continuity, but bad memory creates confident mistakes.
- Debugging memory requires visibility into what was read and why it ranked highly.
- The safest default is to use memory as evidence, not as unquestioned truth.
- A mature memory layer is an API with contracts, not a list of strings appended forever.

## Note 5

- Agent memory is useful only when records are typed, scoped, and retrievable at the right time.
- A durable fact should be different from a temporary scratchpad note.
- A user preference should be stored with source and confidence because preferences can change.
- Tool outcomes should be recorded for traceability but not always embedded for semantic search.
- Embedding every log line can pollute retrieval with operational noise.
- A memory read should combine recency, lexical overlap, vector similarity, and structured filters.
- Run-scoped memory helps the agent coordinate within one task without contaminating future tasks.
- Long-term memory should be harder to write than short-term memory.

## Note 6

- A classifier can decide whether user text is a fact, preference, task instruction, or irrelevant chatter.
- The classifier should have a deterministic fallback when the model is unavailable.
- Memory records should include descriptors that humans can inspect quickly.
- Raw large documents should live in artifacts or files, not directly in memory records.
- Indexed chunks should include source paths and chunk positions.
- For privacy, memory deletion needs to remove both metadata and vector entries or rebuild the index.
- A memory system should avoid returning stale facts without showing timestamps.
- Goal-aware filters can prevent unrelated prior runs from steering the current task.

## Note 7

- Good memory improves continuity, but bad memory creates confident mistakes.
- Debugging memory requires visibility into what was read and why it ranked highly.
- The safest default is to use memory as evidence, not as unquestioned truth.
- A mature memory layer is an API with contracts, not a list of strings appended forever.
- Agent memory is useful only when records are typed, scoped, and retrievable at the right time.
- A durable fact should be different from a temporary scratchpad note.
- A user preference should be stored with source and confidence because preferences can change.
- Tool outcomes should be recorded for traceability but not always embedded for semantic search.
