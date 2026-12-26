from pydantic_ai import Agent

# 1. Create the agent with a model and instructions.
helpdesk = Agent(
    'openai:gpt-4o-mini',
    instructions=(
        'You are the friendly IT helpdesk assistant for internal employees. '
        'Give short, practical answers. If you do not know company-specific '
        'data (like someone\'s PTO balance), say so honestly.'
    ),
)

# 2. Send an employee's question to the agent.
result = helpdesk.run_sync('My laptop is slow after an update. What should I try first?')

# 3. Print the reply.
print(result.output)
