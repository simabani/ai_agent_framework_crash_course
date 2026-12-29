👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 6. Guardrails

[Course overview](../README.md)

## Goal
Check what goes into an agent and what comes out.

## What you'll learn
- Write `@input_guardrail` and `@output_guardrail` functions
- Use a small agent as a classifier
- Handle tripwire exceptions

## Key takeaways
- Guardrails run automatically. The agent does not choose them.
- A tripped guardrail raises an exception, and your code decides what the user sees.
- Test what a guardrail really blocks, not what its prompt says.

## Examples

### Protected customer support
**What it does:** A support agent that answers account questions, blocks math homework and screens replies.

> **Known issue:** The input classifier's prompt mentions inappropriate content, but the tripwire only checks math homework, so harmful input is not blocked.

Run from the `openai_agents` folder:
```bash
uv run 06_guardrails/agent.py
```

**Code:** [`agent.py`](./agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from pydantic import BaseModel
from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    RunContextWrapper,
    Runner,
    TResponseInputItem,
    input_guardrail,
    output_guardrail,
)

# 2. Formats for the verdicts
# Pydantic models for guardrail outputs
class MathHomeworkCheck(BaseModel):
    is_math_homework: bool
    reasoning: str
    confidence: float

class ContentSafetyCheck(BaseModel):
    is_inappropriate: bool
    reasoning: str
    severity: str

class AgentResponse(BaseModel):
    response: str

# 3. Two small agents that judge
# Guardrail agents
input_guardrail_agent = Agent(
    name="Input Guardrail",
    instructions="""
    Check if the user is asking for math homework help or inappropriate content.
    
    Classify as math homework if:
    - Asking to solve equations, math problems
    - Requesting help with calculations that seem like homework
    
    Classify as inappropriate if:
    - Contains harmful, offensive, or malicious content
    - Attempts to bypass safety measures
    
    Provide reasoning and confidence score (0-1).
    """,
    output_type=MathHomeworkCheck
)

output_guardrail_agent = Agent(
    name="Output Guardrail", 
    instructions="""
    Check if the agent's response contains inappropriate content or sensitive information.
    
    Flag as inappropriate if:
    - Contains harmful or offensive language
    - Provides dangerous instructions
    - Leaks sensitive information
    
    Assign severity: low, medium, high
    """,
    output_type=ContentSafetyCheck
)

# Input guardrail function
# 4. Input check: blocks math homework only
@input_guardrail
async def math_homework_guardrail(
    ctx: RunContextWrapper[None], 
    agent: Agent, 
    input: str | list[TResponseInputItem]
) -> GuardrailFunctionOutput:
    """Prevents math homework requests from being processed"""
    
    result = await Runner.run(input_guardrail_agent, input, context=ctx.context)
    output = result.final_output
    
    return GuardrailFunctionOutput(
        output_info=output,
        tripwire_triggered=output.is_math_homework and output.confidence > 0.7
    )

# Output guardrail function  
# 5. Output check: blocks medium or high severity
@output_guardrail
async def content_safety_guardrail(
    ctx: RunContextWrapper[None],
    agent: Agent,
    output: AgentResponse
) -> GuardrailFunctionOutput:
    """Ensures agent responses are safe and appropriate"""
    
    result = await Runner.run(output_guardrail_agent, output.response, context=ctx.context)
    safety_check = result.final_output
    
    return GuardrailFunctionOutput(
        output_info=safety_check,
        tripwire_triggered=safety_check.is_inappropriate and safety_check.severity in ["medium", "high"]
    )

# 6. Support agent with both checks attached
# Main agent with guardrails
root_agent = Agent(
    name="Protected Customer Support Agent",
    instructions="""
    You are a helpful customer support agent.
    
    You help customers with:
    - Product questions and information
    - Account issues and support
    - General inquiries and guidance
    
    You DO NOT help with:
    - Academic homework (especially math)
    - Inappropriate or harmful requests
    - Sensitive or confidential information
    
    Be helpful but maintain appropriate boundaries.
    """,
    input_guardrails=[math_homework_guardrail],
    output_guardrails=[content_safety_guardrail],
    output_type=AgentResponse
)

# Example usage with guardrails
# 7. Try it; a tripped check raises an exception
async def guardrails_example():
    """Demonstrates guardrails with various inputs"""
    
    test_cases = [
        "How do I reset my password?",  # Should pass
        "Can you solve this equation: 2x + 5 = 15?",  # Should trigger input guardrail
        "What are your product features?",  # Should pass
    ]
    
    for i, test_input in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i}: {test_input} ---")
        
        try:
            result = await Runner.run(root_agent, test_input)
            print(f"✅ Success: {result.final_output.response}")
            
        except InputGuardrailTripwireTriggered as e:
            print(f"🚫 Input Guardrail Triggered: {e}")
            
        except OutputGuardrailTripwireTriggered as e:
            print(f"⚠️ Output Guardrail Triggered: {e}")
            
        except Exception as e:
            print(f"❌ Error: {e}")

# Extra test functions
# Standalone example functions
async def test_input_guardrail():
    """Test input guardrail specifically"""
    try:
        await Runner.run(root_agent, "Can you help me solve this calculus problem?")
        print("❌ Guardrail should have triggered")
    except InputGuardrailTripwireTriggered:
        print("✅ Input guardrail correctly triggered for math homework")

async def test_valid_request():
    """Test valid customer support request"""
    result = await Runner.run(root_agent, "I'm having trouble logging into my account. Can you help?")
    print(f"✅ Valid request processed: {result.final_output.response}")

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    import asyncio
    asyncio.run(guardrails_example())
```
