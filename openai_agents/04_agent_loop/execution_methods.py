# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

from openai.types.responses import ResponseTextDeltaEvent

# 1. Imports
from agents import Agent, Runner
import asyncio

# Create a simple agent for demonstrating execution methods
# 2. The agent
root_agent = Agent(
    name="Execution Demo Agent",
    instructions="""
    You are a helpful assistant demonstrating different execution patterns.
    
    Provide clear, informative responses that help users understand:
    - Synchronous execution (blocking)
    - Asynchronous execution (non-blocking)
    - Streaming execution (real-time)
    
    Keep responses appropriate for the execution method being demonstrated.
    """
)

# Example 1: Synchronous execution
# 3a. Blocking call
def sync_execution_example():
    """Demonstrates Runner.run_sync() - blocking execution"""
    result = Runner.run_sync(root_agent, "Explain synchronous execution in simple terms")
    return result.final_output

# Example 2: Asynchronous execution  
# 3b. Non-blocking call
async def async_execution_example():
    """Demonstrates Runner.run() - non-blocking execution"""
    result = await Runner.run(root_agent, "Explain asynchronous execution benefits")
    return result.final_output

# Example 3: Streaming execution
# 3c. Streaming: loop over result.stream_events()
async def streaming_execution_example():
    """Demonstrates Runner.run_streamed() - real-time streaming"""
    full_response = ""
    
    result = Runner.run_streamed(root_agent, "Write a detailed explanation of streaming execution")
    async for event in result.stream_events():
        # Handle streaming events as they arrive
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            full_response += event.data.delta
            print(event.data.delta, end='', flush=True)  # Print in real-time
    
    print()  # New line after streaming
    return full_response

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    print(sync_execution_example())
    print(asyncio.run(async_execution_example()))
    asyncio.run(streaming_execution_example())
