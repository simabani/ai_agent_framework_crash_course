from dataclasses import dataclass
from typing import Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


# 1. INPUT CONTEXT (deps): Set by the carrier's login portal, NEVER typed in chat
@dataclass
class TenantSession:
    tenant_id: str
    company_name: str
    tier: Literal['VIP Cold-Chain', 'Standard']


# 2. OUTPUT CONTRACT (output_type): Guaranteed fields for the carrier's CRM/UI
class SupportDecision(BaseModel):
    category: Literal['shipping', 'refund', 'sla', 'other'] = Field(
        description="Use 'refund' for any damage report, credit, or refund request."
    )
    escalate_to_human: bool = Field(
        description='True if refund > $500, pharma/cold-chain spoilage, or angry executive escalation'
    )
    confidence: float = Field(ge=0.0, le=1.0)
    reply: str = Field(description='Helpful response shown to the customer')


agent = Agent(
    'openai:gpt-4o-mini',
    deps_type=TenantSession,
    output_type=SupportDecision,
    instructions=(
        'You are the B2B Shipment & Claims Support Agent. '
        'Classify every message accurately. '
        'MANDATORY PRD RULE: Set escalate_to_human=True whenever a customer mentions '
        'cold-chain/pharma spoilage OR asks for a refund over $500. '
        'You do not have live database tools yet, so ask for shipment IDs or gather details politely.'
    ),
)


@agent.instructions
def inject_tenant_context(ctx: RunContext[TenantSession]) -> str:
    return (
        f'Logged-in customer: {ctx.deps.company_name} '
        f'(tenant_id={ctx.deps.tenant_id}, tier={ctx.deps.tier}).'
    )


TENANTS = {
    '1': TenantSession('medsupply', 'MedSupply Co.', 'VIP Cold-Chain'),
    '2': TenantSession('freshfoods', 'FreshFoods Inc.', 'Standard'),
}

print('=== B2B Shipment & Claims Agent — Lab 1: Typed Product Contract ===')
print('Choose simulated customer login:')
print('  1) MedSupply Co.   (VIP Cold-Chain tier)')
print('  2) FreshFoods Inc. (Standard tier)')
choice = input('Select 1 or 2 [default 1]: ').strip() or '1'
session = TENANTS.get(choice, TENANTS['1'])

print(f'\nLogged in as {session.company_name} ({session.tier}). Type "quit" to exit.')
history = []

while True:
    msg = input('\nCustomer: ').strip()
    if not msg:
        continue
    if msg.lower() == 'quit':
        break

    result = agent.run_sync(msg, deps=session, message_history=history)
    history = result.all_messages()
    out = result.output

    print('\n  --- Structured CRM Payload (SupportDecision) ---')
    print(f'  category:          {out.category}')
    print(f'  escalate_to_human: {out.escalate_to_human}')
    print(f'  confidence:        {out.confidence:.2f}')
    print(f'  reply:             {out.reply}')
