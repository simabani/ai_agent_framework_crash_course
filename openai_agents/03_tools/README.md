👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 3. Tools

[Course overview](../README.md)

## Goal
Let an agent use tools: your own functions, hosted tools and other agents.

## What you'll learn
- Turn a Python function into a tool with `@function_tool`
- Use OpenAI's hosted tools
- Use an agent as a tool with `as_tool`

## Key takeaways
- The model picks the tool and its inputs. Code runs it.
- Function names, type hints and docstrings are how the model understands a tool.
- With agents as tools, the manager agent stays in charge.

## Examples

### Function tools
**What it does:** Adds, multiplies, converts temperature and reports mock weather. The original splits the tools into `tools.py`; here they are in one file.

> **Known issue:** The weather is fixed text, not real data.

Run from the `openai_agents` folder:
```bash
uv run 03_tools/function_tool_agent.py
```

**Code:** [`function_tool_agent.py`](./function_tool_agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# ---- 1. Imports ----
# Agent defines the assistant, Runner runs it, function_tool turns a function into a tool
from agents import Agent, Runner, function_tool

# ---- 2. Tools ----
# The function name, type hints and docstring are what the model reads to choose a tool

@function_tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers together"""
    return a + b

@function_tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers together"""
    return a * b

# Mock: always returns the same weather, no real data
@function_tool
def get_weather(city: str) -> str:
    """Get weather information for a city (mock implementation)"""
    return f"The weather in {city} is sunny with 72°F"

# Only handles Celsius and Fahrenheit; anything else gets an "unsupported" message
@function_tool
def convert_temperature(temperature: float, from_unit: str, to_unit: str) -> str:
    """Convert temperature between Celsius and Fahrenheit"""
    if from_unit.lower() == "celsius" and to_unit.lower() == "fahrenheit":
        result = (temperature * 9/5) + 32
        return f"{temperature}°C = {result:.1f}°F"
    elif from_unit.lower() == "fahrenheit" and to_unit.lower() == "celsius":
        result = (temperature - 32) * 5/9
        return f"{temperature}°F = {result:.1f}°C"
    else:
        return "Unsupported temperature conversion"

# ---- 3. Agent ----
# instructions = how to behave; tools = the only functions it can call
root_agent = Agent(
    name="Function Tools Agent",
    instructions="""
    You are a helpful assistant with access to various tools.
    
    Available tools:
    - add_numbers: Add two numbers together
    - multiply_numbers: Multiply two numbers together  
    - get_weather: Get weather information for a city
    - convert_temperature: Convert between Celsius and Fahrenheit
    
    When users ask for calculations or information:
    1. Use the appropriate tool for the task
    2. Explain what you're doing
    3. Show the result clearly
    
    Always use the provided tools rather than doing calculations yourself.
    """,
    tools=[add_numbers, multiply_numbers, get_weather, convert_temperature]
)

# ---- 4. Run it (added; not in the original file) ----
if __name__ == "__main__":
    result = Runner.run_sync(root_agent, "What is 12 times 7?")
    print(result.final_output)
```

### Built-in tools
**What it does:** A research and computation assistant using web search and code execution.

Run from the `openai_agents` folder:
```bash
uv run 03_tools/builtin_tools_agent.py
```

**Code:** [`builtin_tools_agent.py`](./builtin_tools_agent.py)
```python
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
```

### Agents as tools
**What it does:** A manager that calls Spanish, French and German translator agents.

Run from the `openai_agents` folder:
```bash
uv run 03_tools/agents_as_tools_agent.py
```

**Code:** [`agents_as_tools_agent.py`](./agents_as_tools_agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# ---- 1. Imports ----
from agents import Agent, Runner

# ---- 2. Specialists ----
# Each is a small agent with one job
# Define specialized translation agents
spanish_agent = Agent(
    name="Spanish Agent",
    instructions="You translate the user's message to Spanish"
)

french_agent = Agent(
    name="French Agent", 
    instructions="You translate the user's message to French"
)

german_agent = Agent(
    name="German Agent",
    instructions="You translate the user's message to German"
)

# ---- 3. Manager ----
# Create orchestrator agent that uses other agents as tools
root_agent = Agent(
    name="Translation Orchestrator",
    instructions="""
    You are a translation orchestrator agent. You coordinate specialized translation agents.
    
    You have access to translation agents for:
    - Spanish translations
    - French translations  
    - German translations
    
    When users request translations:
    1. Use the appropriate translation agent tool
    2. You can use multiple agents if asked for multiple translations
    3. Present the results clearly with language labels
    
    If asked for multiple translations, call the relevant tools for each language.
    """,
    # ---- 4. Turn each specialist into a tool ----
    # The manager stays in charge and combines the answers
    tools=[
        spanish_agent.as_tool(
            tool_name="translate_to_spanish",
            tool_description="Translate the user's message to Spanish"
        ),
        french_agent.as_tool(
            tool_name="translate_to_french", 
            tool_description="Translate the user's message to French"
        ),
        german_agent.as_tool(
            tool_name="translate_to_german",
            tool_description="Translate the user's message to German"
        )
    ]
)

# ---- 5. Run it (added; not in the original file) ----
if __name__ == "__main__":
    result = Runner.run_sync(root_agent, "Translate 'Hello, how are you?' to Spanish and French")
    print(result.final_output)
```
