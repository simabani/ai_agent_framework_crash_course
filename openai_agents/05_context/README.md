👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 5. Context Management

[Course overview](../README.md)

## Goal
Give tools access to data about the current user.

## What you'll learn
- Use a dataclass as context
- Read it in tools through `RunContextWrapper`
- Pass it in with `context=`

## Key takeaways
- Context is your own Python object, passed into a run.
- The model does not see it unless a tool returns it or you put it in the instructions.
- Tools can change context, so limit which fields they can write.

## Examples

### Context-aware assistant
**What it does:** Knows the user's profile, can update their greeting preference and greets them in that style.

Run from the `openai_agents` folder:
```bash
uv run 05_context/agent.py
```

**Code:** [`agent.py`](./agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from dataclasses import dataclass
from agents import Agent, RunContextWrapper, Runner, function_tool

# 2. Context: user data your code holds
@dataclass
class UserInfo:
    """Context object containing user information and session data"""
    name: str
    uid: int
    preferences: dict = None
    
    def __post_init__(self):
        if self.preferences is None:
            self.preferences = {}

# 3. Tools that read and write that data
@function_tool
async def fetch_user_profile(wrapper: RunContextWrapper[UserInfo]) -> str:
    """Fetch detailed user profile information from the context"""
    user = wrapper.context
    return f"User Profile: {user.name} (ID: {user.uid}), Preferences: {user.preferences}"

@function_tool
async def update_user_preference(wrapper: RunContextWrapper[UserInfo], key: str, value: str) -> str:
    """Update a user preference in the context"""
    user = wrapper.context
    user.preferences[key] = value
    return f"Updated {user.name}'s preference: {key} = {value}"

@function_tool
async def get_personalized_greeting(wrapper: RunContextWrapper[UserInfo]) -> str:
    """Generate a personalized greeting based on user context"""
    user = wrapper.context
    preferred_style = user.preferences.get('greeting_style', 'formal')
    
    if preferred_style == 'casual':
        return f"Hey {user.name}! What's up?"
    elif preferred_style == 'friendly':
        return f"Hi there, {user.name}! How can I help you today?"
    else:
        return f"Good day, {user.name}. How may I assist you?"

# Create agent with context-aware tools
# 4. Agent typed to the context
root_agent = Agent[UserInfo](
    name="Context-Aware Assistant",
    instructions="""
    You are a personalized assistant that uses user context to provide tailored responses.
    
    You have access to:
    - User profile information (name, ID, preferences)
    - Ability to update user preferences
    - Personalized greeting generation
    
    Use the context tools to:
    1. Fetch user information when needed
    2. Update preferences when users express them
    3. Provide personalized greetings and responses
    
    Always consider the user's context when responding.
    """,
    tools=[fetch_user_profile, update_user_preference, get_personalized_greeting]
)

# Example usage with context
# 5. Pass the user's data into the run
async def context_example():
    """Demonstrates context management with user information"""
    
    # Create user context
    user_context = UserInfo(
        name="Alice Johnson",
        uid=12345,
        preferences={"greeting_style": "friendly", "topic_interest": "technology"}
    )
    
    # Run agent with context
    result = await Runner.run(
        root_agent,
        "Hello! I'd like to know about my profile and prefer casual greetings.",
        context=user_context
    )
    
    print(f"Response: {result.final_output}")
    print(f"Updated context: {user_context}")
    
    return result

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    import asyncio
    asyncio.run(context_example())
```
