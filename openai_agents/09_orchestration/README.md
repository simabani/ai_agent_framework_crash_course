👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 9. Multi-Agent Orchestration

[Course overview](../README.md)

## Goal
Coordinate several agents on one job.

## What you'll learn
- Run agents in parallel with `asyncio.gather`
- Pick or merge results
- Use a manager agent with agents as tools

## Key takeaways
- Orchestrate in code for predictable steps, or with a manager model for flexibility.
- Parallel runs mean more model calls.
- Compare against a single agent before adding more.

## Examples

### Parallel execution
**What it does:** Runs translations and writing styles side by side, then picks or merges them.

Run from the `openai_agents` folder:
```bash
uv run 09_orchestration/parallel_execution.py
```

**Code:** [`parallel_execution.py`](./parallel_execution.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
import asyncio
from agents import Agent, ItemHelpers, Runner, trace

# 2. Translator and judge
# Create specialized translation agent
spanish_agent = Agent(
    name="Spanish Translator",
    instructions="You translate the user's message to Spanish. Provide natural, fluent translations."
)

# Create translation quality picker
translation_picker = Agent(
    name="Translation Quality Picker",
    instructions="""
    You are an expert in Spanish translations. 
    Given multiple Spanish translation options, pick the most natural, accurate, and fluent one.
    Explain briefly why you chose that translation.
    """
)

# Example 1: Basic parallel execution with quality selection
# 3. Same job three times, then pick the best
async def parallel_translation_example():
    """Demonstrates running the same agent multiple times in parallel for quality"""
    
    print("=== Parallel Translation with Quality Selection ===")
    
    msg = "Hello, how are you today? I hope you're having a wonderful time!"
    print(f"Original message: {msg}")
    
    # Ensure the entire workflow is a single trace
    with trace("Parallel Translation Workflow") as workflow_trace:
        print("Running 3 parallel translation attempts...")
        
        # Run 3 parallel translations
        res_1, res_2, res_3 = await asyncio.gather(
            Runner.run(spanish_agent, msg),
            Runner.run(spanish_agent, msg), 
            Runner.run(spanish_agent, msg)
        )
        
        # Extract text outputs from results
        outputs = [
            ItemHelpers.text_message_outputs(res_1.new_items),
            ItemHelpers.text_message_outputs(res_2.new_items),
            ItemHelpers.text_message_outputs(res_3.new_items)
        ]
        
        # Combine all translations for comparison
        translations = "\n\n".join([f"Translation {i+1}: {output}" for i, output in enumerate(outputs)])
        print(f"\nAll translations:\n{translations}")
        
        # Use picker agent to select best translation
        best_translation = await Runner.run(
            translation_picker,
            f"Original English: {msg}\n\nTranslations to choose from:\n{translations}"
        )
    
    print(f"\nBest translation selected: {best_translation.final_output}")
    print(f"Workflow trace ID: {workflow_trace.trace_id}")
    
    return best_translation

# Example 2: Parallel execution with different specialized agents
# 4. Three different styles
async def parallel_specialized_agents():
    """Shows parallel execution with different agents for diverse perspectives"""
    
    print("\n=== Parallel Execution with Specialized Agents ===")
    
    # Create different specialized agents
    formal_translator = Agent(
        name="Formal Spanish Translator",
        instructions="Translate to formal, polite Spanish using 'usted' forms."
    )
    
    casual_translator = Agent(
        name="Casual Spanish Translator", 
        instructions="Translate to casual, friendly Spanish using 'tú' forms."
    )
    
    regional_translator = Agent(
        name="Mexican Spanish Translator",
        instructions="Translate to Mexican Spanish with regional expressions and vocabulary."
    )
    
    msg = "Hey friend, want to grab some coffee later?"
    print(f"Original message: {msg}")
    
    with trace("Multi-Style Translation") as style_trace:
        print("Running parallel translations with different styles...")
        
        # Run different translation styles in parallel
        formal_result, casual_result, regional_result = await asyncio.gather(
            Runner.run(formal_translator, msg),
            Runner.run(casual_translator, msg),
            Runner.run(regional_translator, msg)
        )
        
        # Extract and display all results
        formal_text = ItemHelpers.text_message_outputs(formal_result.new_items)
        casual_text = ItemHelpers.text_message_outputs(casual_result.new_items)
        regional_text = ItemHelpers.text_message_outputs(regional_result.new_items)
        
        print(f"\nFormal style: {formal_text}")
        print(f"Casual style: {casual_text}")
        print(f"Regional style: {regional_text}")
        
        # Let user choose preferred style
        style_comparison = f"""
        Original: {msg}
        
        Formal Spanish: {formal_text}
        Casual Spanish: {casual_text}
        Mexican Spanish: {regional_text}
        """
        
        style_recommendation = await Runner.run(
            translation_picker,
            f"Compare these translation styles and recommend which is most appropriate for the context: {style_comparison}"
        )
    
    print(f"\nStyle recommendation: {style_recommendation.final_output}")
    print(f"Multi-style trace ID: {style_trace.trace_id}")
    
    return style_recommendation

# Example 3: Parallel execution for content generation diversity
# 5. Three drafts, then merge
async def parallel_content_generation():
    """Demonstrates parallel content generation for creative diversity"""
    
    print("\n=== Parallel Content Generation for Diversity ===")
    
    # Create content generation agents with different approaches
    creative_agent = Agent(
        name="Creative Writer",
        instructions="Write creative, engaging content with vivid imagery and storytelling."
    )
    
    informative_agent = Agent(
        name="Informative Writer", 
        instructions="Write clear, factual, informative content focused on key information."
    )
    
    persuasive_agent = Agent(
        name="Persuasive Writer",
        instructions="Write compelling, persuasive content that motivates action."
    )
    
    topic = "The benefits of learning a new language"
    print(f"Content topic: {topic}")
    
    with trace("Diverse Content Generation") as content_trace:
        print("Generating content with different writing styles in parallel...")
        
        # Generate different content approaches simultaneously
        creative_result, informative_result, persuasive_result = await asyncio.gather(
            Runner.run(creative_agent, f"Write a short paragraph about: {topic}"),
            Runner.run(informative_agent, f"Write a short paragraph about: {topic}"),
            Runner.run(persuasive_agent, f"Write a short paragraph about: {topic}")
        )
        
        # Extract content
        creative_content = ItemHelpers.text_message_outputs(creative_result.new_items)
        informative_content = ItemHelpers.text_message_outputs(informative_result.new_items)
        persuasive_content = ItemHelpers.text_message_outputs(persuasive_result.new_items)
        
        print(f"\nCreative approach:\n{creative_content}")
        print(f"\nInformative approach:\n{informative_content}")
        print(f"\nPersuasive approach:\n{persuasive_content}")
        
        # Synthesize best elements from all approaches
        synthesis_agent = Agent(
            name="Content Synthesizer",
            instructions="Combine the best elements from multiple content pieces into one cohesive, high-quality paragraph."
        )
        
        combined_content = f"""
        Topic: {topic}
        
        Creative version: {creative_content}
        
        Informative version: {informative_content}
        
        Persuasive version: {persuasive_content}
        """
        
        synthesized_result = await Runner.run(
            synthesis_agent,
            f"Create the best possible paragraph by combining elements from these approaches: {combined_content}"
        )
    
    print(f"\nSynthesized content: {synthesized_result.final_output}")
    print(f"Content generation trace ID: {content_trace.trace_id}")
    
    return synthesized_result

# Main execution
# 6. Runs everything
async def main():
    print("🎼 OpenAI Agents SDK - Parallel Multi-Agent Execution")
    print("=" * 60)
    
    await parallel_translation_example()
    await parallel_specialized_agents()
    await parallel_content_generation()
    
    print("\n✅ Parallel execution tutorial complete!")
    print("Parallel execution enables quality improvement through diversity and selection")

if __name__ == "__main__":
    asyncio.run(main())
```

### Agents as tools
**What it does:** A manager that calls research, writing and editing agents to produce an article.

Run from the `openai_agents` folder:
```bash
uv run 09_orchestration/content_team.py
```

**Code:** [`content_team.py`](./content_team.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, function_tool
import asyncio

# 2. Researcher, writer, editor
# Define specialized research agent
research_agent = Agent(
    name="Research Specialist",
    instructions="""
    You are a research specialist. Provide detailed, well-researched information
    on any topic with proper analysis and insights. Focus on factual accuracy
    and comprehensive coverage.
    """
)

# Define specialized writing agent
writing_agent = Agent(
    name="Writing Specialist", 
    instructions="""
    You are a professional writer. Take research information and create
    well-structured, engaging content with proper formatting and flow.
    Make content accessible and compelling for readers.
    """
)

# Define editing agent
editing_agent = Agent(
    name="Editing Specialist",
    instructions="""
    You are a professional editor. Review written content for:
    - Grammar and spelling errors
    - Clarity and readability
    - Structure and flow
    - Consistency and tone
    
    Provide the improved version of the content.
    """
)

# 3. Wrap each agent as a tool
# Create function tools from agents
@function_tool
async def research_tool(topic: str) -> str:
    """Research a topic using the specialized research agent with custom configuration"""
    
    result = await Runner.run(
        research_agent,
        input=f"Research this topic thoroughly and provide key insights: {topic}",
        max_turns=3  # Allow deeper research
    )
    
    return str(result.final_output)

@function_tool  
async def writing_tool(content: str, style: str = "professional") -> str:
    """Transform content using the specialized writing agent with custom style"""
    
    prompt = f"Write engaging {style} content based on this research: {content}"
    
    result = await Runner.run(
        writing_agent,
        input=prompt,
        max_turns=2
    )
    
    return str(result.final_output)

@function_tool
async def editing_tool(content: str) -> str:
    """Edit and improve content using the specialized editing agent"""
    
    result = await Runner.run(
        editing_agent,
        input=f"Edit and improve this content for clarity, grammar, and engagement: {content}"
    )
    
    return str(result.final_output)

# 4. Manager that calls them
# Create orchestrator agent that uses other agents as tools
content_orchestrator = Agent(
    name="Content Creation Orchestrator",
    instructions="""
    You are a content creation orchestrator that coordinates research, writing, and editing.
    
    You have access to:
    - research_tool: For in-depth topic research and insights
    - writing_tool: For professional content creation (specify style: professional, casual, academic, etc.)
    - editing_tool: For content review and improvement
    
    When users request content:
    1. First use research_tool to gather comprehensive information
    2. Then use writing_tool to create well-structured content
    3. Finally use editing_tool to polish and improve the final piece
    
    Coordinate all three tools to create high-quality, well-researched content.
    """,
    tools=[research_tool, writing_tool, editing_tool]
)

# Example 1: Basic content creation workflow
# 5. Basic article
async def basic_content_workflow():
    """Demonstrates basic orchestration using agents as tools"""
    
    print("=== Basic Content Creation Workflow ===")
    
    result = await Runner.run(
        content_orchestrator,
        """Create a comprehensive article about the benefits of renewable energy. 
        I need it to be professional and well-researched, suitable for a business audience."""
    )
    
    print(f"Final article: {result.final_output}")
    
    return result

# Example 2: Custom workflow with specific requirements
# 6. Article with specific requirements
async def custom_workflow_example():
    """Shows orchestrator handling specific workflow requirements"""
    
    print("\n=== Custom Workflow with Specific Requirements ===")
    
    result = await Runner.run(
        content_orchestrator,
        """I need content about artificial intelligence in healthcare for a technical blog.
        Make sure to:
        1. Research current AI applications in medical diagnosis
        2. Write in an accessible but technical style
        3. Include both benefits and challenges
        4. Keep it under 500 words
        
        Please go through the full research -> write -> edit process."""
    )
    
    print(f"Technical blog post: {result.final_output}")
    
    return result

# Example 3: Comparison with direct agent orchestration
# 7. Manual chaining versus the manager
async def direct_orchestration_comparison():
    """Compares agents-as-tools vs direct orchestration"""
    
    print("\n=== Direct Orchestration (Manual) ===")
    topic = "The future of remote work"
    
    # Manual orchestration - calling agents directly
    print("Step 1: Research...")
    research_result = await Runner.run(
        research_agent,
        f"Research trends and predictions about: {topic}"
    )
    
    print("Step 2: Writing...")
    writing_result = await Runner.run(
        writing_agent,
        f"Write a professional article based on this research: {research_result.final_output}"
    )
    
    print("Step 3: Editing...")
    editing_result = await Runner.run(
        editing_agent,
        f"Edit and improve this article: {writing_result.final_output}"
    )
    
    print(f"Manual orchestration result: {editing_result.final_output}")
    
    print("\n=== Agents-as-Tools Orchestration (Automatic) ===")
    
    # Automatic orchestration using orchestrator agent
    orchestrated_result = await Runner.run(
        content_orchestrator,
        f"Create a professional article about: {topic}. Go through research, writing, and editing."
    )
    
    print(f"Automatic orchestration result: {orchestrated_result.final_output}")
    
    return editing_result, orchestrated_result

# Example 4: Advanced orchestrator with conditional logic
# 8. Manager that adapts the steps
async def advanced_orchestrator_example():
    """Shows more sophisticated orchestration logic"""
    
    print("\n=== Advanced Orchestrator with Conditional Logic ===")
    
    # Create advanced orchestrator with conditional workflows
    advanced_orchestrator = Agent(
        name="Advanced Content Orchestrator",
        instructions="""
        You are an intelligent content orchestrator that adapts workflows based on requirements.
        
        Available tools:
        - research_tool: For topic research
        - writing_tool: For content creation (styles: professional, casual, academic, creative)
        - editing_tool: For content improvement
        
        Workflow decisions:
        - For complex/technical topics: Do extra research first
        - For creative content: Use creative writing style
        - For short content: Skip detailed research
        - For business content: Always edit for professionalism
        - Always explain your workflow decisions
        
        Adapt your approach based on the specific request.
        """,
        tools=[research_tool, writing_tool, editing_tool]
    )
    
    # Test with different content types
    requests = [
        "Write a quick social media post about coffee benefits",
        "Create a detailed technical whitepaper on blockchain security",
        "Write a creative story about a robot learning to paint"
    ]
    
    for i, request in enumerate(requests, 1):
        print(f"\nRequest {i}: {request}")
        result = await Runner.run(advanced_orchestrator, request)
        print(f"Result: {result.final_output}")
        print("-" * 50)
    
    return requests

# Main execution
# 9. Runs everything
async def main():
    print("🔧 OpenAI Agents SDK - Agents as Tools Orchestration")
    print("=" * 60)
    
    await basic_content_workflow()
    await custom_workflow_example()
    await direct_orchestration_comparison()
    await advanced_orchestrator_example()
    
    print("\n✅ Agents as tools tutorial complete!")
    print("Agents as tools enable sophisticated workflow orchestration with intelligent coordination")

if __name__ == "__main__":
    asyncio.run(main())
```
