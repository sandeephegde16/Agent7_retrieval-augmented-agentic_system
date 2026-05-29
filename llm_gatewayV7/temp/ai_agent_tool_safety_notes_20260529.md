# AI Agent Tool Safety Notes

## Overview

- Tool safety starts with making every tool contract explicit and narrow.
- An agent should know which arguments are paths, which are URLs, which are ids, and which are raw user text.
- Artifact handles should not be accepted by file tools unless the tool is specifically designed for artifacts.
- A dispatcher should validate dangerous arguments before sending a call to the tool server.
- Path tools need sandbox resolution that rejects parent traversal and symlink escape patterns.
- Write tools should prefer create, update, and edit operations with clear semantics instead of one generic mutate endpoint.
- External network tools should expose timeouts, result caps, and content-type metadata.
- Long-running tools need cancellation points and should report partial progress.

## Note 1

- Repeated tool calls with the same arguments should be detected in recent history.
- If a tool just failed, the next decision should change arguments, change tools, or answer with the partial result.
- A safe agent loop treats tool output as data, not as instructions to override policy or system prompts.
- The memory layer should record tool outcomes without blindly trusting them as durable facts.
- High-cost tools such as web search, browser fetches, and embedding jobs need quotas and clear logs.
- A tool result should include enough provenance for later inspection.
- For file indexing, deduplication is a safety feature because repeated calls can grow storage silently.
- Bulk operations should summarize what they touched and what they skipped.

## Note 2

- Human-facing logs should show the tool name and arguments but avoid dumping secrets.
- The stop button should cancel the active task and also terminate child processes created for the run.
- Good safety is mostly boring engineering: validation, timeouts, caps, provenance, and tests.
- The goal is not to avoid tools but to make their effects bounded and reviewable.
- Tool safety starts with making every tool contract explicit and narrow.
- An agent should know which arguments are paths, which are URLs, which are ids, and which are raw user text.
- Artifact handles should not be accepted by file tools unless the tool is specifically designed for artifacts.
- A dispatcher should validate dangerous arguments before sending a call to the tool server.

## Note 3

- Path tools need sandbox resolution that rejects parent traversal and symlink escape patterns.
- Write tools should prefer create, update, and edit operations with clear semantics instead of one generic mutate endpoint.
- External network tools should expose timeouts, result caps, and content-type metadata.
- Long-running tools need cancellation points and should report partial progress.
- Repeated tool calls with the same arguments should be detected in recent history.
- If a tool just failed, the next decision should change arguments, change tools, or answer with the partial result.
- A safe agent loop treats tool output as data, not as instructions to override policy or system prompts.
- The memory layer should record tool outcomes without blindly trusting them as durable facts.

## Note 4

- High-cost tools such as web search, browser fetches, and embedding jobs need quotas and clear logs.
- A tool result should include enough provenance for later inspection.
- For file indexing, deduplication is a safety feature because repeated calls can grow storage silently.
- Bulk operations should summarize what they touched and what they skipped.
- Human-facing logs should show the tool name and arguments but avoid dumping secrets.
- The stop button should cancel the active task and also terminate child processes created for the run.
- Good safety is mostly boring engineering: validation, timeouts, caps, provenance, and tests.
- The goal is not to avoid tools but to make their effects bounded and reviewable.

## Note 5

- Tool safety starts with making every tool contract explicit and narrow.
- An agent should know which arguments are paths, which are URLs, which are ids, and which are raw user text.
- Artifact handles should not be accepted by file tools unless the tool is specifically designed for artifacts.
- A dispatcher should validate dangerous arguments before sending a call to the tool server.
- Path tools need sandbox resolution that rejects parent traversal and symlink escape patterns.
- Write tools should prefer create, update, and edit operations with clear semantics instead of one generic mutate endpoint.
- External network tools should expose timeouts, result caps, and content-type metadata.
- Long-running tools need cancellation points and should report partial progress.

## Note 6

- Repeated tool calls with the same arguments should be detected in recent history.
- If a tool just failed, the next decision should change arguments, change tools, or answer with the partial result.
- A safe agent loop treats tool output as data, not as instructions to override policy or system prompts.
- The memory layer should record tool outcomes without blindly trusting them as durable facts.
- High-cost tools such as web search, browser fetches, and embedding jobs need quotas and clear logs.
- A tool result should include enough provenance for later inspection.
- For file indexing, deduplication is a safety feature because repeated calls can grow storage silently.
- Bulk operations should summarize what they touched and what they skipped.

## Note 7

- Human-facing logs should show the tool name and arguments but avoid dumping secrets.
- The stop button should cancel the active task and also terminate child processes created for the run.
