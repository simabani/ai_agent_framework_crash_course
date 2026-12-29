# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, trace
import asyncio

# Create agent for tracing demonstrations
# 2. The agent
root_agent = Agent(
    name="Tracing Demo Agent",
    instructions="""
    You are a helpful assistant demonstrating tracing capabilities.
    
    Respond concisely but perform actions that generate interesting trace data.
    """
)

# Fixed: a result has no run_id, so wrap the run in trace() to get its trace ID
async def run_with_trace_id(prompt):
    with trace("Tracing Demo") as current_trace:
        result = await Runner.run(root_agent, prompt)
    return result, current_trace.trace_id

# Example 1: Basic automatic tracing
# 3. Basic tracing and the trace ID
async def basic_automatic_tracing():
    """Demonstrates default tracing that happens automatically"""
    
    print("=== Basic Automatic Tracing ===")
    print("Tracing is enabled by default - no setup required!")
    print("View traces at: https://platform.openai.com/traces")
    
    # Single agent run - creates one trace automatically
    result, trace_id = await run_with_trace_id(
        "Explain what tracing means in software development."
    )
    
    print(f"Response: {result.final_output}")
    print(f"Trace ID: {trace_id}")  # Each trace gets a unique ID
    print("Check the OpenAI Traces dashboard to see this execution!")
    
    return result

# Example 2: Multiple runs create separate traces
# 4. Separate runs, separate traces
async def multiple_separate_traces():
    """Shows how separate runs create individual traces"""
    
    print("\n=== Multiple Separate Traces ===")
    print("Each Runner.run() call creates a separate trace")
    
    # First trace
    result1, trace_id1 = await run_with_trace_id(
        "What are the benefits of monitoring software?"
    )
    print(f"Trace 1 ID: {trace_id1}")
    
    # Second trace (separate from first)
    result2, trace_id2 = await run_with_trace_id(
        "How do you debug performance issues?"
    )
    print(f"Trace 2 ID: {trace_id2}")
    
    print("Two separate traces created - each with its own workflow view")
    
    return result1, result2

# Example 3: Understanding trace structure
# 5. What a trace records
async def trace_structure_demo():
    """Demonstrates what gets captured in traces"""
    
    print("\n=== Trace Structure Demo ===")
    print("Each trace automatically captures:")
    print("• LLM generations (input/output)")
    print("• Execution time and performance")
    print("• Any errors or exceptions")
    print("• Metadata and context")
    
    # Create a run that will generate rich trace data
    result, trace_id = await run_with_trace_id(
        "List 3 key components of observability and explain each briefly."
    )
    
    print(f"Response generated: {len(result.final_output)} characters")
    print(f"Trace contains rich data: {trace_id}")
    
    # Show what type of information is captured
    print("\nIn the trace dashboard, you'll see:")
    print("1. Workflow timeline with duration")
    print("2. LLM generation details (model, tokens, etc.)")
    print("3. Input/output content and metadata")
    print("4. Performance metrics and execution flow")
    
    return result

# Example 4: Tracing configuration options
# 6. Turning tracing off
async def tracing_configuration():
    """Shows how to configure tracing behavior"""
    
    print("\n=== Tracing Configuration ===")
    
    # Example of disabling tracing for specific run
    from agents.run import RunConfig
    
    print("Running with tracing disabled...")
    result_no_trace = await Runner.run(
        root_agent,
        "This run won't be traced.",
        run_config=RunConfig(tracing_disabled=True)
    )
    
    print(f"Run completed without tracing: {result_no_trace.final_output}")
    print("(This run won't appear in traces dashboard)")
    
    print("\nRunning with normal tracing...")
    result_with_trace, trace_id = await run_with_trace_id(
        "This run will be traced normally."
    )
    
    print(f"Run completed with tracing: {trace_id}")
    print("(This run will appear in traces dashboard)")
    
    return result_no_trace, result_with_trace

# Main execution
# 7. Runs everything
async def main():
    print("🔍 OpenAI Agents SDK - Tracing Basics")
    print("=" * 50)
    
    await basic_automatic_tracing()
    await multiple_separate_traces()
    await trace_structure_demo()
    await tracing_configuration()
    
    print("\n✅ Tracing tutorial complete!")
    print("Visit https://platform.openai.com/traces to explore your traces")

if __name__ == "__main__":
    asyncio.run(main())
