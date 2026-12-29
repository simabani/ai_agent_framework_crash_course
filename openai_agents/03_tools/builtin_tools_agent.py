# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# ---- 1. Imports ----
# Fixed: the hosted tools are imported from agents
from agents import Agent, Runner, WebSearchTool, CodeInterpreterTool

# ---- 2. Agent ----
# Create an agent with built-in OpenAI tools
root_agent = Agent(
    name="Built-in Tools Agent",
    # How to behave, and when to search versus run code
    instructions="""
    You are a research and computation assistant with access to powerful built-in tools.
    
    Available tools:
    - WebSearchTool: Search the web for current information
    - CodeInterpreterTool: Execute Python code safely
    
    You can help with:
    - Finding current information and news
    - Performing complex calculations
    - Data analysis and visualization
    - Mathematical computations
    
    When users request information or calculations:
    1. Use web search for current information
    2. Use code execution for computations and analysis
    3. Provide clear explanations of results
    """,
    # ---- 3. Hosted tools: OpenAI runs them, you write no function ----
    # Fixed: CodeInterpreterTool needs a tool_config saying where the code runs
    tools=[
        WebSearchTool(),
        CodeInterpreterTool(tool_config={"type": "code_interpreter", "container": {"type": "auto"}}),
    ]
)

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    result = Runner.run_sync(root_agent, "What's the latest news about AI, and what is 15% of 200?")
    print(result.final_output)
