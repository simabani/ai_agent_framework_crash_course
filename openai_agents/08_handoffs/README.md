👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 8. Handoffs

[Course overview](../README.md)

## Goal
Transfer a conversation from one agent to another.

## What you'll learn
- List specialists in `handoffs=[...]`
- Customize with `handoff()`: name, callback and typed input

## Key takeaways
- A handoff moves control to the other agent.
- With agents as tools, the caller keeps control.
- Routing rules written in a prompt are guidance, not enforcement.

## Examples

### Basic handoffs
**What it does:** A front desk that routes billing and technical problems to specialists and answers general questions itself.

Run from the `openai_agents` folder:
```bash
uv run 08_handoffs/basic_handoffs.py
```

**Code:** [`basic_handoffs.py`](./basic_handoffs.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, handoff
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
import asyncio

# 2. Two specialists
# Create specialized agents
billing_agent = Agent(
    name="Billing Agent",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are a billing specialist. Help customers with:
    - Payment issues and billing questions
    - Subscription management and upgrades
    - Invoice and receipt requests
    - Refund processing
    
    Be helpful and provide specific billing assistance.
    """
)

technical_agent = Agent(
    name="Technical Support Agent", 
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are a technical support specialist. Help customers with:
    - App crashes and technical issues
    - Account access problems
    - Feature usage and troubleshooting
    - Bug reports and technical questions
    
    Provide clear technical guidance and solutions.
    """
)

# 3. Triage agent; handoffs lets it transfer the chat
# Create triage agent with handoffs
root_agent = Agent(
    name="Customer Service Triage Agent",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are a customer service triage agent. Your job is to:
    
    1. Understand the customer's issue
    2. Determine which specialist can best help them
    3. Transfer them to the appropriate agent using handoff tools
    
    Available specialists:
    - Billing Agent: For payment, subscription, billing, and refund issues
    - Technical Support Agent: For app problems, technical issues, and troubleshooting
    
    If the issue is clearly billing-related, transfer to Billing Agent.
    If the issue is clearly technical, transfer to Technical Support Agent.
    If you can handle it yourself (general questions), do so.
    """,
    handoffs=[billing_agent, technical_agent]  # Creates handoff tools automatically
)

# Example usage
# 4. Two test messages
async def main():
    print("🤝 OpenAI Agents SDK - Basic Handoffs")
    print("=" * 50)
    
    # Test billing handoff
    print("=== Billing Handoff Example ===")
    result = await Runner.run(
        root_agent,
        "Hi, I was charged twice for my subscription this month. Can you help me get a refund?"
    )
    print(f"Response: {result.final_output}")
    
    # Test technical handoff
    print("\n=== Technical Support Handoff Example ===")
    result = await Runner.run(
        root_agent,
        "My app keeps crashing when I try to upload photos. This has been happening for 3 days."
    )
    print(f"Response: {result.final_output}")
    
    print("\n✅ Basic handoffs tutorial complete!")

if __name__ == "__main__":
    asyncio.run(main())
```

### Advanced handoffs
**What it does:** Escalates an angry customer with a reason, priority and customer ID, and prints an alert.

> **Known issue:** `handoff_filters` is imported but unused. No human is actually contacted.

Run from the `openai_agents` folder:
```bash
uv run 08_handoffs/advanced_handoffs.py
```

**Code:** [`advanced_handoffs.py`](./advanced_handoffs.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, handoff, RunContextWrapper
from agents.extensions import handoff_filters
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from pydantic import BaseModel
import asyncio

# 2. Facts required to escalate
# Define structured input for escalation handoff
class EscalationData(BaseModel):
    reason: str
    priority: str
    customer_id: str

# 3. Escalation specialist
# Create specialized agents
escalation_agent = Agent(
    name="Escalation Agent",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You handle escalated customer issues. You have access to additional tools and authority
    to resolve complex problems that first-level support cannot handle.
    """
)

# 4. Alert that runs on escalation
# Callback function for escalation tracking
async def on_escalation_handoff(ctx: RunContextWrapper[None], input_data: EscalationData):
    """Callback executed when escalation handoff is triggered"""
    print(f"🚨 ESCALATION ALERT:")
    print(f"   Reason: {input_data.reason}")
    print(f"   Priority: {input_data.priority}")
    print(f"   Customer ID: {input_data.customer_id}")

# 5. Custom handoff with required inputs
# Create advanced handoff with custom configuration
escalation_handoff = handoff(
    agent=escalation_agent,
    tool_name_override="escalate_to_manager",
    tool_description_override="Escalate complex issues that require manager intervention",
    on_handoff=on_escalation_handoff,
    input_type=EscalationData  # Structured input required
)

# 6. Triage rules (prompt only, not enforced in code)
# Advanced triage agent
root_agent = Agent(
    name="Advanced Triage Agent",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are an advanced customer service agent with escalation capabilities.
    
    Handle most issues yourself, but use escalations for:
    - Angry customers or complex complaints
    - Issues requiring refunds > $100
    - Technical problems you cannot resolve
    
    When escalating, provide reason, priority (low/medium/high), and customer_id.
    """,
    handoffs=[escalation_handoff]
)

# Example usage
# 7. Test with an angry customer
async def main():
    print("⚡ OpenAI Agents SDK - Advanced Handoffs")
    print("=" * 50)
    
    # Test escalation with structured input
    print("=== Escalation with Structured Input ===")
    result = await Runner.run(
        root_agent,
        """I am absolutely furious! Your service has been down for 3 days and I've lost thousands 
        of dollars in business. I want a full refund of my annual subscription ($299) and 
        compensation for my losses. My customer ID is CUST-789123."""
    )
    print(f"Response: {result.final_output}")
    
    print("\n✅ Advanced handoffs tutorial complete!")

if __name__ == "__main__":
    asyncio.run(main())
```
