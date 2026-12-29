👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 10. Tracing

[Course overview](../README.md)

## Goal
See what happened during a run.

## What you'll learn
- Use default tracing and turn it off
- Group runs with `trace()`
- Add steps with `custom_span()`, `group_id` and `metadata`

## Key takeaways
- A trace records one workflow. Spans are the steps inside it.
- Traces are how you debug agent behavior.
- Decide what data may be recorded before turning tracing on for real users.

## Examples

### Default tracing
**What it does:** Produces traces you can view at platform.openai.com/traces.

Run from the `openai_agents` folder:
```bash
uv run 10_tracing/default_tracing.py
```

**Code:** [`default_tracing.py`](./default_tracing.py)
```python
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
```

### Custom tracing
**What it does:** Labels multi-step demo workflows with traces and spans.

> **Known issue:** Scores are hard-coded, and the order steps are simulated.

Run from the `openai_agents` folder:
```bash
uv run 10_tracing/custom_tracing.py
```

**Code:** [`custom_tracing.py`](./custom_tracing.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, trace, custom_span
import asyncio
import os

# 2. Model and two agents
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "").strip() or "gpt-6-luna"

# Create agents for custom tracing demonstrations
research_agent = Agent(
    name="Research Agent",
    instructions="You are a research assistant. Provide concise, factual information.",
    model=OPENAI_MODEL,
)

analysis_agent = Agent(
    name="Analysis Agent", 
    instructions="You analyze information and provide insights.",
    model=OPENAI_MODEL,
)

# Fixed: spans have no add_event, so record details in the span's data
def add_event(span, name, details):
    span.span_data.data[name] = details

# Example 1: Custom trace for multi-step workflow
# 3. Several runs in one trace
async def multi_step_workflow_trace():
    """Demonstrates grouping multiple agent runs in a single trace"""
    
    print("=== Multi-Step Workflow Trace ===")
    
    # Create custom trace that groups multiple operations
    with trace("Research and Analysis Workflow") as workflow_trace:
        print("Starting research phase...")
        
        # Step 1: Research
        research_result = await Runner.run(
            research_agent,
            "What are the key benefits of artificial intelligence in healthcare?"
        )
        print(f"Research complete: {len(research_result.final_output)} characters")
        
        # Step 2: Analysis  
        analysis_result = await Runner.run(
            analysis_agent,
            f"Analyze this research and identify the top 3 benefits: {research_result.final_output}"
        )
        print(f"Analysis complete: {len(analysis_result.final_output)} characters")
        
        # Step 3: Summary
        summary_result = await Runner.run(
            analysis_agent,
            f"Create a brief executive summary of these findings: {analysis_result.final_output}"
        )
        print(f"Summary complete: {len(summary_result.final_output)} characters")
    
    print(f"Workflow trace created: {workflow_trace.trace_id}")
    print("All three agent runs are grouped in a single trace!")
    
    return research_result, analysis_result, summary_result

# Example 2: Custom spans for business logic
# 4. Mark business steps
async def custom_spans_demo():
    """Shows how to add custom spans for monitoring business logic"""
    
    print("\n=== Custom Spans Demo ===")
    
    with trace("Document Processing Workflow") as doc_trace:
        
        # Custom span for data preparation
        with custom_span("Data Preparation") as prep_span:
            print("Preparing data...")
            # Simulate data processing
            await asyncio.sleep(0.1)
            add_event(prep_span, "Data loaded", {"records": 100})
            add_event(prep_span, "Data validated", {"errors": 0})
            
        # Custom span for agent processing
        with custom_span("AI Processing") as ai_span:
            print("Processing with AI...")
            result = await Runner.run(
                research_agent,
                "Summarize the importance of data quality in AI systems."
            )
            add_event(ai_span, "Processing complete", {
                "output_length": len(result.final_output),
                "model_used": OPENAI_MODEL
            })
            
        # Custom span for post-processing
        with custom_span("Post Processing") as post_span:
            print("Post-processing results...")
            await asyncio.sleep(0.1)
            add_event(post_span, "Results formatted", {"format": "text"})
            add_event(post_span, "Quality check passed", {"score": 0.95})
    
    print(f"Document processing trace: {doc_trace.trace_id}")
    print("Custom spans provide detailed workflow visibility!")
    
    return result

