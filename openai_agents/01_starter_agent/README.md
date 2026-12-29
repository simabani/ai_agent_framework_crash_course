👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 1. Starter Agent

[Course overview](../README.md)

## Goal
Build a first agent and run it.

## What you'll learn
- Define an agent with a name and instructions
- Run it sync, async and streamed
- Read `result.final_output`

## Key takeaways
- An agent is instructions plus a model. A `Runner` executes it.
- Sync and async return the full answer. Streaming delivers it piece by piece.
- With no tools, the agent can only reply from the model's general knowledge.

## Examples

### Personal assistant
**What it does:** A general helper. Ask a question such as "How can I improve my productivity?" and get a short, practical answer. It has no tools, memory or private data.

Run from the `openai_agents` folder:
```bash
uv run 01_starter_agent/agent.py
```

**Code:** [`agent.py`](./agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

from openai.types.responses import ResponseTextDeltaEvent

# 1. Imports: Agent defines it, Runner runs it
from agents import Agent, Runner
import asyncio

# Create an agent for demonstrating different execution methods
# 2. The agent: a name plus instructions
root_agent = Agent(
    name="Personal Assistant Agent",
    instructions="""
    You are a helpful personal assistant.
    
    Your role is to:
    1. Answer questions clearly and concisely
    2. Provide helpful information and advice
    3. Be friendly and professional
    4. Offer practical solutions to problems
    
    When users ask questions:
    - Give accurate and helpful responses
    - Explain complex topics in simple terms
    - Offer follow-up suggestions when appropriate
    - Maintain a positive and supportive tone
    
    Keep responses concise but informative.
    """
)

# Example usage patterns 
# 3a. Blocking call, for scripts
def sync_example():
    """Synchronous execution example"""
    result = Runner.run_sync(root_agent, "Hello, how does sync execution work?")
    return result.final_output

# 3b. Non-blocking call, for web servers
async def async_example():
    """Asynchronous execution example"""
    result = await Runner.run(root_agent, "Hello, how does async execution work?")
    return result.final_output

# 3c. Streaming: loop over result.stream_events()
async def streaming_example():
    """Streaming execution example"""
    response_text = ""
    result = Runner.run_streamed(root_agent, "Tell me about streaming execution")
    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            response_text += event.data.delta
    return response_text

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    print(sync_example())
    print(asyncio.run(async_example()))
    print(asyncio.run(streaming_example()))
```
