# LLM Gateway Routing Notes

## Overview

- An LLM gateway centralizes model selection, authentication, retries, and observability.
- Routing should consider task type, context size, latency budget, cost, and required output format.
- A perception call may need reliability on JSON structure more than creative reasoning.
- A decision call may need tool-call accuracy and strong instruction following.
- A synthesis call over large artifacts may need a long-context model.
- Embedding endpoints should be separate from chat endpoints because their scaling patterns differ.
- The gateway should expose model metadata so clients can make informed routing choices.
- Automatic routing is helpful, but callers should be able to pin a provider for special cases.

## Note 1

- Fallbacks should preserve semantics; a fallback model must support the same response format or tool API.
- Timeouts should be tuned per route rather than shared globally.
- Logs should include route name, selected provider, latency, token counts, and error class.
- Sensitive prompts should be redacted or sampled carefully in logs.
- A gateway can cache stable system prompts when providers support it.
- Rate limits should be surfaced as structured errors so agents can back off or answer honestly.
- Health checks should test both basic availability and provider-specific dependencies.
- Cost controls can include monthly caps, per-user quotas, and max-token ceilings.

## Note 2

- Evaluation traffic should be marked so it does not pollute production analytics.
- A routing change is a behavior change and should be tested against representative tasks.
- The gateway becomes part of the agent architecture, so its contracts must be versioned.
- Good routing makes the application feel consistent even when underlying models change.
- An LLM gateway centralizes model selection, authentication, retries, and observability.
- Routing should consider task type, context size, latency budget, cost, and required output format.
- A perception call may need reliability on JSON structure more than creative reasoning.
- A decision call may need tool-call accuracy and strong instruction following.

## Note 3

- A synthesis call over large artifacts may need a long-context model.
- Embedding endpoints should be separate from chat endpoints because their scaling patterns differ.
- The gateway should expose model metadata so clients can make informed routing choices.
- Automatic routing is helpful, but callers should be able to pin a provider for special cases.
- Fallbacks should preserve semantics; a fallback model must support the same response format or tool API.
- Timeouts should be tuned per route rather than shared globally.
- Logs should include route name, selected provider, latency, token counts, and error class.
- Sensitive prompts should be redacted or sampled carefully in logs.

## Note 4

- A gateway can cache stable system prompts when providers support it.
- Rate limits should be surfaced as structured errors so agents can back off or answer honestly.
- Health checks should test both basic availability and provider-specific dependencies.
- Cost controls can include monthly caps, per-user quotas, and max-token ceilings.
- Evaluation traffic should be marked so it does not pollute production analytics.
- A routing change is a behavior change and should be tested against representative tasks.
- The gateway becomes part of the agent architecture, so its contracts must be versioned.
- Good routing makes the application feel consistent even when underlying models change.

## Note 5

- An LLM gateway centralizes model selection, authentication, retries, and observability.
- Routing should consider task type, context size, latency budget, cost, and required output format.
- A perception call may need reliability on JSON structure more than creative reasoning.
- A decision call may need tool-call accuracy and strong instruction following.
- A synthesis call over large artifacts may need a long-context model.
- Embedding endpoints should be separate from chat endpoints because their scaling patterns differ.
- The gateway should expose model metadata so clients can make informed routing choices.
- Automatic routing is helpful, but callers should be able to pin a provider for special cases.

## Note 6

- Fallbacks should preserve semantics; a fallback model must support the same response format or tool API.
- Timeouts should be tuned per route rather than shared globally.
- Logs should include route name, selected provider, latency, token counts, and error class.
- Sensitive prompts should be redacted or sampled carefully in logs.
- A gateway can cache stable system prompts when providers support it.
- Rate limits should be surfaced as structured errors so agents can back off or answer honestly.
- Health checks should test both basic availability and provider-specific dependencies.
- Cost controls can include monthly caps, per-user quotas, and max-token ceilings.

## Note 7

- Evaluation traffic should be marked so it does not pollute production analytics.
- A routing change is a behavior change and should be tested against representative tasks.
- The gateway becomes part of the agent architecture, so its contracts must be versioned.
- Good routing makes the application feel consistent even when underlying models change.
- An LLM gateway centralizes model selection, authentication, retries, and observability.
- Routing should consider task type, context size, latency budget, cost, and required output format.
- A perception call may need reliability on JSON structure more than creative reasoning.
