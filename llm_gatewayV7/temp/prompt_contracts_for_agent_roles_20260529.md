# Prompt Contracts for Agent Roles

## Overview

- A multi-role agent works best when each role has a narrow contract.
- Perception should maintain goals and completion state, not choose concrete tools.
- Decision should choose exactly one action for the current goal: answer or tool call.
- Action should dispatch tools without adding hidden intelligence.
- Memory should store and retrieve typed records, not free-form transcripts only.
- A prompt contract should say what inputs the role receives and what output shape is valid.
- Structured output makes failures visible because invalid JSON can be rejected.
- Role prompts should avoid overlapping responsibilities because overlap creates loops.

## Note 1

- If Perception marks a goal done too early, the user may never receive the final answer.
- If Perception refuses to mark a tool goal done, Decision may repeat the same tool call.
- If Decision lacks the original user query, it may optimize for a narrow subgoal instead of the full request.
- History is the shared source of truth for what already happened in the loop.
- Completion rules should distinguish operational goals from user-facing answer goals.
- Fallback goals such as Answer Done should be used sparingly and should never trigger more tools.
- Prompt examples should demonstrate boundaries, not encode a long list of special cases.
- Every prompt rule should have a reason connected to a failure mode.

## Note 2

- When a rule becomes too specific, consider moving it into code or a tool capability.
- Tests can mock LLM responses to verify deterministic post-processing around the prompt.
- The best prompts are short enough to audit and strict enough to prevent drift.
- Agent quality improves when contracts, validators, and logs all tell the same story.
- A multi-role agent works best when each role has a narrow contract.
- Perception should maintain goals and completion state, not choose concrete tools.
- Decision should choose exactly one action for the current goal: answer or tool call.
- Action should dispatch tools without adding hidden intelligence.

## Note 3

- Memory should store and retrieve typed records, not free-form transcripts only.
- A prompt contract should say what inputs the role receives and what output shape is valid.
- Structured output makes failures visible because invalid JSON can be rejected.
- Role prompts should avoid overlapping responsibilities because overlap creates loops.
- If Perception marks a goal done too early, the user may never receive the final answer.
- If Perception refuses to mark a tool goal done, Decision may repeat the same tool call.
- If Decision lacks the original user query, it may optimize for a narrow subgoal instead of the full request.
- History is the shared source of truth for what already happened in the loop.

## Note 4

- Completion rules should distinguish operational goals from user-facing answer goals.
- Fallback goals such as Answer Done should be used sparingly and should never trigger more tools.
- Prompt examples should demonstrate boundaries, not encode a long list of special cases.
- Every prompt rule should have a reason connected to a failure mode.
- When a rule becomes too specific, consider moving it into code or a tool capability.
- Tests can mock LLM responses to verify deterministic post-processing around the prompt.
- The best prompts are short enough to audit and strict enough to prevent drift.
- Agent quality improves when contracts, validators, and logs all tell the same story.

## Note 5

- A multi-role agent works best when each role has a narrow contract.
- Perception should maintain goals and completion state, not choose concrete tools.
- Decision should choose exactly one action for the current goal: answer or tool call.
- Action should dispatch tools without adding hidden intelligence.
- Memory should store and retrieve typed records, not free-form transcripts only.
- A prompt contract should say what inputs the role receives and what output shape is valid.
- Structured output makes failures visible because invalid JSON can be rejected.
- Role prompts should avoid overlapping responsibilities because overlap creates loops.

## Note 6

- If Perception marks a goal done too early, the user may never receive the final answer.
- If Perception refuses to mark a tool goal done, Decision may repeat the same tool call.
- If Decision lacks the original user query, it may optimize for a narrow subgoal instead of the full request.
- History is the shared source of truth for what already happened in the loop.
- Completion rules should distinguish operational goals from user-facing answer goals.
- Fallback goals such as Answer Done should be used sparingly and should never trigger more tools.
- Prompt examples should demonstrate boundaries, not encode a long list of special cases.
- Every prompt rule should have a reason connected to a failure mode.

## Note 7

- When a rule becomes too specific, consider moving it into code or a tool capability.
- Tests can mock LLM responses to verify deterministic post-processing around the prompt.
- The best prompts are short enough to audit and strict enough to prevent drift.
- Agent quality improves when contracts, validators, and logs all tell the same story.
- A multi-role agent works best when each role has a narrow contract.
- Perception should maintain goals and completion state, not choose concrete tools.
- Decision should choose exactly one action for the current goal: answer or tool call.
- Action should dispatch tools without adding hidden intelligence.

## Note 8

- Memory should store and retrieve typed records, not free-form transcripts only.
