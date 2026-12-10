# Zappy AI

Autonomous Python AI client for the 42 Zappy project.

## Requirements

- Python >= 3.10
- `numpy` (declared in `pyproject.toml`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip setuptools wheel
python -m pip install -e .
```

## Run

Run as a Python module:

```bash
python -m zappy_ai.client -p 4242 -n pollo -h 127.0.0.1
```

Or build the standalone zipapp executable with Make:

```bash
make VENV=.venv
./client -p 4242 -n pollo -h 127.0.0.1
```

Run multiple clients in parallel:

```bash
make run-clients VENV=.venv HOST=127.0.0.1 PORT=4242 NAME=pollo N=6
```

## Layout

```text
zappy_ai/
├── Makefile
├── pyproject.toml
└── src/
    └── zappy_ai/
        ├── __init__.py
        ├── client.py
        ├── core_behavior_tree.py
        ├── domain_agent.py
        ├── gen_common.py
        ├── gen_gathering.py
        ├── gen_movement.py
        ├── gen_teaming.py
        ├── infra_orchestrator.py
        └── master_plan.py
```
