---
title: "Python project setup"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-08T13:34:45.191Z"
tags: []
word_count: 415
---
Python Project Dependency Flow
Main Idea
Users should not install packages one by one.
Instead, the project should define all dependencies in one place, and the install tool should install everything automatically.
For this repo, the flow is:
Makefile -> uv -> pyproject.toml -> uv.lock -> .venv -> run app
Files Added
pyproject.toml
This file lists the project dependencies.
Example:
streamlit>=1.40.0
chromadb>=0.5.0
sentence-transformers>=3.0.0
It means:
This project needs these packages, with these allowed version ranges.
So pyproject.toml is the main dependency definition file.
.python-version
This file tells tools to use Python 3.12 for this project.
3.12
This matters because some AI/ML packages may not work well with very new Python versions like 3.14.
uv.lock
This file is created after running:
uv sync
It records the exact versions that were installed.
Example:
pyproject.toml:
streamlit>=1.40.0
uv may choose:
uv.lock:
streamlit==1.51.0
So:
pyproject.toml = allowed versions
uv.lock = exact versions chosen
Commit uv.lock for shared/production projects so everyone installs the same versions.
.venv
This is the local Python environment.
It contains the installed packages for this project.
You do not manually edit this folder.
Makefile
The Makefile gives shortcut commands.
Instead of typing long commands, you can type:
make setup
make run
make sync
The Makefile contains commands like:
setup:
	uv python install 3.12
	uv sync

run:
	uv run streamlit run ui/app.py

sync:
	uv run python main.py sync
What uv sync Does
When you run:
uv sync
uv does this:
1.
Reads pyproject.toml
2.
Resolves compatible dependency versions
3.
Creates .venv if needed
4.
Downloads and installs packages into .venv
5.
Creates or updates uv.lock
So this replaces manual setup like:
python -m venv .venv
pip install streamlit chromadb sentence-transformers ...
Setup Flow
Run this once:
make setup
This runs:
uv python install 3.12
uv sync
Meaning:
Install Python 3.12 if needed
Read pyproject.toml
Resolve dependencies
Create .venv
Install dependencies
Write uv.lock
Run Flow
After setup, run the app:
make run
This runs:
uv run streamlit run ui/app.py
Meaning:
Use the project's .venv
Run Streamlit
Start the UI app
Full Flow
make setup
  -> reads Makefile
  -> runs uv python install 3.12
  -> runs uv sync
  -> uv reads pyproject.toml
  -> uv resolves package versions
  -> uv writes uv.lock
  -> uv installs packages into .venv

make run
  -> reads Makefile
  -> runs uv run streamlit run ui/app.py
  -> app starts using .venv
Simple Commands
Install dependencies:
make setup
Run UI:
make run
Run content sync:
make sync
Direct command without Makefile:
uv sync
uv run streamlit run ui/app.py