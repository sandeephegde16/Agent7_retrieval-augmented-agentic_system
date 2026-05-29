"""FastAPI chat UI for the Session 7 agent.

Run from this folder:
    uv run web_app.py
"""

from __future__ import annotations

import asyncio
import contextlib
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import agent7

ROOT = Path(__file__).parent
STATIC_DIR = ROOT / "static"
PORT = 8707

app = FastAPI(title="EAGV3 S7 Chat")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_agent_lock = asyncio.Lock()
_logs_lock = threading.Lock()
_run_logs: dict[str, dict[str, Any]] = {}
_tasks_lock = threading.Lock()
_run_tasks: dict[str, tuple[asyncio.Task[tuple[str, str]], asyncio.AbstractEventLoop]] = {}
_max_log_lines = 1000
_max_saved_runs = 20


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    run_id: str | None = Field(default=None, min_length=1, max_length=80)


class ChatResponse(BaseModel):
    response: str
    run_id: str
    status: str = "ok"
    logs: list[str] = Field(default_factory=list)


class LogResponse(BaseModel):
    run_id: str
    lines: list[str] = Field(default_factory=list)
    done: bool = False


class StopResponse(BaseModel):
    run_id: str
    stopped: bool
    detail: str


class RunLogWriter:
    def __init__(self, run_id: str, original):
        self.run_id = run_id
        self.original = original
        self._partial = ""

    def write(self, text: str) -> int:
        self.original.write(text)
        self._partial += text.replace("\r", "")
        while "\n" in self._partial:
            line, self._partial = self._partial.split("\n", 1)
            _append_log(self.run_id, line)
        return len(text)

    def flush(self) -> None:
        self.original.flush()

    def close(self) -> None:
        if self._partial.strip():
            _append_log(self.run_id, self._partial)
        self._partial = ""


def _clean_run_id(run_id: str | None) -> str:
    value = (run_id or uuid.uuid4().hex[:12]).strip()
    return "".join(ch for ch in value if ch.isalnum() or ch in "-_")[:80] or uuid.uuid4().hex[:12]


def _prune_logs() -> None:
    if len(_run_logs) <= _max_saved_runs:
        return
    old_ids = sorted(_run_logs, key=lambda rid: _run_logs[rid].get("created_at", 0))
    for old_id in old_ids[: len(_run_logs) - _max_saved_runs]:
        _run_logs.pop(old_id, None)


def _start_log(run_id: str) -> None:
    with _logs_lock:
        _run_logs[run_id] = {"lines": [], "done": False, "created_at": time.time()}
        _prune_logs()


def _append_log(run_id: str, line: str) -> None:
    text = line.rstrip()
    if not text:
        return
    with _logs_lock:
        entry = _run_logs.setdefault(run_id, {"lines": [], "done": False, "created_at": time.time()})
        entry["lines"].append(text)
        if len(entry["lines"]) > _max_log_lines:
            entry["lines"] = entry["lines"][-_max_log_lines:]


def _finish_log(run_id: str) -> None:
    with _logs_lock:
        entry = _run_logs.setdefault(run_id, {"lines": [], "done": False, "created_at": time.time()})
        entry["done"] = True


def _get_log(run_id: str) -> dict[str, Any]:
    with _logs_lock:
        entry = _run_logs.get(run_id)
        if entry is None:
            return {"lines": [], "done": False}
        return {"lines": list(entry["lines"]), "done": bool(entry["done"])}


def _forget_task(run_id: str, task: asyncio.Task[tuple[str, str]]) -> None:
    with _tasks_lock:
        item = _run_tasks.get(run_id)
        if item and item[0] is task:
            _run_tasks.pop(run_id, None)


async def _run_agent(run_id: str, message: str) -> tuple[str, str]:
    writer = RunLogWriter(run_id, sys.stdout)
    try:
        async with _agent_lock:
            _append_log(run_id, f"[ui] accepted chat request {run_id}")
            with contextlib.redirect_stdout(writer):
                response = await agent7.run(message)
        return "ok", response
    except asyncio.CancelledError:
        _append_log(run_id, "[ui] stop requested; query cancelled")
        return "stopped", "Query stopped."
    except Exception as exc:
        _append_log(run_id, f"[error] {exc}")
        raise
    finally:
        writer.close()
        _finish_log(run_id)


@app.get("/")
async def index():
    return FileResponse(str(STATIC_DIR / "chat.html"))


@app.get("/health")
async def health():
    return {"ok": True, "service": "s7-chat"}


@app.get("/api/logs/{run_id}")
async def logs(run_id: str):
    entry = _get_log(_clean_run_id(run_id))
    return LogResponse(run_id=run_id, lines=entry["lines"], done=entry["done"])


@app.post("/api/stop/{run_id}")
async def stop(run_id: str):
    clean_id = _clean_run_id(run_id)
    with _tasks_lock:
        item = _run_tasks.get(clean_id)

    if item is None or item[0].done():
        return StopResponse(run_id=clean_id, stopped=False, detail="no running query for this run_id")

    task, loop = item
    _append_log(clean_id, "[ui] stop requested")
    loop.call_soon_threadsafe(task.cancel)
    return StopResponse(run_id=clean_id, stopped=True, detail="stop requested")


@app.post("/api/chat")
async def chat(req: ChatRequest):
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="message is required")

    run_id = _clean_run_id(req.run_id)
    _start_log(run_id)
    task = asyncio.create_task(_run_agent(run_id, message), name=f"s7-chat-{run_id}")
    with _tasks_lock:
        _run_tasks[run_id] = (task, asyncio.get_running_loop())
    task.add_done_callback(lambda done_task: _forget_task(run_id, done_task))

    try:
        status, response = await asyncio.shield(task)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    entry = _get_log(run_id)
    return ChatResponse(response=response, run_id=run_id, status=status, logs=entry["lines"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("web_app:app", host="0.0.0.0", port=PORT, reload=False)
