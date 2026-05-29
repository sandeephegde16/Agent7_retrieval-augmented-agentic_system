# Small Language Model Deployment

## Overview

- Small language models are useful when latency, privacy, and cost matter more than broad world knowledge.
- They perform best when the task is constrained and the prompt format is stable.
- A small model can classify intents, route tools, extract fields, and rewrite queries if examples are clear.
- Retrieval can compensate for limited parametric knowledge by supplying current context.
- Quantization reduces memory use but may change behavior on edge cases.
- CPU inference is viable for short prompts but long contexts usually need acceleration.
- Batching improves throughput but can increase tail latency for interactive systems.
- A deployment should measure first-token latency, tokens per second, memory footprint, and error rate.

## Note 1

- Model choice should be based on task evaluation, not benchmark reputation alone.
- Fallback routing to a larger model is useful for rare difficult cases.
- Prompt compression matters more for small models because every token competes with task context.
- Fine-tuning can help when the desired output format is repetitive and well labeled.
- Distillation can transfer behavior from a larger model but still needs validation.
- Safety filters should be tested separately because smaller models may follow adversarial instructions too literally.
- Observability should include prompts, outputs, latency, and routing decisions with sensitive data redacted.
- A small model service should expose health checks and model metadata.

## Note 2

- Autoscaling is harder for GPU-backed services because cold starts can be expensive.
- Local deployments benefit from deterministic resource limits and explicit timeouts.
- The strongest use case is not replacing frontier models everywhere but moving routine work closer to the application.
- A hybrid stack can use small models for cheap loops and larger models for final synthesis.
- Small language models are useful when latency, privacy, and cost matter more than broad world knowledge.
- They perform best when the task is constrained and the prompt format is stable.
- A small model can classify intents, route tools, extract fields, and rewrite queries if examples are clear.
- Retrieval can compensate for limited parametric knowledge by supplying current context.

## Note 3

- Quantization reduces memory use but may change behavior on edge cases.
- CPU inference is viable for short prompts but long contexts usually need acceleration.
- Batching improves throughput but can increase tail latency for interactive systems.
- A deployment should measure first-token latency, tokens per second, memory footprint, and error rate.
- Model choice should be based on task evaluation, not benchmark reputation alone.
- Fallback routing to a larger model is useful for rare difficult cases.
- Prompt compression matters more for small models because every token competes with task context.
- Fine-tuning can help when the desired output format is repetitive and well labeled.

## Note 4

- Distillation can transfer behavior from a larger model but still needs validation.
- Safety filters should be tested separately because smaller models may follow adversarial instructions too literally.
- Observability should include prompts, outputs, latency, and routing decisions with sensitive data redacted.
- A small model service should expose health checks and model metadata.
- Autoscaling is harder for GPU-backed services because cold starts can be expensive.
- Local deployments benefit from deterministic resource limits and explicit timeouts.
- The strongest use case is not replacing frontier models everywhere but moving routine work closer to the application.
- A hybrid stack can use small models for cheap loops and larger models for final synthesis.

## Note 5

- Small language models are useful when latency, privacy, and cost matter more than broad world knowledge.
- They perform best when the task is constrained and the prompt format is stable.
- A small model can classify intents, route tools, extract fields, and rewrite queries if examples are clear.
- Retrieval can compensate for limited parametric knowledge by supplying current context.
- Quantization reduces memory use but may change behavior on edge cases.
- CPU inference is viable for short prompts but long contexts usually need acceleration.
- Batching improves throughput but can increase tail latency for interactive systems.
- A deployment should measure first-token latency, tokens per second, memory footprint, and error rate.

## Note 6

- Model choice should be based on task evaluation, not benchmark reputation alone.
- Fallback routing to a larger model is useful for rare difficult cases.
- Prompt compression matters more for small models because every token competes with task context.
- Fine-tuning can help when the desired output format is repetitive and well labeled.
- Distillation can transfer behavior from a larger model but still needs validation.
- Safety filters should be tested separately because smaller models may follow adversarial instructions too literally.
- Observability should include prompts, outputs, latency, and routing decisions with sensitive data redacted.
- A small model service should expose health checks and model metadata.

## Note 7

- Autoscaling is harder for GPU-backed services because cold starts can be expensive.
- Local deployments benefit from deterministic resource limits and explicit timeouts.
- The strongest use case is not replacing frontier models everywhere but moving routine work closer to the application.
- A hybrid stack can use small models for cheap loops and larger models for final synthesis.
