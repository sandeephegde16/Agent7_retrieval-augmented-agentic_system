# Model Context Protocol Design Notes

## Overview

- A model context protocol server should expose tools as small typed capabilities.
- The client should be able to list tools, inspect schemas, and call tools without knowing implementation details.
- Tool descriptions matter because the language model uses them as routing hints.
- Schemas should use specific field names and concrete types instead of generic blobs.
- A file-reading tool and a file-indexing tool should be separate because they have different persistence effects.
- A directory-indexing tool is useful when the user asks for a bulk corpus operation.
- Returning structured JSON is better than returning prose because the agent can reason from exact fields.
- Large results should become artifacts with previews so prompts stay bounded.

## Note 1

- Artifact ids should be passed through the orchestrator, not reused as file paths.
- The server should avoid writing logs to stdout when stdout is reserved for JSON-RPC messages.
- Errors should be explicit and short enough for the decision layer to react to them.
- A good tool result includes counts, paths, skipped items, and warnings.
- Long-running MCP tools should support caps such as max files, max bytes, or max results.
- The protocol boundary is a good place to enforce sandbox rules and argument validation.
- Tools should be deterministic where possible because repeated agent loops depend on stable outcomes.
- When a tool mutates state, the result should say exactly what changed.

## Note 2

- A server with many tools needs naming consistency so the model can infer the right capability.
- The client should record tool calls and results in history for loop control and debugging.
- MCP makes tool use modular, but it does not remove the need for orchestration policy.
- The strongest designs keep tool execution simple and put planning in the agent layers.
- A model context protocol server should expose tools as small typed capabilities.
- The client should be able to list tools, inspect schemas, and call tools without knowing implementation details.
- Tool descriptions matter because the language model uses them as routing hints.
- Schemas should use specific field names and concrete types instead of generic blobs.

## Note 3

- A file-reading tool and a file-indexing tool should be separate because they have different persistence effects.
- A directory-indexing tool is useful when the user asks for a bulk corpus operation.
- Returning structured JSON is better than returning prose because the agent can reason from exact fields.
- Large results should become artifacts with previews so prompts stay bounded.
- Artifact ids should be passed through the orchestrator, not reused as file paths.
- The server should avoid writing logs to stdout when stdout is reserved for JSON-RPC messages.
- Errors should be explicit and short enough for the decision layer to react to them.
- A good tool result includes counts, paths, skipped items, and warnings.

## Note 4

- Long-running MCP tools should support caps such as max files, max bytes, or max results.
- The protocol boundary is a good place to enforce sandbox rules and argument validation.
- Tools should be deterministic where possible because repeated agent loops depend on stable outcomes.
- When a tool mutates state, the result should say exactly what changed.
- A server with many tools needs naming consistency so the model can infer the right capability.
- The client should record tool calls and results in history for loop control and debugging.
- MCP makes tool use modular, but it does not remove the need for orchestration policy.
- The strongest designs keep tool execution simple and put planning in the agent layers.

## Note 5

- A model context protocol server should expose tools as small typed capabilities.
- The client should be able to list tools, inspect schemas, and call tools without knowing implementation details.
- Tool descriptions matter because the language model uses them as routing hints.
- Schemas should use specific field names and concrete types instead of generic blobs.
- A file-reading tool and a file-indexing tool should be separate because they have different persistence effects.
- A directory-indexing tool is useful when the user asks for a bulk corpus operation.
- Returning structured JSON is better than returning prose because the agent can reason from exact fields.
- Large results should become artifacts with previews so prompts stay bounded.

## Note 6

- Artifact ids should be passed through the orchestrator, not reused as file paths.
- The server should avoid writing logs to stdout when stdout is reserved for JSON-RPC messages.
- Errors should be explicit and short enough for the decision layer to react to them.
- A good tool result includes counts, paths, skipped items, and warnings.
- Long-running MCP tools should support caps such as max files, max bytes, or max results.
- The protocol boundary is a good place to enforce sandbox rules and argument validation.
- Tools should be deterministic where possible because repeated agent loops depend on stable outcomes.
- When a tool mutates state, the result should say exactly what changed.

## Note 7

- A server with many tools needs naming consistency so the model can infer the right capability.
- The client should record tool calls and results in history for loop control and debugging.
- MCP makes tool use modular, but it does not remove the need for orchestration policy.
- The strongest designs keep tool execution simple and put planning in the agent layers.
- A model context protocol server should expose tools as small typed capabilities.
