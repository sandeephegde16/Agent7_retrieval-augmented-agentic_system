from __future__ import annotations

import perception
from schemas import Goal


class _FakeLLM:
    parsed: dict = {"goals": []}

    def chat(self, **kwargs):
        return {"parsed": self.parsed}


def _patch_llm(monkeypatch, parsed: dict) -> None:
    _FakeLLM.parsed = parsed
    monkeypatch.setattr(perception, "ensure_gateway", lambda: None)
    monkeypatch.setattr(perception, "LLM", _FakeLLM)


def test_list_dir_action_can_complete_list_goal(monkeypatch):
    goal = Goal(id="g:list", text="List all .md files under the papers directory")
    _patch_llm(
        monkeypatch,
        {
            "goals": [
                {
                    "text": goal.text,
                    "done": True,
                    "send_artifact": False,
                    "artifact_index": None,
                }
            ]
        },
    )

    obs = perception.observe(
        query="Index every .md file under papers",
        hits=[],
        history=[
            {
                "kind": "action",
                "goal_id": goal.id,
                "tool": "list_dir",
                "result_descriptor": '{"path":"papers","count":2,"names":["a.md","b.md"]}',
            }
        ],
        prior_goals=[goal],
        run_id="test-run",
    )

    assert obs.goals[0].done is True


def test_answer_goal_still_requires_answer_event(monkeypatch):
    goal = Goal(id="g:answer", text="Answer when mom's birthday is")
    _patch_llm(
        monkeypatch,
        {
            "goals": [
                {
                    "text": goal.text,
                    "done": True,
                    "send_artifact": False,
                    "artifact_index": None,
                }
            ]
        },
    )

    obs = perception.observe(
        query="When is mom's birthday?",
        hits=[],
        history=[],
        prior_goals=[goal],
        run_id="test-run",
    )

    assert obs.goals[0].done is False


def test_recent_history_artifact_can_be_attached(monkeypatch):
    goal = Goal(id="g:analyze", text="Analyze how the papers handle credit assignment")
    _patch_llm(
        monkeypatch,
        {
            "goals": [
                {
                    "text": goal.text,
                    "done": False,
                    "send_artifact": True,
                    "artifact_index": 0,
                }
            ]
        },
    )

    obs = perception.observe(
        query="Across these papers, how do they handle the credit assignment problem?",
        hits=[],
        history=[
            {
                "iter": 4,
                "kind": "action",
                "goal_id": goal.id,
                "tool": "search_knowledge",
                "arguments": {"query": "credit assignment problem", "k": 5},
                "result_descriptor": "[artifact art:search, 18000 bytes] preview: relevant chunks",
                "artifact_id": "art:search",
            }
        ],
        prior_goals=[goal],
        run_id="test-run",
    )

    assert obs.goals[0].attach_artifact_ids == ["art:search"]
