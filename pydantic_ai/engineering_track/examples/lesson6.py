from dataclasses import dataclass, field
from typing import Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


# A fake company backend so you can run this right now without a real DB
class FakeCompanyDB:
    def __init__(self):
        self.pto_days = {'E-104': 12, 'E-209': 5}
        self.tickets: list[dict] = []

    def get_pto(self, employee_id: str) -> int:
        return self.pto_days.get(employee_id, 0)

    def create_ticket(self, employee_id: str, team: str, summary: str) -> str:
        ticket_id = f'TKT-{len(self.tickets) + 1001}'
        self.tickets.append({'id': ticket_id, 'employee_id': employee_id, 'team': team, 'summary': summary})
        return ticket_id


@dataclass
class EmployeeSession:
    employee_id: str
    name: str
    db: FakeCompanyDB = field(default_factory=FakeCompanyDB)


class HelpDeskReply(BaseModel):
    team: Literal['it', 'hr', 'general']
    ticket_id: str | None = Field(default=None, description='Ticket ID if one was created')
    reply: str


helpdesk = Agent(
    'openai:gpt-4o-mini',
    deps_type=EmployeeSession,
    output_type=HelpDeskReply,
    instructions=(
        'You are the Employee IT & HR HelpDesk assistant. '
        'Use tools to check PTO or create tickets — never guess data.'
    ),
)


# Tool 1: Needs ctx.deps because it looks up THIS employee's PTO
@helpdesk.tool
def check_my_pto(ctx: RunContext[EmployeeSession]) -> int:
    """Return the remaining PTO (vacation) days for the logged-in employee."""
    return ctx.deps.db.get_pto(ctx.deps.employee_id)


# Tool 2: Creates a real ticket in the DB
@helpdesk.tool
def open_ticket(
    ctx: RunContext[EmployeeSession],
    team: Literal['it', 'hr'],
    summary: str,
) -> str:
    """Create a support ticket for the logged-in employee and return its ID."""
    return ctx.deps.db.create_ticket(ctx.deps.employee_id, team, summary)


# Tool 3: Pure helper (doesn't need ctx.deps) -> use @tool_plain
@helpdesk.tool_plain
def office_wifi_network() -> str:
    """Return the name of the corporate guest Wi-Fi network."""
    return 'Corp-Guest'


# Try both questions!
db = FakeCompanyDB()
alice = EmployeeSession(employee_id='E-104', name='Alice', db=db)

res1 = helpdesk.run_sync('How many vacation days do I have left?', deps=alice)
print('PTO question:', res1.output)

res2 = helpdesk.run_sync('My laptop screen cracked, please open a ticket.', deps=alice)
print('Ticket question:', res2.output)
print('Saved in DB:', db.tickets)
