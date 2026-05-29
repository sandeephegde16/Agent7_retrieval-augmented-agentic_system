---
title: "Session5_Assignment learning"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-16T13:28:54.101Z"
tags: []
word_count: 539
---
Detailed learnings from this thread:
1.
The main failure was oversized, noisy transcript input
•
Anthropic strict structured extraction failed on the large real transcript and returned empty tool input {}.
•
The same Anthropic path worked on a small mock transcript.
•
After replacing the live session content with a smaller, cleaner article-style transcript, the Anthropic call succeeded.
•
Conclusion: the dominant issue was evidence size/noise, not the existence of the schema itself.
2.
Sending a .txt document works, but it is not compression
•
Anthropic accepted the transcript as a text/plain document block and returned valid structured output.
•
That only changes packaging.
•
If the .txt contains the same 250k+ characters, the model still has to process the same payload.
•
Conclusion: .txt transport is valid, but transcript budgeting is the real fix.
3.
Forced tool use is not the same as perfect constrained decoding
•
Anthropic did obey the outer contract by returning a tool_use block.
•
It still returned invalid inner payloads like {} under heavy input.
•
Conclusion: provider-native structured output improves reliability, but local schema validation is still mandatory.
4.
A canonical internal request is the right boundary
•
Keeping one provider-agnostic request object simplified the system:
◦
operation name
◦
session title/topic/transcript
◦
reasoning level/type
◦
output mode
◦
response schema
•
Adapters can then translate that object into Anthropic or Gemini specifics without contaminating the API contract.
5.
Provider-specific shaping matters
•
Anthropic strict tool use required:
◦
no native thinking when tool_choice is forced
◦
additionalProperties: false on object schemas
•
Gemini required different structured output fields than Anthropic.
•
Conclusion: “structured output” is not portable by default; adapters must own provider quirks.
6.
Fallback policy needed tightening
•
Fallback across providers is useful for missing credentials or provider-call failures.
•
It should not happen for every schema-invalid output.
•
Better rule:
◦
initial attempt
◦
one repair attempt on the same provider
◦
fail clearly if schema is still invalid
◦
only switch providers on provider failure
7.
Telemetry needs to expose orchestration boundaries
•
Access logs alone were not enough.
•
The useful events were:
◦
request received
◦
session fetched
◦
canonical request built
◦
provider selected
◦
provider call started/completed
◦
schema validation passed/failed
◦
repair started/completed
◦
request completed/failed
•
Conclusion: structured step telemetry is what made the failure mode obvious.
8.
Transcript handling must treat storage as a messy boundary
•
The stored transcript was not always JSON; sometimes it was raw text.
•
It also contained timestamp garbage and subtitle artifacts.
•
The parser needed to normalize both JSON and text forms before extraction.
•
Conclusion: transcript parsing belongs in its own focused boundary module.
9.
Session metadata and transcript are different concerns
•
session_topic is compact metadata and fallback context.
•
session_transcript is the large evidence body.
•
Overwriting the topic with a synthesized summary was the wrong move for this dataset.
•
Conclusion: keep those fields distinct and preserve the source semantics.
10.
Stacked PRs were the right publishing model here
•
This branch sits on top of GetAssignment.
•
Opening the PR against GetAssignment kept the extract-concepts work reviewable instead of dragging earlier submission endpoint history into the diff.