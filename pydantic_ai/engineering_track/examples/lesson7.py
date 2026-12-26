from dataclasses import dataclass
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

# Toy internal wiki (in real life this is Postgres/pgvector, Elasticsearch, etc.)
COMPANY_DOCS = [
    {'id': 'IT-01', 'text': 'VPN disconnecting: update Cisco AnyConnect to v5.2 and reconnect to eu-west.'},
    {'id': 'IT-02', 'text': 'Password reset: visit id.corp.internal and click Reset via Okta.'},
    {'id': 'HR-05', 'text': 'Meal expenses: up to $75/day while traveling. Submit receipts in Expensify.'},
]


@dataclass
class DocsDeps:
    docs: list[dict]


class CitedAnswer(BaseModel):
    answer: str
    sources: list[str] = Field(description='Doc IDs used to answer, e.g. ["IT-01"]')


rag_helpdesk = Agent(
    'openai:gpt-4o-mini',
    deps_type=DocsDeps,
    output_type=CitedAnswer,
    instructions=(
        'Answer internal company policy questions ONLY using results from search_docs. '
        'Always include the exact doc IDs in sources. '
        'If nothing matches, say you could not find a policy.'
    ),
)


@rag_helpdesk.tool
def search_docs(ctx: RunContext[DocsDeps], query: str) -> list[dict]:
    """Search internal company docs by matching words in the query."""
    words = [w for w in query.lower().split() if len(w) >= 3]
    print(f'  [tool called] search_docs(query={query!r})')
    return [
        d for d in ctx.deps.docs
        if any(w in d['text'].lower() for w in words)
    ]


result = rag_helpdesk.run_sync(
    'How much can I spend on meals when traveling?',
    deps=DocsDeps(docs=COMPANY_DOCS),
)
print('Answer:', result.output.answer)
print('Sources:', result.output.sources)
