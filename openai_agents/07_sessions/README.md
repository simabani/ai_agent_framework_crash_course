👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 7. Sessions

[Course overview](../README.md)

## Goal
Give an agent memory across turns.

## What you'll learn
- Use in-memory and file based `SQLiteSession`
- Read, add, remove and clear items
- Keep sessions separate or share them

## Key takeaways
- A session stores history and replays it on the next run.
- Same session ID means same memory.
- A file based session survives a restart; an in-memory one does not.

## Examples

### Basic sessions
**What it does:** Answers a follow-up such as "What state is it in?" using the earlier turn.

Run from the `openai_agents` folder:
```bash
uv run 07_sessions/basic_sessions.py
```

**Code:** [`basic_sessions.py`](./basic_sessions.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, SQLiteSession

# Create an agent for session demonstrations
# 2. The agent
root_agent = Agent(
    name="Session Demo Assistant",
    instructions="""
    You are a helpful assistant that demonstrates session memory.
    
    Remember previous conversation context and reference it when relevant.
    Reply concisely but show that you remember previous interactions.
    """
)

# Example 1: In-memory session (temporary)
# 3. Memory that disappears when the program stops
async def in_memory_session_example():
    """Demonstrates in-memory SQLite session that doesn't persist"""
    
    # In-memory session - lost when process ends
    session = SQLiteSession("temp_conversation")
    
    print("=== In-Memory Session Example ===")
    
    # First turn
    result = await Runner.run(
        root_agent,
        "My name is Alice and I live in San Francisco.",
        session=session
    )
    print(f"Turn 1: {result.final_output}")
    
    # Second turn - agent remembers automatically
    result = await Runner.run(
        root_agent, 
        "What city do I live in?",
        session=session
    )
    print(f"Turn 2: {result.final_output}")
    
    return session

# Example 2: Persistent session (survives restarts)
# 4. Memory saved to a file
async def persistent_session_example():
    """Demonstrates persistent SQLite session that saves to file"""
    
    # Persistent session - saves to database file
    session = SQLiteSession("user_123", "conversation_history.db")
    
    print("\n=== Persistent Session Example ===")
    
    # First conversation
    result = await Runner.run(
        root_agent,
        "I'm a software developer working on AI projects.",
        session=session
    )
    print(f"First message: {result.final_output}")
    
    # Second conversation - context preserved
    result = await Runner.run(
        root_agent,
        "What kind of work do I do?", 
        session=session
    )
    print(f"Follow-up: {result.final_output}")
    
    return session

# Example 3: Multi-turn conversation (mimicking OpenAI SDK docs example)
# 5. Follow-up questions
async def multi_turn_conversation():
    """Demonstrates extended conversation with automatic memory like SDK docs"""
    
    session = SQLiteSession("conversation_123", "conversations.db")
    
    print("\n=== Multi-Turn Conversation (like SDK docs) ===")
    
    # Similar to the OpenAI SDK documentation example
    print("🌉 First turn:")
    result = await Runner.run(root_agent, "What city is the Golden Gate Bridge in?", session=session)
    print(f"User: What city is the Golden Gate Bridge in?")
    print(f"Assistant: {result.final_output}")
    
    print("\n🏛️ Second turn (agent remembers automatically):")
    result = await Runner.run(root_agent, "What state is it in?", session=session) 
    print(f"User: What state is it in?")
    print(f"Assistant: {result.final_output}")
    
    print("\n👥 Third turn (continuing context):")
    result = await Runner.run(root_agent, "What's the population of that state?", session=session)
    print(f"User: What's the population of that state?")
    print(f"Assistant: {result.final_output}")
    
    print("\n💡 Notice how the agent remembers context automatically!")
    print("   Sessions handle conversation history without manual .to_input_list()")
    
    return session

# Example 4: Session comparison - with vs without sessions 
# 6. With and without memory
async def session_comparison():
    """Demonstrates the difference between using sessions vs no sessions"""
    
    print("\n=== Session vs No Session Comparison ===")
    
    # Without session (no memory)
    print("🚫 WITHOUT Sessions (no memory):")
    result1 = await Runner.run(root_agent, "My name is Alice")
    print(f"Turn 1: {result1.final_output}")
    
    result2 = await Runner.run(root_agent, "What's my name?")
    print(f"Turn 2: {result2.final_output}")
    print("   ↪️  Agent doesn't remember - no session used")
    
    # With session (automatic memory)
    print(f"\n✅ WITH Sessions (automatic memory):")
    session = SQLiteSession("comparison_demo", "comparison.db")
    
    result3 = await Runner.run(root_agent, "My name is Alice", session=session)
    print(f"Turn 1: {result3.final_output}")
    
    result4 = await Runner.run(root_agent, "What's my name?", session=session)
    print(f"Turn 2: {result4.final_output}")
    print("   ↪️  Agent remembers - session automatically handles history!")
    
    return session

# Main execution function
# 7. Runs everything
async def main():
    """Run all basic session examples"""
    print("🧠 OpenAI Agents SDK - Basic Sessions Examples")
    print("=" * 60)
    
    await in_memory_session_example()
    await persistent_session_example()
    await multi_turn_conversation()
    await session_comparison()
    
    print("\n✅ Basic sessions examples completed!")
    print("Key concepts demonstrated:")
    print("  • In-memory sessions: SQLiteSession('session_id')")
    print("  • Persistent sessions: SQLiteSession('session_id', 'file.db')")
    print("  • Automatic memory: No manual .to_input_list() needed")
    print("  • Session vs no session: Memory comparison")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

### Memory operations
**What it does:** Corrects, inspects and erases stored history.

> **Known issue:** The undo assumes a turn is exactly two items. Turns with tool calls have more.

Run from the `openai_agents` folder:
```bash
uv run 07_sessions/memory_operations.py
```

**Code:** [`memory_operations.py`](./memory_operations.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Changed: fixed calls that failed with openai-agents 0.30.0.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, SQLiteSession

# Create agent for memory operations demonstrations
# 2. The agent
root_agent = Agent(
    name="Memory Operations Agent", 
    instructions="""
    You are a helpful assistant demonstrating session memory operations.
    
    Remember previous conversation context and reference it when relevant.
    Reply concisely but show understanding of conversation history.
    """
)

# Fixed: stored items differ in shape. Replies keep their text in a list,
# and some items (such as tool calls) have no role at all
def describe(item):
    role = item.get("role") or item.get("type", "item")
    content = item.get("content", "")
    if isinstance(content, list):
        content = " ".join(part.get("text", "") for part in content if isinstance(part, dict))
    return role, str(content)

# Example 1: Basic memory operations - get_items()
# 3. Read and add history
async def basic_memory_operations():
    """Demonstrates get_items, add_items, and session inspection from OpenAI SDK docs"""
    
    session = SQLiteSession("memory_demo", "operations.db")
    
    print("=== Basic Memory Operations ===")
    
    # Start conversation
    result = await Runner.run(root_agent, "Hello, my favorite color is blue.", session=session)
    print(f"Agent Response: {result.final_output}")
    
    # Demonstrate get_items() - retrieve conversation history
    items = await session.get_items()
    print(f"\n📋 Session Memory Inspection (get_items()):")
    print(f"   Total items in session: {len(items)}")
    for i, item in enumerate(items, 1):
        role, content = describe(item)
        content_preview = content[:50] + "..." if len(content) > 50 else content
        print(f"   {i}. [{role}]: {content_preview}")
    
    # Demonstrate add_items() - manually add conversation items
    print(f"\n➕ Adding Custom Items (add_items()):")
    custom_items = [
        {"role": "user", "content": "I also love hiking and photography."},
        {"role": "assistant", "content": "Wonderful! Blue, hiking, and photography - I'll remember these interests."}
    ]
    await session.add_items(custom_items)
    
    updated_items = await session.get_items()
    print(f"   Items after manual addition: {len(updated_items)} (was {len(items)})")
    
    # Continue conversation with enriched context
    result = await Runner.run(root_agent, "What hobbies do I have?", session=session)
    print(f"\n🤖 Agent with enriched context: {result.final_output}")
    
    return session

# Example 2: Using pop_item() for corrections (from OpenAI SDK docs)
# 4. Undo a turn (assumes a turn is two items)
async def conversation_corrections():
    """Demonstrates using pop_item to correct or undo conversation turns"""
    
    session = SQLiteSession("correction_demo", "corrections.db")
    
    print("\n=== Conversation Corrections with pop_item() ===")
    
    # Initial question with wrong math
    result = await Runner.run(root_agent, "What's 2 + 2?", session=session)
    print(f"❓ Original Question: What's 2 + 2?")
    print(f"🤖 Agent Answer: {result.final_output}")
    
    print(f"\n📊 Items before correction: {len(await session.get_items())}")
    
    # User wants to correct their question using pop_item()
    print(f"\n🔄 Correcting conversation using pop_item()...")
    
    # Remove assistant's response using pop_item()
    assistant_item = await session.pop_item()
    if assistant_item:
        print(f"   ↩️  Removed assistant response: {describe(assistant_item)[1][:50]}...")
    
    # Remove user's original question using pop_item()
    user_item = await session.pop_item()
    if user_item:
        print(f"   ↩️  Removed user question: {describe(user_item)[1]}")
    
    print(f"📊 Items after corrections: {len(await session.get_items())}")
    
    # Ask corrected question
    result = await Runner.run(root_agent, "What's 2 + 3?", session=session)
    print(f"\n✅ Corrected Question: What's 2 + 3?")
    print(f"🤖 New Answer: {result.final_output}")
    
    return session

# Example 3: clear_session() for session reset (from OpenAI SDK docs)
# 5. Erase history
async def session_management():
    """Demonstrates clear_session() and session lifecycle management"""
    
    session = SQLiteSession("management_demo", "management.db")
    
    print("\n=== Session Management with clear_session() ===")
    
    # Build up conversation history
    print("🏗️  Building conversation history...")
    await Runner.run(root_agent, "I work as a teacher.", session=session)
    await Runner.run(root_agent, "I teach mathematics.", session=session) 
    await Runner.run(root_agent, "I love solving puzzles.", session=session)
    
    items_before = await session.get_items()
    print(f"📊 Session contains {len(items_before)} items before clearing")
    
    # Test agent memory before clearing
    result = await Runner.run(root_agent, "What do I do for work?", session=session)
    print(f"🤖 Agent remembers: {result.final_output}")
    
    # Demonstrate clear_session() - removes all conversation history
    print(f"\n🧹 Clearing session with clear_session()...")
    await session.clear_session()
    
    items_after = await session.get_items()
    print(f"📊 Session contains {len(items_after)} items after clearing")
    
    # Test fresh conversation after clearing
    result = await Runner.run(root_agent, "Do you know anything about me?", session=session)
    print(f"🤖 Fresh conversation (no memory): {result.final_output}")
    
    return session

# Example 4: Advanced memory inspection with get_items(limit)
# 6. Fetch only recent items
async def memory_inspection():
    """Demonstrates get_items with limit parameter and detailed memory analysis"""
    
    session = SQLiteSession("inspection_demo", "inspection.db")
    
    print("\n=== Advanced Memory Inspection ===")
    
    # Build longer conversation for inspection
    conversation_items = [
        "Hello, I'm learning about AI.",
        "What is machine learning?",
        "How does deep learning work?", 
        "What's the difference between AI and ML?",
        "Can you explain neural networks?"
    ]
    
    print("🏗️  Building extended conversation...")
    for item in conversation_items:
        await Runner.run(root_agent, item, session=session)
    
    # Demonstrate get_items() with limit parameter (from SDK docs)
    print(f"\n🔍 Memory Inspection with get_items(limit=3):")
    recent_items = await session.get_items(limit=3)
    print(f"   Last 3 items (out of full conversation):")
    for i, item in enumerate(recent_items, 1):
        role, content = describe(item)
        content_preview = content[:60] + "..." if len(content) > 60 else content
        print(f"   {i}. [{role}]: {content_preview}")
    
    # Compare with full conversation
    all_items = await session.get_items()
    print(f"\n📊 Full conversation analysis:")
    print(f"   Total items in session: {len(all_items)}")
    print(f"   Recent items retrieved: {len(recent_items)}")
    
    # Count items by role
    user_items = [item for item in all_items if item.get('role') == 'user']
    assistant_items = [item for item in all_items if item.get('role') == 'assistant']
    print(f"   User messages: {len(user_items)}")
    print(f"   Assistant responses: {len(assistant_items)}")
    
    return session

# Main execution function
# 7. Runs everything
async def main():
    """Run all memory operations examples"""
    import asyncio
    
    print("🧠 OpenAI Agents SDK - Memory Operations Examples")
    print("=" * 60)
    
    await basic_memory_operations()
    await conversation_corrections()
    await session_management()
    await memory_inspection()
    
    print("\n✅ All memory operations examples completed!")
    print("Key operations demonstrated:")
    print("  • get_items() - Retrieve conversation history")
    print("  • add_items() - Manually add conversation items")
    print("  • pop_item() - Remove last item for corrections")
    print("  • clear_session() - Reset conversation history")
    print("  • get_items(limit=N) - Retrieve recent items only")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

### Multiple sessions
**What it does:** Separate memory per user and topic, and one session shared by a support and a sales agent.

Run from the `openai_agents` folder:
```bash
uv run 07_sessions/multi_sessions.py
```

**Code:** [`multi_sessions.py`](./multi_sessions.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from agents import Agent, Runner, SQLiteSession

# Create agents for multi-session demonstrations
# 2. Support and sales agents
support_agent = Agent(
    name="Support Agent",
    instructions="You are a customer support representative. Help with account and technical issues."
)

sales_agent = Agent(
    name="Sales Agent", 
    instructions="You are a sales representative. Help with product information and purchases."
)

# Example 1: Different users with separate sessions
# 3. Separate memory per user
async def multi_user_sessions():
    """Demonstrates separate sessions for different users"""
    
    print("=== Multi-User Sessions ===")
    
    # Create separate sessions for different users
    alice_session = SQLiteSession("user_alice", "multi_user.db")
    bob_session = SQLiteSession("user_bob", "multi_user.db")
    
    # Alice's conversation
    print("Alice's conversation:")
    result = await Runner.run(support_agent, "I forgot my password", session=alice_session)
    print(f"Alice: I forgot my password")
    print(f"Support: {result.final_output}")
    
    result = await Runner.run(support_agent, "My email is alice@example.com", session=alice_session)
    print(f"Alice: My email is alice@example.com")
    print(f"Support: {result.final_output}")
    
    # Bob's separate conversation
    print("\nBob's conversation:")
    result = await Runner.run(support_agent, "My app keeps crashing", session=bob_session)
    print(f"Bob: My app keeps crashing") 
    print(f"Support: {result.final_output}")
    
    # Alice continues her conversation (agent remembers her context)
    print("\nAlice continues:")
    result = await Runner.run(support_agent, "Did you find my account?", session=alice_session)
    print(f"Alice: Did you find my account?")
    print(f"Support: {result.final_output}")
    
    return alice_session, bob_session

# Example 2: Different conversation contexts
# 4. Separate memory per topic
async def context_based_sessions():
    """Demonstrates sessions for different conversation contexts"""
    
    print("\n=== Context-Based Sessions ===")
    
    # Different conversation contexts
    support_session = SQLiteSession("support_ticket_123", "contexts.db")
    sales_session = SQLiteSession("sales_inquiry_456", "contexts.db")
    
    # Support conversation
    print("Support context:")
    result = await Runner.run(support_agent, "I can't access my premium features", session=support_session)
    print(f"Customer: I can't access my premium features")
    print(f"Support: {result.final_output}")
    
    # Sales conversation
    print("\nSales context:")
    result = await Runner.run(sales_agent, "What premium features do you offer?", session=sales_session)
    print(f"Prospect: What premium features do you offer?")
    print(f"Sales: {result.final_output}")
    
    # Continue support conversation
    print("\nBack to support:")
    result = await Runner.run(support_agent, "I'm on the premium plan", session=support_session)
    print(f"Customer: I'm on the premium plan")
    print(f"Support: {result.final_output}")
    
    return support_session, sales_session

# Example 3: Shared session across different agents
# 5. One memory shared by two agents
async def shared_session_agents():
    """Demonstrates how different agents can share the same session"""
    
    print("\n=== Shared Session Across Agents ===")
    
    # Shared session for customer handoff scenario
    shared_session = SQLiteSession("customer_handoff", "shared.db")
    
    # Start with sales agent
    print("Starting with Sales Agent:")
    result = await Runner.run(
        sales_agent, 
        "I'm interested in your premium plan but have technical questions.",
        session=shared_session
    )
    print(f"Customer: I'm interested in your premium plan but have technical questions.")
    print(f"Sales: {result.final_output}")
    
    # Handoff to support agent (same session, so context is preserved)
    print("\nHandoff to Support Agent:")
    result = await Runner.run(
        support_agent,
        "Can you help me understand the technical requirements?", 
        session=shared_session
    )
    print(f"Customer: Can you help me understand the technical requirements?")
    print(f"Support: {result.final_output}")
    
    # Back to sales for closing
    print("\nBack to Sales Agent:")
    result = await Runner.run(
        sales_agent,
        "Thanks for the technical info. How do I upgrade?",
        session=shared_session
    )
    print(f"Customer: Thanks for the technical info. How do I upgrade?")
    print(f"Sales: {result.final_output}")
    
    return shared_session

# Example 4: Session organization strategies
# 6. Ways to name sessions
async def session_organization():
    """Demonstrates different session organization strategies"""
    
    print("\n=== Session Organization Strategies ===")
    
    # Strategy 1: User-based with timestamps
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d")
    user_daily_session = SQLiteSession(f"user_123_{timestamp}", "daily_sessions.db")
    
    # Strategy 2: Feature-based sessions
    chat_session = SQLiteSession("chat_feature_user_123", "feature_sessions.db")
    support_session = SQLiteSession("support_feature_user_123", "feature_sessions.db")
    
    # Strategy 3: Thread-based sessions
    thread_session = SQLiteSession("thread_abc123", "thread_sessions.db")
    
    # Demonstrate different approaches
    print("Daily user session:")
    result = await Runner.run(support_agent, "Daily check-in", session=user_daily_session)
    print(f"Response: {result.final_output}")
    
    print("\nFeature-specific chat:")
    result = await Runner.run(support_agent, "Chat feature question", session=chat_session)
    print(f"Response: {result.final_output}")
    
    print("\nThread-based conversation:")
    result = await Runner.run(support_agent, "Thread conversation", session=thread_session)
    print(f"Response: {result.final_output}")
    
    return user_daily_session, chat_session, thread_session

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    import asyncio
    asyncio.run(multi_user_sessions())
    asyncio.run(context_based_sessions())
    asyncio.run(shared_session_agents())
    asyncio.run(session_organization())
```
