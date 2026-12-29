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