# Example 3: Hierarchical spans
# 5. Nested steps
async def hierarchical_spans():
    """Demonstrates nested spans for complex workflows"""
    
    print("\n=== Hierarchical Spans ===")
    
    with trace("E-commerce Order Processing") as order_trace:
        
        with custom_span("Order Validation") as validation_span:
            print("Validating order...")
            
            # Nested span for inventory check
            with custom_span("Inventory Check") as inventory_span:
                await asyncio.sleep(0.05)
                add_event(inventory_span, "Stock verified", {"available": True})
            
            # Nested span for payment validation
            with custom_span("Payment Validation") as payment_span:
                await asyncio.sleep(0.05)
                add_event(payment_span, "Payment authorized", {"amount": 99.99})
            
            add_event(validation_span, "Order validated", {"order_id": "ORD-12345"})
        
        with custom_span("AI Recommendation Generation") as rec_span:
            print("Generating recommendations...")
            result = await Runner.run(
                research_agent,
                "What are good complementary products for a wireless headset purchase?"
            )
            add_event(rec_span, "Recommendations generated", {
                "count": 3,
                "confidence": 0.89
            })
        
        with custom_span("Order Completion") as completion_span:
            print("Completing order...")
            add_event(completion_span, "Shipping scheduled", {"tracking": "TRK-789"})
            add_event(completion_span, "Email sent", {"type": "confirmation"})
    
    print(f"E-commerce order trace: {order_trace.trace_id}")
    print("Hierarchical spans show detailed operation breakdown!")
    
    return result

# Example 4: Trace metadata and grouping
# 6. Link a conversation with group_id
async def trace_metadata_demo():
    """Shows how to use trace metadata and grouping"""
    
    print("\n=== Trace Metadata and Grouping ===")
    
    # Create multiple traces with shared group ID
    conversation_id = "conv_12345"
    
    # First interaction in conversation
    with trace(
        "Customer Support - Initial Inquiry",
        group_id=conversation_id,
        metadata={"customer_id": "cust_789", "priority": "high"}
    ) as trace1:
        result1 = await Runner.run(
            research_agent,
            "How do I reset my password?"
        )
        # Fixed: a trace has no add_event, so add a span inside it
        with custom_span("Initial inquiry processed", {"category": "password_reset"}):
            pass
    
    # Follow-up interaction in same conversation
    with trace(
        "Customer Support - Follow-up",
        group_id=conversation_id,
        metadata={"customer_id": "cust_789", "interaction": 2}
    ) as trace2:
        result2 = await Runner.run(
            analysis_agent,
            f"Based on this password reset request, what additional security measures should we recommend? Context: {result1.final_output}"
        )
        with custom_span("Follow-up completed", {"recommendations_provided": True}):
            pass
    
    print(f"Conversation traces: {trace1.trace_id}, {trace2.trace_id}")
    print(f"Grouped under conversation: {conversation_id}")
    print("Metadata helps organize and filter traces in dashboard!")
    
    return result1, result2

# Main execution
# 7. Runs everything
async def main():
    print("🎨 OpenAI Agents SDK - Custom Tracing")
    print("=" * 50)
    
    await multi_step_workflow_trace()
    await custom_spans_demo()
    await hierarchical_spans()
    await trace_metadata_demo()
    
    print("\n✅ Custom tracing tutorial complete!")
    print("Check the OpenAI Traces dashboard to see your custom workflow visualizations")

if __name__ == "__main__":
    asyncio.run(main())
```
