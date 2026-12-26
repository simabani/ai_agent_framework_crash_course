# UNIT 2. FRAMEWORKS FOR AI AGENTS

**`Frameworks for AI Agents`**

## UNIT 2.1 THE PYDANTIC AI FRAMEWORK

> **How this course works:** Instead of jumping between random toy examples, we will build **one realistic project** from start to finish:
>
> ### Running Project: **Company HelpDesk Assistant**
> Employees at a fictional company  message this assistant with questions like:
> - *"My VPN keeps disconnecting — how do I fix it?"*
> - *"How many vacation days do I have left?"*
> - *"My laptop screen cracked, can you open a ticket?"*
>
> Every lesson adds **one new Pydantic AI concept** to this exact same assistant so you can see *why* the feature exists, *what* problem it solves, and *how* the code runs.

### Course Syllabus

| # | Lesson | What We Add to the HelpDesk Assistant |
| :- | :----- | :------------------------------------ |
| 1 | [Introduction to Pydantic AI](#1-introduction-to-pydantic-ai) | A bare-bones chatbot that answers an employee question |
| 2 | [Why use Pydantic AI?](#2-why-use-pydantic-ai) | Understand the 3 problems plain LLM calls fail at |
| 3 | [Quick Quiz 1](#3-quick-quiz-1) | Check the basics |
| 4 | [Building Typed Agents](#4-building-typed-agents) | Return a structured ticket decision (`HelpDeskReply`) + know *who* is asking |
| 5 | [Structured Actions vs. Code Mode](#5-structured-actions-vs-code-mode) | How the LLM safely asks Python to do work |
| 6 | [Tools, Toolsets & Capabilities](#6-tools-toolsets--capabilities) | Let the bot look up real PTO balances and create IT tickets |
| 7 | [Retrieval Agents (RAG)](#7-retrieval-agents-rag) | Let the bot search internal company docs and cite them |
| 8 | [Quick Quiz 2](#8-quick-quiz-2) | Check tools, context & RAG |
| 9 | [Multi-Agent Systems & Workflows](#9-multi-agent-systems--workflows) | Split into specialized **IT** and **HR** sub-agents |
| 10 | [Multimodal, Realtime Voice & Production](#10-multimodal-realtime-voice--production) | How companies run this reliably (voice, durability, tracing, tests) |
| 11 | [Final Quiz](#11-final-quiz) | Full recap |
| 12 | [Conclusion & Next Steps](#12-conclusion--next-steps) | How to read your company's real Pydantic AI codebase |

---

## Before You Start: Setup (2 minutes)

Since you have `uv` installed on macOS, create a folder for this course:

```bash
mkdir -p ~/pydantic-ai-course && cd ~/pydantic-ai-course
uv init
uv add pydantic-ai
```

To run any file you save inside `~/pydantic-ai-course`, use:

```bash
export OPENAI_API_KEY="sk-..."   # or ANTHROPIC_API_KEY / GEMINI_API_KEY
uv run lesson1.py
```

*(Swap the model string like `'openai:gpt-4o-mini'`, `'anthropic:claude-sonnet-4-5'`, or `'google:gemini-2.5-flash'` to match whichever API key your company gives you.)*

---

## 1. Introduction to Pydantic AI

### What is an "AI agent"?
A regular LLM call just predicts text: you send a prompt, you get a string back.

An **agent** wraps an LLM in a Python loop that can:
1. Follow **instructions** (who it is and how to behave),
2. **Call Python functions ("tools")** to read real data or take actions, and
3. **Return validated, structured Python data** your app can actually use.

**Pydantic AI** is the Python library that lets you build that loop with normal Python types and classes.

### Use Case: Step 1 — A Simple HelpDesk Chatbot
Before adding tools or databases, let's build the simplest possible HelpDesk Assistant: an employee asks a question, and the bot replies in plain text.

**Save as `lesson1.py`:**

```python
from pydantic_ai import Agent

# 1. Create the agent with a model and instructions.
helpdesk = Agent(
    'openai:gpt-4o-mini',
    instructions=(
        'You are the friendly IT helpdesk assistant for internal employees. '
        'Give short, practical answers. If you do not know company-specific '
        'data (like someone\'s PTO balance), say so honestly.'
    ),
)

# 2. Send an employee's question to the agent.
result = helpdesk.run_sync('My laptop is slow after an update. What should I try first?')

# 3. Print the reply.
print(result.output)
```

**What happens when you run it:**
1. Pydantic AI sends your `instructions` + the user message to `gpt-4o-mini`.
2. The model replies with plain text.
3. `result.output` contains that string.

**What the output looks like (yours will differ):**
```text
Start by restarting your laptop... If the problem persists, try the following:

1. **Check for background processes**: Open Task Manager (Ctrl + Shift + Esc)...
2. **Free up disk space**: Delete unnecessary files or run Disk Cleanup.
3. **Update drivers**: ...
4. **Run a virus scan**: ...
```

> [!WARNING]
> Your answer will have a different number of steps, different formatting, and may assume Windows even if you're on a Mac. That's because the instructions only say "short, practical answers", so the model decides the length, format, and operating system itself. Try tightening the instructions (e.g. "The employee uses macOS. Reply with exactly 3 numbered steps in plain text, no markdown."), and you'll see that prompts help but still don't *guarantee* a structure. That's the problem Lesson 4 solves.

> [!NOTE]
> Notice the big limitation already: if the employee asks *"How many vacation days do I have left?"*, this agent **has no way to know** because it can't read company data or call your internal systems yet. We'll fix that in Lessons 4–7.

---

## 2. Why use Pydantic AI?

Imagine you tried to run `lesson1.py` inside a real company app (like Slack or an internal web portal). Three things break fast with plain text LLM calls:

| Real-World Problem | What goes wrong without Pydantic AI | How Pydantic AI solves it |
| :----------------- | :---------------------------------- | :----------------------- |
| **1. Unpredictable output** | Your app needs `{category, urgent, reply}` to route a ticket, but the LLM sometimes returns prose or broken JSON. | Pass `output_type=YourPydanticModel`. Pydantic validates the answer and makes the LLM retry if it's wrong. |
| **2. Passing user/DB context** | Every user is different (*Alice* vs *Bob*). You don't want to hardcode DB connections globally or let the LLM guess `user_id`. | Pass `deps_type=UserSession` into the agent. Your Python code injects the real logged-in user and DB client safely. |
| **3. Vendor lock-in** | Today you use OpenAI; next month your company switches to Anthropic or Gemini. | Swap **one string** (`'openai:...'` → `'anthropic:...'`) — the rest of your code stays the same. |

### The Bigger Picture (Optional Tools You'll Hear Mentioned)
When your company talks about "Pydantic AI," they usually mean the core library plus a few sibling tools:
- **Pydantic AI** — the agent itself (this course focuses here).
- **Pydantic AI Harness** — pre-built add-ons for advanced agents (sub-agents, memory, saving progress).
- **Pydantic Evals** — automated tests to grade if your agent gives good answers.
- **Pydantic Graph** — step-by-step workflows when you don't want an LLM deciding the flow.
- **Logfire** — a dashboard to inspect every prompt, tool call, latency, and cost (via OpenTelemetry).

---

## 3. Quick Quiz 1

**Q1.** What does `helpdesk.run_sync(...)` return?
<details>
<summary>Show answer</summary>

A run result object whose `.output` attribute holds the agent's final answer (a `str` in Lesson 1, or a validated Pydantic object once you set `output_type`).
</details>

**Q2.** In `lesson1.py`, why can't the assistant tell Alice how many vacation days she has?
<details>
<summary>Show answer</summary>

It only has static instructions and no **tools** or **dependencies** connecting it to company data.
</details>

**Q3.** How do you switch the same agent from OpenAI to Anthropic?
<details>
<summary>Show answer</summary>

Change the model string passed to `Agent(...)` (e.g. `'openai:gpt-4o-mini'` → `'anthropic:claude-sonnet-4-5'`).
</details>

---

## 4. Building Typed Agents

### Use Case: Step 2 — Routing the Employee's Message Properly
In real life, a helpdesk app doesn't just display text — it also needs to decide:
- Which **team** should see this (`it`, `hr`, or `general`)?
- Should it **open a ticket** (`needs_ticket: True/False`)?
- Is it **urgent**?
- What **reply** should we show the employee?

If we ask the LLM for plain text, our app can't reliably run `if reply.needs_ticket:`.
So we give the agent a **Pydantic `BaseModel` as `output_type`**.

**And** we want the agent to know *who* is asking (Alice, Engineering) without putting her info inside the global prompt. That's what **`deps_type`** (*dependencies*) is for — it's just the data your Python code hands into the agent for *this specific run*.

**Save as `lesson4.py`:**

```python
from dataclasses import dataclass
from typing import Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


# 1. What OUR code passes IN for the current user (dependencies)
@dataclass
class EmployeeSession:
    employee_id: str
    name: str
    department: str


# 2. What the LLM MUST return OUT (structured output)
class HelpDeskReply(BaseModel):
    team: Literal['it', 'hr', 'general']
    needs_ticket: bool = Field(description='True if a human needs to take action')
    reply: str = Field(description='Friendly message shown to the employee')


# 3. Build the typed agent
helpdesk = Agent(
    'openai:gpt-4o-mini',
    deps_type=EmployeeSession,
    output_type=HelpDeskReply,
    instructions=(
        'You are the Employee IT & HR HelpDesk assistant. '
        'Route the request to the right team and decide if a ticket is needed.'
    ),
)


# 4. Dynamic instructions: inject who is currently logged in
@helpdesk.instructions
def who_is_asking(ctx: RunContext[EmployeeSession]) -> str:
    return (
        f'The employee asking is {ctx.deps.name} '
        f'(ID: {ctx.deps.employee_id}, Dept: {ctx.deps.department}).'
    )


# 5. Run it for Alice
alice = EmployeeSession(employee_id='E-104', name='Alice', department='Engineering')
result = helpdesk.run_sync('My laptop screen just cracked!', deps=alice)

# Because output_type=HelpDeskReply, these are guaranteed real Python fields:
print('Team:', result.output.team)
print('Needs ticket:', result.output.needs_ticket)
print('Reply:', result.output.reply)
```

**What happens step by step:**
1. You pass `deps=alice` into `run_sync(...)`.
2. Before calling the LLM, Pydantic AI runs `who_is_asking(ctx)` where `ctx.deps` is `alice`, adding her name/department to the instructions.
3. The LLM is forced to return data matching `HelpDeskReply`.
4. Pydantic validates it (e.g., `team` *must* be `'it'`, `'hr'`, or `'general'`). If the LLM messes up, Pydantic AI sends the error back so the LLM retries.

**Example output:**
```text
Team: it
Needs ticket: True
Reply: Sorry to hear that, Alice! I'll route this to IT so we can get your laptop screen repaired or replaced.
```

> [!TIP]
> **This is what "typed agent" means in practice:**
> - **In:** `EmployeeSession` (`deps_type`)
> - **Out:** `HelpDeskReply` (`output_type`)
> - **Bonus:** Your IDE autocomplete knows `result.output.needs_ticket` is a `bool`!

---

## 5. Structured Actions vs. Code Mode

In the *smolagents* course, you learn about two ways an agent can take actions:
1. **JSON tool calls** (the LLM asks Python: *"call function `get_pto_balance` with `{}`"*)
2. **Code snippets** (the LLM writes a small Python script and a sandbox runs it)

### How Pydantic AI thinks about this

```mermaid
flowchart LR
    Q["Employee asks:<br/>'How many PTO days<br/>do I have left?'"] --> LLM["LLM"]
    LLM -->|"Default: Structured Tool Call"| T["Calls Python function:<br/>get_pto_balance()"]
    T -->|"Returns: 12"| LLM
    LLM -->|"Final Output (HelpDeskReply)"| Out["team='hr'<br/>needs_ticket=False<br/>reply='You have 12 days left.'"]
```

- **Default (95% of company apps):** Pydantic AI uses **structured tool calls**. Your Python functions stay in *your* codebase, the LLM only chooses *which* function to call and with *what* validated arguments.
  - **Why companies prefer it:** Safe (the LLM cannot run arbitrary code on your servers), easy to log, easy to test.
- **When you actually need generated code (`Code Mode` / Monty):** If you're building an agent that writes data-analysis scripts or chains many calls inside loops, Pydantic AI offers [Code Mode](https://pydantic.dev/docs/ai/harness/code-mode/) using **Monty** (a sandboxed Python runner).

For our HelpDesk Assistant, structured tool calls are the right, safe choice.

---

## 6. Tools, Toolsets & Capabilities

### Use Case: Step 3 — Look Up Real PTO & Create Real Tickets
Right now, our HelpDesk Assistant can *route* Alice's question, but it still can't:
1. **Check** Alice's real vacation balance in HR's system.
2. **Create** an actual IT ticket when her laptop breaks.

We give it those abilities by attaching **tools** (normal Python functions with `@helpdesk.tool`).

**Save as `lesson6.py`:**

```python
from dataclasses import dataclass, field
from typing import Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


# A fake company backend so you can run this right now without a real DB
class FakeCompanyDB:
    def __init__(self):
        self.pto_days = {'E-104': 12, 'E-209': 5}
        self.tickets: list[dict] = []

    def get_pto(self, employee_id: str) -> int:
        return self.pto_days.get(employee_id, 0)

    def create_ticket(self, employee_id: str, team: str, summary: str) -> str:
        ticket_id = f'TKT-{len(self.tickets) + 1001}'
        self.tickets.append({'id': ticket_id, 'employee_id': employee_id, 'team': team, 'summary': summary})
        return ticket_id


@dataclass
class EmployeeSession:
    employee_id: str
    name: str
    db: FakeCompanyDB = field(default_factory=FakeCompanyDB)


class HelpDeskReply(BaseModel):
    team: Literal['it', 'hr', 'general']
    ticket_id: str | None = Field(default=None, description='Ticket ID if one was created')
    reply: str


helpdesk = Agent(
    'openai:gpt-4o-mini',
    deps_type=EmployeeSession,
    output_type=HelpDeskReply,
    instructions=(
        'You are the Employee IT & HR HelpDesk assistant. '
        'Use tools to check PTO or create tickets — never guess data.'
    ),
)


# Tool 1: Needs ctx.deps because it looks up THIS employee's PTO
@helpdesk.tool
def check_my_pto(ctx: RunContext[EmployeeSession]) -> int:
    """Return the remaining PTO (vacation) days for the logged-in employee."""
    return ctx.deps.db.get_pto(ctx.deps.employee_id)


# Tool 2: Creates a real ticket in the DB
@helpdesk.tool
def open_ticket(
    ctx: RunContext[EmployeeSession],
    team: Literal['it', 'hr'],
    summary: str,
) -> str:
    """Create a support ticket for the logged-in employee and return its ID."""
    return ctx.deps.db.create_ticket(ctx.deps.employee_id, team, summary)


# Tool 3: Pure helper (doesn't need ctx.deps) -> use @tool_plain
@helpdesk.tool_plain
def office_wifi_network() -> str:
    """Return the name of the corporate guest Wi-Fi network."""
    return 'Corp-Guest'


# Try both questions!
db = FakeCompanyDB()
alice = EmployeeSession(employee_id='E-104', name='Alice', db=db)

res1 = helpdesk.run_sync('How many vacation days do I have left?', deps=alice)
print('PTO question:', res1.output)

res2 = helpdesk.run_sync('My laptop screen cracked, please open a ticket.', deps=alice)
print('Ticket question:', res2.output)
print('Saved in DB:', db.tickets)
```

**Notice two huge security & design wins here:**
1. **`@helpdesk.tool` vs `@helpdesk.tool_plain`:**
   - Use `@helpdesk.tool` when the function needs `ctx.deps` (user ID, DB client, permissions).
   - Use `@helpdesk.tool_plain` when it doesn't (static helpers like `office_wifi_network()`).
2. **Alice cannot spy on Bob's PTO:** `employee_id` comes from `ctx.deps` (set by *your* backend), **not** from an argument the LLM fills in. Even if Alice asks *"What is E-209's PTO?"*, the tool only ever queries `ctx.deps.employee_id`.
3. **Docstrings matter:** The LLM reads the docstring (`"""Return the remaining PTO..."""`) and type hints (`Literal['it', 'hr']`) to decide *when* and *how* to call each tool.

### What are `Capabilities` and `Toolsets`?
Once your company's agent has 20+ tools, putting every `@helpdesk.tool` in one giant file gets messy.
- A **Capability** is simply a reusable bundle of related instructions + tools (for example, an `hr_capability` with PTO tools and an `it_capability` with ticket/VPN tools) that you can plug into *multiple* agents via `capabilities=[hr_capability, it_capability]`.
- An **MCP server** (Model Context Protocol) lets you plug in tools hosted by another team/service with one line.

---

## 7. Retrieval Agents (RAG)

### Use Case: Step 4 — Answering From Internal Company Docs (with Citations)
Employees often ask policy questions like *"How do I fix a VPN error?"* or *"What is the expense limit for meals?"*.
You can't paste the entire company wiki into the instructions — it's too big and changes constantly.

**RAG (Retrieval-Augmented Generation)** just means: **give the agent a `search_docs` tool**, so it looks up the relevant doc snippets before answering.

**Save as `lesson7.py`:**

```python
from dataclasses import dataclass
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

# Toy internal wiki (in real life this is Postgres/pgvector, Elasticsearch, etc.)
COMPANY_DOCS = [
    {'id': 'IT-01', 'text': 'VPN disconnecting: update Cisco AnyConnect to v5.2 and reconnect to eu-west.'},
    {'id': 'IT-02', 'text': 'Password reset: visit id.corp.internal and click Reset via Okta.'},
    {'id': 'HR-05', 'text': 'Meal expenses: up to $75/day while traveling. Submit receipts in Expensify.'},
]


@dataclass
class DocsDeps:
    docs: list[dict]


class CitedAnswer(BaseModel):
    answer: str
    sources: list[str] = Field(description='Doc IDs used to answer, e.g. ["IT-01"]')


rag_helpdesk = Agent(
    'openai:gpt-4o-mini',
    deps_type=DocsDeps,
    output_type=CitedAnswer,
    instructions=(
        'Answer internal company policy questions ONLY using results from search_docs. '
        'Always include the exact doc IDs in sources. '
        'If nothing matches, say you could not find a policy.'
    ),
)


@rag_helpdesk.tool
def search_docs(ctx: RunContext[DocsDeps], query: str) -> list[dict]:
    """Search internal company docs by matching words in the query."""
    words = [w for w in query.lower().split() if len(w) >= 3]
    print(f'  [tool called] search_docs(query={query!r})')
    return [
        d for d in ctx.deps.docs
        if any(w in d['text'].lower() for w in words)
    ]


result = rag_helpdesk.run_sync(
    'How much can I spend on meals when traveling?',
    deps=DocsDeps(docs=COMPANY_DOCS),
)
print('Answer:', result.output.answer)
print('Sources:', result.output.sources)
```

**Example output:**
```text
Answer: You can spend up to $75 per day on meals while traveling. Remember to submit your receipts in Expensify.
Sources: ['HR-05']
```

That's literally what a RAG agent is in Pydantic AI: a search tool + instructions to cite + a typed `sources: list[str]` output.

---

## 8. Quick Quiz 2

**Q1.** In `lesson6.py`, why is `employee_id` read from `ctx.deps` instead of being a parameter of `check_my_pto(employee_id: str)`?
<details>
<summary>Show answer</summary>

For security! If `employee_id` were a tool parameter, the LLM (or a prompt injection) could pass someone else's ID. Reading it from `ctx.deps` guarantees the tool only ever queries the logged-in user.
</details>

**Q2.** When should you use `@agent.tool_plain` instead of `@agent.tool`?
<details>
<summary>Show answer</summary>

When the tool does **not** need `RunContext` (`ctx.deps`).
</details>

**Q3.** What makes a "Retrieval Agent (RAG)" work in Pydantic AI?
<details>
<summary>Show answer</summary>

A search tool that queries your docs/database and returns matching snippets to the LLM, combined with instructions to ground the answer and return citations in `output_type`.
</details>

---

## 9. Multi-Agent Systems & Workflows

### Use Case: Step 5 — One Front-Desk Router, Two Specialists
Suppose your company's HelpDesk grows huge:
- The **IT Agent** has 15 tools (VPN, Okta, laptops, Slack, GitHub...).
- The **HR Agent** has 15 tools (PTO, payroll, benefits, expenses...).

If you dump all 30 tools and instructions into *one* agent, it gets expensive and confused.
Instead, you give a **Front-Desk Router** agent the `SubAgents` capability (from `pydantic-ai-harness`). It delegates each task to the right specialist:

```mermaid
flowchart LR
    User["Employee"] --> Router["Front-Desk Agent"]
    Router -->|"delegate_task('it', ...)"| IT["IT Specialist<br/>(own tools & history)"]
    Router -->|"delegate_task('hr', ...)"| HR["HR Specialist<br/>(own tools & history)"]
    IT -->|"returns answer"| Router
    HR -->|"returns answer"| Router
    Router --> User
```

**Install the harness extra if you want to run this:**
```bash
uv add pydantic-ai-harness
```

**Save as `lesson9.py`:**

```python
from pydantic_ai import Agent
from pydantic_ai_harness import SubAgent, SubAgents

it_agent = Agent(
    'openai:gpt-4o-mini',
    name='it',
    description='Handles laptops, VPN, Wi-Fi, passwords, and IT tickets.',
    instructions='You are Enterprise IT support. Be concise and practical.',
)

hr_agent = Agent(
    'openai:gpt-4o-mini',
    name='hr',
    description='Handles PTO, payroll, benefits, and travel expense policy.',
    instructions='You are Enterprise HR support. Be warm and accurate.',
)

front_desk = Agent(
    'openai:gpt-4o-mini',
    instructions=(
        'You are the Employee IT & HR HelpDesk front desk. '
        'Delegate the employee question to either the `it` or `hr` specialist, '
        'then reply clearly with their answer.'
    ),
    capabilities=[SubAgents([SubAgent(it_agent), SubAgent(hr_agent)])],
)

result = front_desk.run_sync('My VPN keeps dropping every 10 minutes.')
print(result.output)
```

> [!NOTE]
> Each sub-agent runs in its **own clean conversation**, so the front-desk agent doesn't get cluttered with all of IT's intermediate tool calls.
>
> **Alternative:** If you want *your Python code* (not an LLM) to control the exact step-by-step flow (e.g., *Step 1: classify → Step 2: if IT, call IT agent → Step 3: log to DB*), use **[Pydantic Graph](https://pydantic.dev/docs/ai/graph/graph/)**.

---

## 10. Multimodal, Realtime Voice & Production

Once your HelpDesk Assistant works locally, here are the four features you'll see in a real company codebase:

1. **Multimodal & Voice:**
   - Employees can send a screenshot of an error message (image input).
   - You can attach the same agent and tools to a live voice call via `agent.realtime(...).session()` (OpenAI Realtime / Gemini Live).
2. **Saving progress & surviving crashes (Durability):**
   - `StepPersistence` (from Harness) saves progress after each step so you can pause/resume a conversation.
   - Durable execution engines like **Temporal**, **DBOS**, or **Prefect** let long background agent runs recover even if a server restarts mid-step.
3. **Observability (`Logfire` / OpenTelemetry):**
   - Shows you a timeline of every question: which tools the LLM called, what arguments it passed, how long it took, and how much it cost.
4. **Testing & Evals:**
   - Because `deps` are injected, unit tests pass `FakeCompanyDB()` instead of the real database.
   - You can also swap the model to `TestModel` (no API cost!) in CI tests, and use **Pydantic Evals** to score answer quality over a list of test questions.

---

## 11. Final Quiz

**Q1.** In our HelpDesk project, what are the 3 core things `Agent(model, deps_type=..., output_type=..., instructions=...)` gives you?
<details>
<summary>Show answer</summary>

1. Which LLM to use (`model`),
2. What data your code passes *in* per user/run (`deps_type` via `ctx.deps`), and
3. What validated Python shape the LLM *must* return *out* (`output_type`).
</details>

**Q2.** How does Pydantic AI reduce hallucinations when answering company policy questions?
<details>
<summary>Show answer</summary>

Give it a `search_docs` tool (RAG), instruct it to only answer from those results, and require `sources: list[str]` in `output_type`.
</details>

**Q3.** When should you split one agent into `SubAgents`?
<details>
<summary>Show answer</summary>

When a single agent accumulates too many tools/instructions (e.g., IT + HR) and starts getting confused or burning too much context.
</details>

**Q4.** How do you test a Pydantic AI agent without hitting your real production database?
<details>
<summary>Show answer</summary>

Pass a fake/in-memory object (like `FakeCompanyDB`) in `deps=...` (and optionally use `TestModel` to avoid real LLM calls).
</details>

---

## 12. Conclusion & How to Read Your Company's Code

When you open a Pydantic AI file at work tomorrow, read it in this exact order — it will make sense immediately:

1. **Find the `output_type` class (`BaseModel`)** → *"Aha, this is what the agent is trying to produce."*
2. **Find the `deps_type` class (`dataclass`)** → *"Aha, this is what data/clients our app hands into the agent."*
3. **Find the `@agent.tool` functions** → *"Aha, these are the actions/lookups the LLM is allowed to call."*
4. **Find `Agent(...)`** → *"Aha, this wires the model, instructions, capabilities/sub-agents together."*
5. **Find `.run(...)` or `.run_sync(...)`** → *"Aha, this is where a real user request actually triggers it."*

### Next Steps
- Official docs: [Overview](https://pydantic.dev/docs/ai/overview/) · [Agents](https://pydantic.dev/docs/ai/core-concepts/agent/) · [Function Tools](https://pydantic.dev/docs/ai/tools-toolsets/tools/) · [Sub-agents](https://pydantic.dev/docs/ai/harness/subagents/) · [Pydantic Graph](https://pydantic.dev/docs/ai/graph/graph/) · [Logfire](https://pydantic.dev/docs/ai/integrations/logfire/)
- **Try modifying `lesson6.py`:** Add a new employee to `FakeCompanyDB`, or add a `check_my_tickets(ctx)` tool so Alice can ask *"What tickets do I have open?"*.

---

## Author

**Sima Banijamali** — Product Leader focused on agentic SaaS and 0 → 1 AI products.

- **LinkedIn:** [linkedin.com/in/simaban](https://www.linkedin.com/in/simaban/)
- **Portfolio:** [simabani.lovable.app](https://simabani.lovable.app/)
- **GitHub:** [@simabani](https://github.com/simabani)
