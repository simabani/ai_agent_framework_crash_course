👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# OpenAI Agents SDK Crash Course

An 11-module tour of the [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/), one component at a time.

## Outcomes
By the end you can:
- Build an agent and run it sync, async or streamed
- Return structured data and give agents tools
- Manage context, memory and handoffs
- Coordinate several agents
- Add guardrails and tracing
- Explain how voice agents are put together

## Structure
Each module folder has a `README.md` (goal, what you'll learn, key takeaways, examples with code) and the matching runnable files. Take the modules in order.

## Outline
| # | Module | Goal |
|---|---|---|
| 1 | [Starter Agent](./01_starter_agent/README.md) | Build a first agent and run it. |
| 2 | [Structured Outputs](./02_structured_outputs/README.md) | Get typed data back from an agent instead of free text. |
| 3 | [Tools](./03_tools/README.md) | Let an agent use tools: your own functions, hosted tools and other agents. |
| 4 | [Running Agents](./04_agent_loop/README.md) | Understand the agent loop and the ways to run it. |
| 5 | [Context Management](./05_context/README.md) | Give tools access to data about the current user. |
| 6 | [Guardrails](./06_guardrails/README.md) | Check what goes into an agent and what comes out. |
| 7 | [Sessions](./07_sessions/README.md) | Give an agent memory across turns. |
| 8 | [Handoffs](./08_handoffs/README.md) | Transfer a conversation from one agent to another. |
| 9 | [Multi-Agent Orchestration](./09_orchestration/README.md) | Coordinate several agents on one job. |
| 10 | [Tracing](./10_tracing/README.md) | See what happened during a run. |
| 11 | [Voice](./11_voice/README.md) | Talk to an agent by voice. |

## Setup
You need [uv](https://docs.astral.sh/uv/), Python 3.12 or later and an OpenAI API key. Running examples costs money on your OpenAI account.

```bash
cd openai_agents
```
```bash
uv sync
```
```bash
cp .env.example .env
```
Put your key in `.env`. Git ignores this file; never commit it.

```bash
uv run 01_starter_agent/agent.py
```

## Status of the code
Calls that failed with `openai-agents` 0.30.0 (the version in `uv.lock`) have been fixed and checked with the mypy type checker. The examples have not been run against the OpenAI API, so model names, account access and audio devices are untested.

## ⚠️ Terms of use
This course is a personal side project that I build on my own.

You're welcome to read it and learn from it, for **educational purposes only**. **Please don't reuse or sell my work without my written permission.** My writing, course material and code changes are © Sima Banijamali, all rights reserved. Third-party code keeps its own license (see Credits and license).

## Credits and license
The examples are adapted from the [OpenAI SDK crash course](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/76363247e13628b41ef4e348cdab52ccdbc1177b/ai_agent_framework_crash_course/openai_sdk_crash_course) in Shubham Saboo's `awesome-llm-apps`, under the [Apache License 2.0](./LICENSE). Changes: files renamed and reorganized, section comments added, `.env` loading added, run blocks added where missing, broken calls fixed, and in one example the tools merged into the agent file.
