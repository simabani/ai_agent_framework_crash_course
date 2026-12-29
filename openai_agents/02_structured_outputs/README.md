👩‍💻 **Built by Sima Banijamali**<br>
Staff AI Product Manager building governed enterprise AI agents and 0 → 1 AI products.

[LinkedIn](https://www.linkedin.com/in/simaban/) · [Portfolio & Talks](https://simabani.lovable.app/) · [1:1 PM Mentoring](https://topmate.io/simab) · [GitHub @simabani](https://github.com/simabani)

---

# 2. Structured Outputs

[Course overview](../README.md)

## Goal
Get typed data back from an agent instead of free text.

## What you'll learn
- Define a schema with `BaseModel`, `Field`, `Enum` and `Optional`
- Attach it to an agent with `output_type`

## Key takeaways
- A schema makes the output usable by other software.
- It enforces the shape of the answer, not whether it is true.
- Use an `Enum` when only certain values are allowed.

## Examples

### Support ticket
**What it does:** Turns a complaint such as "I can't log into my account and it's urgent!" into a ticket with title, description, priority, category and estimated resolution time.

> **Known issue:** `category` is a free string, so values outside the listed ones can appear.

Run from the `openai_agents` folder:
```bash
uv run 02_structured_outputs/support_ticket_agent.py
```

**Code:** [`support_ticket_agent.py`](./support_ticket_agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from typing import List, Optional
from enum import Enum
from agents import Agent
from pydantic import BaseModel, Field

# 2. Allowed priority values
class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# 3. The ticket form the model must fill in
class SupportTicket(BaseModel):
    title: str = Field(description="A concise summary of the issue")
    description: str = Field(description="Detailed description of the problem")
    priority: Priority = Field(description="The ticket priority level")
    category: str = Field(description="The department this ticket belongs to")
    steps_to_reproduce: Optional[List[str]] = Field(
        description="Steps to reproduce the issue (for technical problems)",
        default=None
    )
    estimated_resolution_time: str = Field(
        description="Estimated time to resolve this issue"
    )

# 4. The agent; output_type makes it return a SupportTicket
root_agent = Agent(
    name="Support Ticket Creator",
    instructions="""
    You are a support ticket creation assistant that converts customer complaints 
    into well-structured support tickets.
    
    Based on customer descriptions, create structured support tickets with:
    - Clear, concise titles
    - Detailed problem descriptions
    - Appropriate priority levels (low/medium/high/critical)
    - Correct categories (technical/billing/account/product/general)
    - Steps to reproduce for technical issues
    - Realistic resolution time estimates
    
    IMPORTANT: Response must be valid JSON matching the SupportTicket schema.
    """,
    output_type=SupportTicket
)

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    from agents import Runner
    result = Runner.run_sync(root_agent, "I can't log into my account and it's urgent!")
    print(result.final_output)
```

### Product review
**What it does:** Turns a review into a rating from 1 to 5, sentiment, positives, negatives, a recommendation flag and a summary.

Run from the `openai_agents` folder:
```bash
uv run 02_structured_outputs/product_review_agent.py
```

**Code:** [`product_review_agent.py`](./product_review_agent.py)
```python
# Adapted from Shubham Saboo's awesome-llm-apps (Apache-2.0).
# Added: section comments, .env loading and, where the original had none, a run block.
# Added: loads OPENAI_API_KEY from the .env file
from dotenv import load_dotenv
load_dotenv()

# 1. Imports
from typing import List, Optional
from enum import Enum
from agents import Agent
from pydantic import BaseModel, Field

# 2. Allowed sentiment values
class Sentiment(str, Enum):
    VERY_POSITIVE = "very_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"

# 3. Fields extracted from each review; ge/le limit the rating
class ProductReview(BaseModel):
    product_name: Optional[str] = Field(description="Product name if mentioned", default=None)
    rating: int = Field(description="Star rating (1-5)", ge=1, le=5)
    sentiment: Sentiment = Field(description="Overall sentiment of the review")
    main_positives: List[str] = Field(description="Main positive points mentioned", default=[])
    main_negatives: List[str] = Field(description="Main negative points mentioned", default=[])
    would_recommend: Optional[bool] = Field(description="Whether reviewer would recommend", default=None)
    summary: str = Field(description="Brief summary of the review")

# 4. The agent, with rating rules for consistency
root_agent = Agent(
    name="Product Review Analyzer",
    instructions="""
    You are a product review analysis expert that extracts structured data 
    from customer product reviews.
    
    Analyze the review text and extract:
    - Product name if mentioned
    - Star rating (1-5) based on review tone
    - Sentiment classification (very_positive to very_negative)
    - Main positive and negative points
    - Whether they would recommend (if stated or implied)
    - Brief summary
    
    RATING GUIDELINES:
    - 5 stars: Excellent, highly satisfied, "amazing", "perfect"
    - 4 stars: Good, satisfied, minor issues
    - 3 stars: Okay, mixed feelings, "decent"
    - 2 stars: Poor, unsatisfied, significant issues
    - 1 star: Terrible, very unsatisfied, "worst"
    
    IMPORTANT: Response must be valid JSON matching the ProductReview schema.
    """,
    output_type=ProductReview
)

# ---- Run it (added; not in the original file) ----
if __name__ == "__main__":
    from agents import Runner
    review = "This laptop is amazing! Great performance, long battery life, but a bit heavy."
    result = Runner.run_sync(root_agent, f"Analyze this review: {review}")
    print(result.final_output)
```
