# HiveBox (Phase 1/2 MVP)

A minimal scaffold for the HiveBox project that prints the application version and exits. This lays the groundwork for later API work, CI/CD, and infrastructure.

## Version

Semantic Versioning: `0.0.1`

## Local usage (no container)

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .

hivebox-version
# expected output: 0.0.1
```

## Container usage

```bash
docker build -t hivebox:0.0.1 .
docker run --rm hivebox:0.0.1
# expected output: 0.0.1
```

## Repository workflow

- Use PRs for all changes; don’t push to `main` directly.
- Track tasks on a Kanban board: Backlog → Selected → In Progress → In Review → Done.
