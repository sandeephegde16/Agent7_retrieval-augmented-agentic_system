# Retrieval Evaluation Playbook

## Overview

- A retrieval system should be evaluated as a product surface, not only as a vector search benchmark.
- The first useful split is between recall failures, ranking failures, grounding failures, and answer synthesis failures.
- Recall failures happen when the right source document never appears in the candidate set.
- Ranking failures happen when a relevant document appears but is buried below distractors.
- Grounding failures happen when the answer ignores retrieved evidence or adds claims unsupported by it.
- Answer synthesis failures happen when the right facts are present but the final response is incomplete or confusing.
- A good evaluation set includes short factual questions, multi-hop questions, negative questions, and freshness-sensitive questions.
- Each test case should name the expected source, the required facts, and the acceptable answer boundary.

## Note 1

- Exact-match metrics are useful for narrow facts but weak for explanations.
- For long answers, judge against a checklist of required claims and forbidden hallucinations.
- Log the retrieved document ids, chunk ids, scores, and final cited snippets for every evaluation run.
- Track regressions by query family so that improvements in one area do not hide failures in another.
- Human review is still needed for ambiguous answers, but structured rubrics make review faster and more consistent.
- The most actionable metric is often not one number but a table showing where the pipeline failed.
- When tuning chunk size, measure both source recall and answer quality because larger chunks may help context while hurting ranking.
- When tuning embedding models, keep the corpus, chunker, and judge constant.

## Note 2

- When tuning rerankers, measure latency and cost alongside accuracy.
- An evaluation run should be reproducible from a snapshot of corpus, queries, prompts, and model versions.
- Production traces should feed the evaluation set after removing private data and near-duplicate questions.
- The best retrieval evaluation loop ends with concrete bug labels that engineers can fix.
- A retrieval system should be evaluated as a product surface, not only as a vector search benchmark.
- The first useful split is between recall failures, ranking failures, grounding failures, and answer synthesis failures.
- Recall failures happen when the right source document never appears in the candidate set.
- Ranking failures happen when a relevant document appears but is buried below distractors.

## Note 3

- Grounding failures happen when the answer ignores retrieved evidence or adds claims unsupported by it.
- Answer synthesis failures happen when the right facts are present but the final response is incomplete or confusing.
- A good evaluation set includes short factual questions, multi-hop questions, negative questions, and freshness-sensitive questions.
- Each test case should name the expected source, the required facts, and the acceptable answer boundary.
- Exact-match metrics are useful for narrow facts but weak for explanations.
- For long answers, judge against a checklist of required claims and forbidden hallucinations.
- Log the retrieved document ids, chunk ids, scores, and final cited snippets for every evaluation run.
- Track regressions by query family so that improvements in one area do not hide failures in another.

## Note 4

- Human review is still needed for ambiguous answers, but structured rubrics make review faster and more consistent.
- The most actionable metric is often not one number but a table showing where the pipeline failed.
- When tuning chunk size, measure both source recall and answer quality because larger chunks may help context while hurting ranking.
- When tuning embedding models, keep the corpus, chunker, and judge constant.
- When tuning rerankers, measure latency and cost alongside accuracy.
- An evaluation run should be reproducible from a snapshot of corpus, queries, prompts, and model versions.
- Production traces should feed the evaluation set after removing private data and near-duplicate questions.
- The best retrieval evaluation loop ends with concrete bug labels that engineers can fix.

## Note 5

- A retrieval system should be evaluated as a product surface, not only as a vector search benchmark.
- The first useful split is between recall failures, ranking failures, grounding failures, and answer synthesis failures.
- Recall failures happen when the right source document never appears in the candidate set.
- Ranking failures happen when a relevant document appears but is buried below distractors.
- Grounding failures happen when the answer ignores retrieved evidence or adds claims unsupported by it.
- Answer synthesis failures happen when the right facts are present but the final response is incomplete or confusing.
- A good evaluation set includes short factual questions, multi-hop questions, negative questions, and freshness-sensitive questions.
- Each test case should name the expected source, the required facts, and the acceptable answer boundary.

## Note 6

- Exact-match metrics are useful for narrow facts but weak for explanations.
- For long answers, judge against a checklist of required claims and forbidden hallucinations.
- Log the retrieved document ids, chunk ids, scores, and final cited snippets for every evaluation run.
- Track regressions by query family so that improvements in one area do not hide failures in another.
- Human review is still needed for ambiguous answers, but structured rubrics make review faster and more consistent.
- The most actionable metric is often not one number but a table showing where the pipeline failed.
