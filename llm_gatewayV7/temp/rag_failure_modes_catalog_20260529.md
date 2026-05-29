# RAG Failure Modes Catalog

## Overview

- Retrieval augmented generation fails in predictable ways that can be cataloged and tested.
- The first failure mode is missing source coverage: the answer is absent from the corpus.
- The second is chunk fragmentation: the answer is split across chunks that are never retrieved together.
- The third is lexical mismatch: the query and document use different wording for the same concept.
- The fourth is stale retrieval: older documents outrank newer corrected documents.
- The fifth is authority confusion: informal notes outrank canonical documentation.
- The sixth is distractor dominance: similar but wrong chunks receive high similarity scores.
- The seventh is synthesis overreach: the model adds plausible details beyond retrieved text.

## Note 1

- The eighth is refusal to answer despite adequate evidence.
- The ninth is citation drift: the answer is right but citations point to unrelated chunks.
- The tenth is partial answer: one clause is answered while another is ignored.
- Mitigations include better chunking, metadata filters, reranking, query rewriting, and answer validation.
- Freshness-sensitive queries should prefer documents with newer timestamps when relevance is similar.
- Canonical sources should carry metadata that helps ranking and final citation selection.
- A negative corpus can test whether the system admits missing information.
- Multi-hop questions should verify that all required sources are present before final synthesis.

## Note 2

- Evaluation logs should label the pipeline stage where the failure occurred.
- Fixes should be measured on held-out questions to avoid overfitting to a single example.
- RAG systems improve fastest when failures become named categories instead of vague bad answers.
- The catalog should evolve as production users discover new edge cases.
- Retrieval augmented generation fails in predictable ways that can be cataloged and tested.
- The first failure mode is missing source coverage: the answer is absent from the corpus.
- The second is chunk fragmentation: the answer is split across chunks that are never retrieved together.
- The third is lexical mismatch: the query and document use different wording for the same concept.

## Note 3

- The fourth is stale retrieval: older documents outrank newer corrected documents.
- The fifth is authority confusion: informal notes outrank canonical documentation.
- The sixth is distractor dominance: similar but wrong chunks receive high similarity scores.
- The seventh is synthesis overreach: the model adds plausible details beyond retrieved text.
- The eighth is refusal to answer despite adequate evidence.
- The ninth is citation drift: the answer is right but citations point to unrelated chunks.
- The tenth is partial answer: one clause is answered while another is ignored.
- Mitigations include better chunking, metadata filters, reranking, query rewriting, and answer validation.

## Note 4

- Freshness-sensitive queries should prefer documents with newer timestamps when relevance is similar.
- Canonical sources should carry metadata that helps ranking and final citation selection.
- A negative corpus can test whether the system admits missing information.
- Multi-hop questions should verify that all required sources are present before final synthesis.
- Evaluation logs should label the pipeline stage where the failure occurred.
- Fixes should be measured on held-out questions to avoid overfitting to a single example.
- RAG systems improve fastest when failures become named categories instead of vague bad answers.
- The catalog should evolve as production users discover new edge cases.

## Note 5

- Retrieval augmented generation fails in predictable ways that can be cataloged and tested.
- The first failure mode is missing source coverage: the answer is absent from the corpus.
- The second is chunk fragmentation: the answer is split across chunks that are never retrieved together.
- The third is lexical mismatch: the query and document use different wording for the same concept.
- The fourth is stale retrieval: older documents outrank newer corrected documents.
- The fifth is authority confusion: informal notes outrank canonical documentation.
- The sixth is distractor dominance: similar but wrong chunks receive high similarity scores.
- The seventh is synthesis overreach: the model adds plausible details beyond retrieved text.

## Note 6

- The eighth is refusal to answer despite adequate evidence.
- The ninth is citation drift: the answer is right but citations point to unrelated chunks.
- The tenth is partial answer: one clause is answered while another is ignored.
- Mitigations include better chunking, metadata filters, reranking, query rewriting, and answer validation.
- Freshness-sensitive queries should prefer documents with newer timestamps when relevance is similar.
- Canonical sources should carry metadata that helps ranking and final citation selection.
- A negative corpus can test whether the system admits missing information.
- Multi-hop questions should verify that all required sources are present before final synthesis.

## Note 7

- Evaluation logs should label the pipeline stage where the failure occurred.
- Fixes should be measured on held-out questions to avoid overfitting to a single example.
- RAG systems improve fastest when failures become named categories instead of vague bad answers.
- The catalog should evolve as production users discover new edge cases.
- Retrieval augmented generation fails in predictable ways that can be cataloged and tested.
