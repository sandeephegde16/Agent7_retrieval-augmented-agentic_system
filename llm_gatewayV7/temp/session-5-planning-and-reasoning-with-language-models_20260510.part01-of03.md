---
title: "Session 5 - Planning and Reasoning with Language Models"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmox62wy6000e07pg34wd01ih/lesson"
brain: "AI"
source_type: "article"
captured_at: "2026-05-10T12:47:12.759Z"
tags: []
word_count: 7222
---
## **Session 5 - Planning and Reasoning with Language Models**

## **Little Bit of Python First**

## **uv - The Next Generation Python Package Manager**

[Ref](https://media.crictracker.com/media/attachments/Yuvraj-Singh-2011-WC-against-West-Indies.jpg)

Python packaging got a serious upgrade two years back. Say hello to `uv` a supercharged, modern replacement for tools like `pip`, `pip-tools`, and `virtualenv`. Built in **Rust** for performance and designed by the maintainers of Ruff, `uv` aims to **make Python development faster, simpler, and less frustrating**.

`uv` bring:

-   **Lightning-fast installs and dependency resolution**
-   Seamless **virtual environment** management
-   Automatic lock file generation
-   Compatible with **pyproject.toml**, **requirements.txt,** and more

**Installing `uv`**

Before using `uv`, install it via `pip` (possibly your last usage of pip):

```
pip install uv
```

**Common `uv` Commands:**

`uv init my_project`

```
I:\New folder>uv init my_project
Initialized project `my-project` at `I:\New folder\my_project`
I:\New folder>cd my_project
I:\New folder\my_project>ls -la
total 4
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:30 .
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:30 ..
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:30 .git
-rw-r--r-- 1 Rohan 197609 109 Mar 31 16:30 .gitignore
-rw-r--r-- 1 Rohan 197609   4 Mar 31 16:30 .python-version
-rw-r--r-- 1 Rohan 197609   0 Mar 31 16:30 README.md
-rw-r--r-- 1 Rohan 197609  88 Mar 31 16:30 main.py
-rw-r--r-- 1 Rohan 197609 155 Mar 31 16:30 pyproject.toml
```

This does the following for you:

-   Creates a new directory `my_project`
-   Generates a `pyproject.toml`
    -   A TOML file is a configuration file format (Tom's Obvious, Minimal Language). It is a simpler, cleaner alternative to JSON or YAML, used in Python and Rust projects.
    -   Here's a basic example:

```
[project]
name = "my-awesome-app"
version = "0.1.0"
description = "An example project using TOML"
authors = ["Your Name <you@example.com>"]

[dependencies]
requests = "^2.31.0"
pydantic = "^2.6"
```

-   `.git` a hidden folder initialized by Git.
-   `.gitignore` file that tells Git which files/folders to **ignore** (not track)
-   `.python-version` stores the **Python Version** for the virtual environment. Helps the tools like `pyenv` or `uv` know which Python version to use for this project.
-   `README.md` a markdown file for writing project documentation.
-   `main.py` the default starter Python file
-   Initializes a `uv.lock` file. It records the exact version of every package (and sub-dependency) installed in your project at a specific point in time.

`uv run main.py`

```
I:\New folder\my_project>uv run main.py
Using CPython 3.9.7 interpreter at: I:\Installs\python.exe
Creating virtual environment at: .venv
Hello from my-project!
```

-   `uv` looks for a `.venv` folder in your project. If **none exists**, it will **automatically create one** using the Python version specified in `.python-version`.

```
I:\New folder\my_project>ls -la
total 9
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:53 .
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:30 ..
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:30 .git
-rw-r--r-- 1 Rohan 197609 109 Mar 31 16:30 .gitignore
-rw-r--r-- 1 Rohan 197609   4 Mar 31 16:30 .python-version
drwxr-xr-x 1 Rohan 197609   0 Mar 31 16:53 .venv
-rw-r--r-- 1 Rohan 197609   0 Mar 31 16:30 README.md
-rw-r--r-- 1 Rohan 197609  88 Mar 31 16:30 main.py
-rw-r--r-- 1 Rohan 197609 155 Mar 31 16:30 pyproject.toml
-rw-r--r-- 1 Rohan 197609 129 Mar 31 16:53 uv.lock
```

-   It sets everything up for isolation, so your global Python package doesn't interfere.
-   no need to run `python -m venv` or `source .venv/bin/activate`.
-   So, in simple terms:
    -   `uv run main.py` is equal to
    -   ```
        python -m venv .venv
        source .venv/bin/activate
        pip install -r requirements.txt
        python main.py
        ```
        

`uv add matplotlib`

```
I:\New folder\my_project>uv add matplotlib
Resolved 18 packages in 812ms
Prepared 12 packages in 3.55s
████████████████████████████████ [0/13] Installing wheels...
Installed 13 packages in 1.44s
 + contourpy==1.3.0
 + cycler==0.12.1
 + fonttools==4.56.0
 + importlib-resources==6.5.2
 + kiwisolver==1.4.7
 + matplotlib==3.9.4
 + numpy==2.0.2
 + packaging==24.2
 + pillow==11.1.0
 + pyparsing==3.2.3
 + python-dateutil==2.9.0.post0
 + six==1.17.0
 + zipp==3.21.0

I:\New folder\my_project>
```

-   `uv add package_name` is the command to **add new dependencies** to your project.
-   It installs the package into your virtual environment
-   Adds it to your `pyproject.toml` under `[dependencies]` section
-   Updates your `uv.lock` with the exact version and all sub-dependencies
-   **This is the fastest way to install packages in the Milky Way Galaxy as of now.**
-   `uv remove package_name` to remove a package (`uv` will take care of other updates as well).

`uv sync`

-   This command installs exactly what's listed in your `uv.lock main.py` file, ensuring your virtual environment perfectly matches the locked dependent version.

`uv tree`

```
I:\New folder\my_project>uv tree
Resolved 18 packages in 1ms
my-project v0.1.0
└── matplotlib v3.9.4
    ├── contourpy v1.3.0
    │   └── numpy v2.0.2
    ├── cycler v0.12.1
    ├── fonttools v4.56.0
    ├── importlib-resources v6.5.2
    │   └── zipp v3.21.0
    ├── kiwisolver v1.4.7
    ├── numpy v2.0.2
    ├── packaging v24.2
    ├── pillow v11.1.0
    ├── pyparsing v3.2.3
    └── python-dateutil v2.9.0.post0
        └── six v1.17.0
```

-   This command shows you a **visual dependency tree** of your Python packages.

`uv run --with package_name main.py`

```
I:\New folder\my_project>uv run main.py
Traceback (most recent call last):
  File "I:\New folder\my_project\main.py", line 1, in <module>
    import torch
ModuleNotFoundError: No module named 'torch'

I:\New folder\my_project>uv run --with torch main.py
Installed 9 packages in 20.39s
Hello from my-project!

I:\New folder\my_project>uv run main.py
Traceback (most recent call last):
  File "I:\New folder\my_project\main.py", line 1, in <module>
    import torch
ModuleNotFoundError: No module named 'torch'

I:\New folder\my_project>
```

-   Sometimes you want to run a script with a **one-time** dependency, without permanently adding it to your project (for example, testing a specific version of torch, etc). The above line will install **torch only for this run**!
-   Does not update your `pyproject.toml` or `uv.lock`.
-   After the command runs, it cleans up, with no long-term changes to your environment.

**MOST IMPORTANTLY**

-   `uv` **caches wheels** and source distributions after the first download.
-   The next time you install the same package and version:
    -   it grabs it **directly from the cache**
    -   No need to redownload from PyPI
-   This dramatically speeds up repeat installs, even across different projects!

## Pydantic — the data shape of modern agentic Python

Pydantic is **a typed-data library**. You declare the shape of your data as a Python class, and Pydantic gives you four things at once:

1.  **Validation at construction time** — bad data fails loudly, with the field name in the error.
2.  **Coercion** — strings, ints, dicts get cleaned up into the types you declared.
3.  **JSON Schema generation** — every model can emit its own JSON Schema, the same shape every LLM tool-calling API expects.
4.  **JSON round-trip** — `model.model_dump_json()` out, `Model.model_validate_json(...)` back in.

That fourth and third properties are why **every modern agent framework — Claude Agent SDK, OpenAI Agents SDK, LangGraph, Pydantic AI, the LLM gateway you're using — sits on top of Pydantic**. The same class is your runtime validator *and* the tool definition the model reads.

We use **Pydantic v2**. Old code uses v1; the syntax differs in places. v2 is the default in 2026.

```
pip install pydantic
```

* * *

## 1\. Hello Pydantic

```
from pydantic import BaseModel, Field

class WeatherQuery(BaseModel):
    city: str = Field(description="City name")
    units: str = "celsius"
    days_ahead: int = Field(default=0, ge=0, le=7)

q = WeatherQuery(city="Bangalore", days_ahead=3)
print(q)              # city='Bangalore' units='celsius' days_ahead=3
print(q.city)         # Bangalore
```

You wrote a class. You got attribute access, equality, repr, and a default value — same as `@dataclass`. You also got the next three properties for free.

* * *

## 2\. Validation — wrong data fails at the boundary, not three calls later

```
WeatherQuery(city="Bangalore", days_ahead=99)
```

```
ValidationError: 1 validation error for WeatherQuery
days_ahead
  Input should be less than or equal to 7  [type=less_than_equal, input_value=99]
```

The error names the field. Compare to a plain dict, where `99` would silently flow into your tool and fail downstream with an unrelated stack trace. **The single best reason to use Pydantic on LLM output: when the model hallucinates a wrong field, you find out immediately.**

* * *

## 3\. Coercion — strings become typed objects

```
WeatherQuery(city="Bangalore", days_ahead="3")   # string → int
# WeatherQuery(city='Bangalore', units='celsius', days_ahead=3)
```

LLMs sometimes return `"3"` instead of `3`. Pydantic coerces silently when the conversion is unambiguous. (You can turn this off with `model_config = ConfigDict(strict=True)` if you want strict typing.)

* * *

## 4\. Validators — encode the rules LLMs are most likely to break

Two kinds, one purpose: enforce invariants at the boundary.

```
from pydantic import BaseModel, field_validator, model_validator

class FlightSearch(BaseModel):
    origin: str
    destination: str
    passengers: int

    @field_validator("origin", "destination")
    @classmethod
    def upper_iata(cls, v: str) -> str:
        v = v.strip().upper()
        if len(v) != 3 or not v.isalpha():
            raise ValueError(f"expected 3-letter IATA code, got {v!r}")
        return v

    @model_validator(mode="after")
    def origin_differs_from_destination(self) -> "FlightSearch":
        if self.origin == self.destination:
            raise ValueError("origin and destination must differ")
        return self


FlightSearch(origin="blr", destination="Bom", passengers=2)
# FlightSearch(origin='BLR', destination='BOM', passengers=2)

FlightSearch(origin="BLR", destination="BLR", passengers=1)
# ValidationError: origin and destination must differ
```

-   **`field_validator`** runs on one field; it can normalise (`"blr"` → `"BLR"`).
-   **`model_validator(mode="after")`** runs once the whole object is built; it enforces cross-field rules.

* * *

## 5\. JSON Schema for free — the killer feature for agents

Every frontier tool-calling API (Anthropic, OpenAI, Gemini, MCP servers, our `llm_gatewayV2`) takes tool definitions as **JSON Schema**. Pydantic hands you that schema in one call.

```
class Add(BaseModel):
    """Return a + b."""
    a: float = Field(description="First number")
    b: float = Field(description="Second number")

print(Add.model_json_schema())
```

```
{
  "type": "object",
  "properties": {
    "a": {"type": "number", "description": "First number"},
    "b": {"type": "number", "description": "Second number"}
  },
  "required": ["a", "b"],
  "title": "Add"
}
```

That JSON goes **straight into a tool definition**:

```
tool = {
    "name": "add",
    "description": (Add.__doc__ or "").strip(),
    "input_schema": Add.model_json_schema(),
}
# This is exactly what llm_gatewayV2's `tools=[...]` parameter expects.
```

**One source of truth.** The same class:

-   Validates the model's tool-call arguments at runtime
-   Generates the schema the model sees when picking a tool
-   Round-trips through JSON without a custom parser

* * *

## 6\. Structured output — the model's response IS a Pydantic object

The other half of the agent loop. When you want the model's final answer to fit a shape (a plan, a verdict, an extraction), hand the provider the schema and read a validated instance back.

```
from typing import Literal

class Verdict(BaseModel):
    passed: bool
    reason: str
    final_answer: float


# llm_gatewayV2 example:
reply = llm.chat(
    prompt="Was the math correct? Reply as a Verdict.",
    response_format={
        "type": "json_schema",
        "schema": Verdict.model_json_schema(),
        "name": "Verdict",
        "strict": True,
    },
)
v = Verdict.model_validate(reply["parsed"])
print(v.passed, v.reason, v.final_answer)
```

The provider constrains generation to valid JSON matching the schema. The gateway validates server-side and gives you a parsed dict. You hand it to `Verdict.model_validate(...)` and you have a typed Python object — **no JSON parser, no field guessing, no try/except around `int()`**.

* * *

## 7\. JSON round-trip

```
q = WeatherQuery(city="Bangalore", days_ahead=3)

s = q.model_dump_json()                    # to JSON string
print(s)                                   # {"city":"Bangalore","units":"celsius","days_ahead":3}

q2 = WeatherQuery.model_validate_json(s)   # back to typed object
assert q == q2
```

Useful for: logs, snapshots, sending state across processes, replaying an agent trace, persisting plans to disk.

* * *

## 8\. `BaseModel` vs `@dataclass` — when to use which

Use `@dataclass` when…

Use `BaseModel` when…

The data is built **inside your code**

The data **arrives from outside** (LLM, HTTP, config, user)

You want a plain container with no overhead

You want validation + schema + JSON round-trip

It will be passed straight to another function you trust

It will be used to drive a tool, a database write, or anything irreversible

The rule of thumb: **trust boundaries.** Anything crossing one needs a `BaseModel`. The cost of using `BaseModel` everywhere is microseconds; the cost of skipping validation on LLM output is debugging at 2 AM.

* * *

## 9\. The pattern you'll see in every agent codebase

```
# 1. Define the tool's input shape ONCE
class WriteFile(BaseModel):
    """Write text content to a file inside the sandbox."""
    path: str = Field(description="Path relative to the sandbox root")
    content: str = Field(description="Full text content to write")


# 2. Convert to a tool definition the LLM will see
tool_def = {
    "name": "write_file",
    "description": (WriteFile.__doc__ or "").strip(),
    "input_schema": WriteFile.model_json_schema(),
}


# 3. When the model calls the tool, validate its arguments with the same class
def dispatch(name: str, raw_args: dict) -> str:
    if name == "write_file":
        args = WriteFile.model_validate(raw_args)   # raises if bad
        return do_write(args.path, args.content)
```

Three uses of `WriteFile`. One source of truth. No parser. No `if "path" in raw_args else …`. This is what Session 5 means by *"Pydantic on every boundary."*

* * *

## 10\. Cheatsheet

```
class M(BaseModel): ...

# Build
m = M(field=value)                        # validates
m = M.model_validate({"field": value})    # from dict
m = M.model_validate_json(json_str)       # from JSON string

# Inspect
m.model_dump()                            # → dict
m.model_dump_json()                       # → JSON string
M.model_json_schema()                     # → JSON Schema dict

# Field constraints (in Field(...))
ge=, le=, gt=, lt=                        # numeric bounds
min_length=, max_length=                  # for str / list
pattern=r"..."                            # regex on str
default=, description=                    # default + help text

# Validators
@field_validator("name")                  # runs on one field
@model_validator(mode="after")            # runs after the whole object exists

# Config
model_config = ConfigDict(
    strict=True,                          # no string→int coercion
    extra="forbid",                       # reject unknown keys
)

# Useful types
from typing import Literal
Literal["a", "b", "c"]                    # enum-like; valid in JSON Schema
```

* * *

## Why this matters for your agent code

Without Pydantic, every LLM-driven function in your codebase ends up with a hand-rolled `if/else` parser at its entry. With Pydantic, the parser, the schema, and the validator are the same five-line class — and the LLM sees exactly the shape your code expects, because both are reading the same model.

That's the whole pitch. The boundary between *text the model produces* and *typed objects your code uses* shrinks to one line:

```
args = MyToolArgs.model_validate(reply["tool_calls"][0]["arguments"])
```

## Correct MCP and Schema Usage for Modern LLMs

Five pieces, in dependency order. Each one earns its keep:

```
                ┌─────────────────────────────────────────┐
   agent.py ──→ │ llm_gateway   (port 8099, V1)           │ ──→ 7 free providers
                └─────────────────────────────────────────┘
                ┌─────────────────────────────────────────┐
  agent5.py ──→ │ llm_gatewayV2 (port 8100, V2 — 2026)    │ ──→ 7 free providers
                └─────────────────────────────────────────┘
        │
        ↓ both agents call the SAME tools through
                ┌─────────────────────────────────────────┐
                │ mcp_server.py  (FastMCP, stdio)         │
                └─────────────────────────────────────────┘
```

* * *

## [mcp\_server.py](https://axiom.theschoolofai.in/uploads/81b7ff0b-3e24-4557-bf31-f166441c3f25.py)

A 15-line MCP server exposing two tools: `add(a,b)` and `subtract(a,b)`.

-   Built with `FastMCP` — `@mcp.tool()` decorates a Python function and the SDK auto-generates the JSON Schema from the type hints.
-   Runs over **stdio** — the agent spawns it as a subprocess and talks through pipes.
-   Both `agent.py` and `agent5.py` use this exact server unchanged. Session 5's promise: keep your MCP server, change the loop.

* * *

## [llm\_gateway/](https://axiom.theschoolofai.in/uploads/eedc5fd7-8241-429e-b8b1-a276b5519547.zip)— V1, port 8099

A FastAPI service that fronts **7 free LLM providers** (Ollama, Gemini, NVIDIA NIM, Groq, Cerebras, OpenRouter, GitHub Models) behind a single OpenAI-style API.

-   Auto-failover across providers; per-provider RPM/RPD/TPM tracking; SQLite call log.
-   One Python client (`from client import LLM`); pick a provider with shortcut keys (`g`, `gr`, `n`, `c`, …) or let it failover.
-   **What it does NOT do:** translate native function-calling APIs. Tool use must be done by prompting JSON and parsing the response yourself.
-   **Read first:** README.md, then client.py.
-   **.env:** [Format](https://axiom.theschoolofai.in/uploads/fb68ac46-ebeb-4092-b9d6-4af178b1a019.txt) (same for v2).

* * *

## [llm\_gatewayV2/](https://axiom.theschoolofai.in/uploads/71c832d6-d71c-40e4-9912-fa26c61addba.zip) — V2, port 8100, the 2026 upgrade

Same 7 providers, same `.env`, runs alongside V1 on a different port. Adds the five things 