from dataclasses import dataclass
from typing import Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


# 1. What OUR code passes IN for the current user (dependencies)
@dataclass
class EmployeeSession:
    employee_id: str
    name: str
    department: str


# 2. What the LLM MUST return OUT (structured output)
class HelpDeskReply(BaseModel):
    team: Literal['it', 'hr', 'general']
    needs_ticket: bool = Field(description='True if a human needs to take action')
    reply: str = Field(description='Friendly message shown to the employee')


# 3. Build the typed agent
helpdesk = Agent(
    'openai:gpt-4o-mini',
    deps_type=EmployeeSession,
    output_type=HelpDeskReply,
    instructions=(
        'You are the Employee IT & HR HelpDesk assistant. '
        'Route the request to the right team and decide if a ticket is needed.'
    ),
)


# 4. Dynamic instructions: inject who is currently logged in
@helpdesk.instructions
def who_is_asking(ctx: RunContext[EmployeeSession]) -> str:
    return (
        f'The employee asking is {ctx.deps.name} '
        f'(ID: {ctx.deps.employee_id}, Dept: {ctx.deps.department}).'
    )


# 5. Run it for Alice
alice = EmployeeSession(employee_id='E-104', name='Alice', department='Engineering')
result = helpdesk.run_sync('My laptop screen just cracked!', deps=alice)

# Because output_type=HelpDeskReply, these are guaranteed real Python fields:
print('Team:', result.output.team)
print('Needs ticket:', result.output.needs_ticket)
print('Reply:', result.output.reply)
