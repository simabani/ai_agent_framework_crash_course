# [![AI Agent Framework Crash Course](./docs/banner.svg)](./docs/banner.svg)

A practical, code-first crash course on building, governing, and evaluating production AI agents, covering two frameworks:

| Framework | What's inside | Status |
|---|---|---|
| **[Pydantic AI](https://pydantic.dev/docs/ai/overview/)** | [Two role-tailored tracks](#-choose-your-track-pydantic-ai) with runnable labs | Available |
| **[OpenAI Agents SDK](./openai_agents/README.md)** | 11 modules with examples, from starter agent to voice | Available |

**100% free and runnable.** Pick your track and build a working agent in minutes.

[🚀 Start in 60 seconds](#-start-in-60-seconds) · [🧭 Choose your track](#-choose-your-track-pydantic-ai) · [🤖 OpenAI Agents SDK](./openai_agents/README.md)

---

## 🚀 Start in 60 seconds

```bash
git clone https://github.com/simabani/ai_agent_framework_crash_course.git
cd ai_agent_framework_crash_course
uv sync
export OPENAI_API_KEY="sk-..."
export PYDANTIC_AI_NO_BANNER=1

# Jump straight into Interactive Lab 2 (Tools, RAG & Human-in-the-Loop Gate):
uv run pydantic_ai/ai_pm_and_fdpm_track/labs/lab2_shipment_claims_rag_hitl.py
```

---

## 🧭 Choose your track (Pydantic AI)

### 🛠️ Track 1 — [Engineering & Builder Track](./pydantic_ai/engineering_track/COURSE.md) *(~90 min)*
Build one cohesive **Company HelpDesk Assistant** across 12 bite-sized lessons instead of disconnected toy snippets:
- **Lessons 1–4:** First agent, why plain prompts drift, and typed contracts (`deps_type` + `output_type`)
- **Lessons 5–7:** Structured tool calls vs. sandboxed Code Mode (`Monty`), function tools, and cited policy RAG
- **Lessons 9–12:** Splitting into `SubAgents`, durability/observability, and reading production codebases
- **Runnable scripts:** [`pydantic_ai/engineering_track/examples/`](./pydantic_ai/engineering_track/examples)

### 🎯 Track 2 — [AI PM & Forward Deployment PM Track (Interactive)](./pydantic_ai/ai_pm_and_fdpm_track/COURSE.md) *(~60–75 min)*
Scope, govern, red-team, and evaluate an enterprise **B2B Logistics Support & Claims Agent** across **4 live CLI labs**:
- **[Lab 1 (`lab1_support_contract.py`)](./pydantic_ai/ai_pm_and_fdpm_track/labs/lab1_support_contract.py):** Simulate customer tenant logins (`deps`) and test escalation contracts (`SupportDecision`)
- **[Lab 2 (`lab2_shipment_claims_rag_hitl.py`)](./pydantic_ai/ai_pm_and_fdpm_track/labs/lab2_shipment_claims_rag_hitl.py):** Attempt cross-tenant prompt injection, run cited SLA RAG, and act as the Human Supervisor on `$50+` refunds
- **[Lab 3 (`lab3_tracking_claims_orchestrator.py`)](./pydantic_ai/ai_pm_and_fdpm_track/labs/lab3_tracking_claims_orchestrator.py):** Measure real single- vs. multi-agent latency on compound cross-domain questions
- **[Lab 4 (`lab4_claims_go_live_evals.py`)](./pydantic_ai/ai_pm_and_fdpm_track/labs/lab4_claims_go_live_evals.py):** Run a 5-case `pydantic-evals` golden scorecard + live red-team loop

---

## ⚠️ Terms of use
This course is a personal side project that I build on my own.

You're welcome to read it and learn from it, for **educational purposes only**. **Please don't reuse or sell my work without my written permission.** My writing, course material and code changes are © Sima Banijamali, all rights reserved. Third-party code keeps its own license (see the [OpenAI Agents SDK credits](./openai_agents/README.md#credits-and-license)).

## 👩‍💻 Built by Sima Banijamali

Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)
