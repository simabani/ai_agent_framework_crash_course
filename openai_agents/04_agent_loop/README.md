👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 4. Running Agents

[Course overview](../README.md)

## Goal
Understand the agent loop and the ways to run it.

## What you'll learn
- Sync, async and streamed runs
- Carry conversation history
- Change settings per run with `RunConfig`
- Read streaming events

## Key takeaways
- The loop calls the model, then finishes, runs tools or hands off, until there is a final output or `max_turns` is reached.
- Sync blocks, async lets other work continue, streaming shows output as it is produced.
- History is either passed in by your code or kept by a session.

## Examples

### Execution methods
**What it does:** An assistant that explains execution styles, run in different ways.

Run from the `openai_agents` folder:
```bash
uv run 04_agent_loop/execution_methods.py
```

**Code:** [`execution_methods.py`](./execution_methods.py)
```python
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
```

### Conversation management
**What it does:** A user gives their name and city, then asks "What city do I live in?". Shows manual history and sessions.

Run from the `openai_agents` folder:
```bash
uv run 04_agent_loop/conversation_management.py
```

**Code:** [`conversation_management.py`](./conversation_management.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, SQLiteSession

# Create an agent for demonstrating conversation management
# 2. The agent
root_agent = Agent(
    name="Conversation Agent",
    instructions="You are a helpful assistant that remembers conversation context. Reply concisely but reference previous context when relevant."
)

# Example 1: Manual conversation management
# 3. Manual memory: you pass the history yourself
async def manual_conversation_example():
    """Demonstrates manual conversation management using result.to_input_list()"""
    
    # First turn
    result = await Runner.run(root_agent, "My name is Alice and I live in San Francisco.")
    print(f"Turn 1: {result.final_output}")
    
    # Second turn - manually pass conversation history
    new_input = result.to_input_list() + [{"role": "user", "content": "What city do I live in?"}]
    result = await Runner.run(root_agent, new_input)
    print(f"Turn 2: {result.final_output}")
    
    return result

# Example 2: Automatic conversation management with Sessions
# 4. Automatic memory: the session stores it (in memory only here)
async def session_conversation_example():
    """Demonstrates automatic conversation management using SQLiteSession"""
    
    # Create session instance
    session = SQLiteSession("conversation_123")
    
    # First turn
    result = await Runner.run(root_agent, "I'm a software developer working on AI projects.", session=session)
    print(f"Session Turn 1: {result.final_output}")
    
    # Second turn - session automatically remembers context
    result = await Runner.run(root_agent, "What kind of work do I do?", session=session)
    print(f"Session Turn 2: {result.final_output}")
    
    return result

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    import asyncio
    asyncio.run(manual_conversation_example())
    asyncio.run(session_conversation_example())
```

### Run configuration
**What it does:** Runs the assistant with chosen model settings, a turn limit and tracing labels.

Run from the `openai_agents` folder:
```bash
uv run 04_agent_loop/run_configuration.py
```

**Code:** [`run_configuration.py`](./run_configuration.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
import os

from agents import Agent, Runner, RunConfig, ModelSettings
from openai.types.shared import Reasoning

# 2. Which model to use
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "").strip() or "gpt-6-luna"


# 3. Only some models accept temperature and top_p
def supports_sampling_settings(model: str) -> bool:
    """Return True when `temperature` and `top_p` can be sent to the model.

    GPT-6 and GPT-5.6 models reason by default and reject sampling settings while
    reasoning is enabled. GPT-6 Luna can turn reasoning off (effort "none");
    the Sol models cannot, so they never accept sampling settings.
    """
    return model.strip().lower().startswith("gpt-6-luna")


def build_model_settings(model: str, temperature: float, top_p: float) -> ModelSettings:
    """Build model settings that the selected model accepts."""
    if supports_sampling_settings(model):
        return ModelSettings(
            reasoning=Reasoning(effort="none"),
            temperature=temperature,
            top_p=top_p,
        )
    return ModelSettings()

# Create an agent for demonstrating run configuration
# 4. The agent
root_agent = Agent(
    name="Configuration Demo Agent",
    instructions="You are a helpful assistant that demonstrates run configuration options."
)

# Example 1: Basic run configuration with model settings
# 5. Override model and settings for one run; cap the turns
async def model_config_example():
    """Demonstrates run configuration with model overrides and settings"""
    
    run_config = RunConfig(
        model=OPENAI_MODEL,  # Override agent's default model
        # Sampling settings require reasoning to be off; see build_model_settings.
        model_settings=build_model_settings(OPENAI_MODEL, temperature=0.1, top_p=0.9),
        workflow_name="demo_workflow",  # For tracing
        trace_metadata={"experiment": "config_demo"}
    )

    result = await Runner.run(
        root_agent,
        "Explain the weather in exactly 3 sentences.",
        run_config=run_config,
        max_turns=5,  # max_turns is a Runner.run() argument, not a RunConfig field
    )
    
    return result.final_output

# Example 2: Run configuration with tracing settings
# 6. Tracing options: hide sensitive data, group runs
async def tracing_config_example():
    """Demonstrates run configuration with tracing options"""
    
    run_config = RunConfig(
        tracing_disabled=False,  # Enable tracing
        trace_include_sensitive_data=False,  # Exclude sensitive data
        workflow_name="production_workflow",
        group_id="user_session_456",  # Link multiple runs
        trace_metadata={
            "user_id": "user_123",
            "feature": "chat_assistance"
        }
    )
    
    result = await Runner.run(
        root_agent,
        "What are the benefits of structured logging?",
        run_config=run_config
    )
    
    return result.final_output

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    import asyncio
    print(asyncio.run(model_config_example()))
    print(asyncio.run(tracing_config_example()))
```

### Streaming events
**What it does:** Asks for long content and prints, counts and times the output.

> **Note:** Tool call messages appear only if the agent has tools, which this one does not.

Run from the `openai_agents` folder:
```bash
uv run 04_agent_loop/streaming_events.py
```

**Code:** [`streaming_events.py`](./streaming_events.py)
```python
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
import time

# Create agents for demonstrating streaming events
# 2. The agent
root_agent = Agent(
    name="Streaming Demo Agent",
    instructions="""
    You are a helpful assistant that demonstrates streaming capabilities.
    
    When asked to write long content, be comprehensive and detailed.
    When asked technical questions, provide thorough explanations.
    """
)

# Fixed: streamed text arrives as delta events from result.stream_events()
def text_of(event) -> str:
    """Return the new text in a stream event, or an empty string"""
    if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
        return event.data.delta
    return ""

# Example 1: Basic streaming with event processing
# 3. Basic event loop. Each loop reads result.stream_events()
async def basic_streaming_example():
    """Demonstrates basic streaming event handling"""
    
    print("=== Basic Streaming Events ===")
    print("Requesting a detailed explanation...")
    
    full_response = ""
    start_time = time.time()
    
    # Use run_streamed to get real-time events
    result = Runner.run_streamed(
        root_agent, 
        "Write a comprehensive explanation of how machine learning works, including examples."
    )
    async for event in result.stream_events():
        # Process different types of streaming events
        text = text_of(event)
        if text:
            # This is a text content event
            full_response += text
            print(text, end='', flush=True)
        
        if event.type == "raw_response_event":
            if event.data.type == "response.created":
                print("\n[EVENT] Response started")
            elif event.data.type == "response.completed":
                print("\n[EVENT] Response completed")
                
    elapsed_time = time.time() - start_time
    print(f"\n\nStreaming completed in {elapsed_time:.2f} seconds")
    print(f"Total response length: {len(full_response)} characters")
    
    return full_response

# Example 2: Advanced streaming with RunResultStreaming
# 4. Progress tracking
async def advanced_streaming_example():
    """Shows how to work with RunResultStreaming object"""
    
    print("\n=== Advanced Streaming with RunResultStreaming ===")
    print("Generating a long story with progress tracking...")
    
    # Track streaming progress
    events_count = 0
    chunks_received = []
    
    # Get the streaming result generator
    streaming_result = Runner.run_streamed(
        root_agent,
        "Write a creative short story about a robot who discovers emotions. Make it at least 500 words."
    )
    
    print("Processing streaming events:")
    
    async for event in streaming_result.stream_events():
        events_count += 1
        
        # Collect content chunks
        text = text_of(event)
        if text:
            chunks_received.append(text)
            # Show progress every 10 chunks
            if len(chunks_received) % 10 == 0:
                print(f"\n[PROGRESS] Received {len(chunks_received)} chunks...")
            print(text, end='', flush=True)
        
        # Handle specific event types (only fires if the agent has tools)
        if event.type == "run_item_stream_event":
            if event.name == "tool_called":
                print("\n[EVENT] Tool call started")
            elif event.name == "tool_output":
                print("\n[EVENT] Tool call completed")
    
    print(f"\n\nStreaming summary:")
    print(f"- Total events processed: {events_count}")
    print(f"- Content chunks received: {len(chunks_received)}")
    print(f"- Final story length: {sum(len(chunk) for chunk in chunks_received)} characters")
    
    # Access the final result
    final_result = "".join(chunks_received)
    return final_result

# Example 3: Streaming with custom processing
# 5. Timing and size analytics
async def custom_streaming_processing():
    """Demonstrates custom streaming event processing"""
    
    print("\n=== Custom Streaming Processing ===")
    print("Analyzing streaming patterns...")
    
    # Custom streaming analytics
    analytics = {
        "words_per_second": [],
        "chunk_sizes": [],
        "response_time": None,
        "total_words": 0
    }
    
    start_time = time.time()
    last_update = start_time
    current_content = ""
    
    result = Runner.run_streamed(
        root_agent,
        "Explain the benefits and challenges of renewable energy in detail."
    )
    async for event in result.stream_events():
        current_time = time.time()
        
        text = text_of(event)
        if text:
            # Track chunk size
            chunk_size = len(text)
            analytics["chunk_sizes"].append(chunk_size)
            
            # Update content
            current_content += text
            
            # Calculate words per second every few chunks
            if len(analytics["chunk_sizes"]) % 5 == 0:
                time_diff = current_time - last_update
                if time_diff > 0:
                    words_in_chunk = len(text.split())
                    wps = words_in_chunk / time_diff
                    analytics["words_per_second"].append(wps)
                    last_update = current_time
            
            print(text, end='', flush=True)
    
    # Final analytics
    analytics["response_time"] = time.time() - start_time
    analytics["total_words"] = len(current_content.split())
    
    print(f"\n\nStreaming Analytics:")
    print(f"- Total response time: {analytics['response_time']:.2f} seconds")
    print(f"- Total words: {analytics['total_words']}")
    print(f"- Average chunk size: {sum(analytics['chunk_sizes'])/len(analytics['chunk_sizes']):.1f} chars")
    
    if analytics["words_per_second"]:
        avg_wps = sum(analytics["words_per_second"]) / len(analytics["words_per_second"])
        print(f"- Average words per second: {avg_wps:.1f}")
    
    return analytics

# Example 4: Streaming with error handling
# 6. Error handling
async def streaming_with_error_handling():
    """Shows proper error handling for streaming operations"""
    
    print("\n=== Streaming with Error Handling ===")
    
    try:
        response_parts = []
        
        result = Runner.run_streamed(
            root_agent,
            "What are the top 3 programming languages and why?"
        )
        async for event in result.stream_events():
            try:
                text = text_of(event)
                if text:
                    response_parts.append(text)
                    print(text, end='', flush=True)
                    
            except Exception as chunk_error:
                print(f"\n[ERROR] Error processing chunk: {chunk_error}")
                continue  # Continue with next chunk
                
        print(f"\n\nStreaming completed successfully!")
        print(f"Collected {len(response_parts)} response parts")
        
        return "".join(response_parts)
        
    except Exception as streaming_error:
        print(f"\n[ERROR] Streaming failed: {streaming_error}")
        return None

# Main execution
# 7. Runs all four
async def main():
    print("🚀 OpenAI Agents SDK - Streaming Events")
    print("=" * 60)
    
    await basic_streaming_example()
    await advanced_streaming_example()
    await custom_streaming_processing()
    await streaming_with_error_handling()
    
    print("\n✅ Streaming events tutorial complete!")
    print("Streaming enables real-time response processing for better user experience")

if __name__ == "__main__":
    asyncio.run(main())
```
