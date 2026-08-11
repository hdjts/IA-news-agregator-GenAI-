import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from google import genai
from pydantic import BaseModel, Field
from dotenv import load_dotenv


ENV_PATH = Path(__file__).resolve().parents[2] / "docker" / ".env"
load_dotenv(ENV_PATH)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


class EmailIntroduction(BaseModel):
    greeting: str = Field(
        description="Personalized greeting with user's name and date"
    )
    introduction: str = Field(
        description="2-3 sentence overview of the top ranked articles"
    )


class RankedArticleDetail(BaseModel):
    digest_id: str
    rank: int
    relevance_score: float
    title: str
    summary: str
    url: str
    article_type: str
    reasoning: Optional[str] = None


class EmailDigestResponse(BaseModel):
    introduction: EmailIntroduction
    articles: List[RankedArticleDetail]
    total_ranked: int
    top_n: int

    def to_markdown(self) -> str:
        markdown = f"{self.introduction.greeting}\n\n"
        markdown += f"{self.introduction.introduction}\n\n"
        markdown += "---\n\n"

        for article in self.articles:
            markdown += f"## #{article.rank} - {article.title}\n\n"
            markdown += f"{article.summary}\n\n"
            markdown += (
                f"**Relevance:** {article.relevance_score:.1f}/10\n\n"
            )
            markdown += f"[Read more →]({article.url})\n\n"
            markdown += "---\n\n"

        return markdown


EMAIL_PROMPT = """
You are an expert email writer specializing in creating engaging,
personalized AI news digests.

Write a warm, professional introduction for a daily AI news digest.

Requirements:
- Greet the user by name
- Include the current date
- Briefly preview the most important themes in the ranked articles
- Keep the introduction to 2-3 sentences
- Be concise, professional and engaging
- Avoid marketing hype
"""


class EmailAgent:
    def __init__(self, user_profile: dict):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found")

        self.client = genai.Client(api_key=GEMINI_API_KEY)

        # Current low-cost replacement for 3.1 Flash-Lite
        self.model = "gemini-3.5-flash-lite"

        self.user_profile = user_profile

    def generate_introduction(
        self,
        ranked_articles: List[dict]
    ) -> EmailIntroduction:

        current_date = datetime.now().strftime("%B %d, %Y")

        if not ranked_articles:
            return EmailIntroduction(
                greeting=(
                    f"Hey {self.user_profile['name']}, "
                    f"here is your AI news digest for {current_date}."
                ),
                introduction="No relevant articles were selected today."
            )

        top_articles = ranked_articles[:10]

        article_summaries = "\n".join([
            (
                f"{article['rank']}. {article['title']} "
                f"(Score: {article['relevance_score']:.1f}/10)"
            )
            for article in top_articles
        ])

        user_prompt = f"""
User: {self.user_profile["name"]}
Date: {current_date}

Top ranked AI news:

{article_summaries}

Generate the greeting and short introduction.
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=user_prompt,
                config={
                    "system_instruction": EMAIL_PROMPT,
                    "response_mime_type": "application/json",
                    "response_schema": EmailIntroduction,
                    "temperature": 0.7,
                },
            )

            return response.parsed

        except Exception as e:
            print(f"GEMINI EMAIL ERROR: {type(e).__name__}: {e}")

            return EmailIntroduction(
                greeting=(
                    f"Hey {self.user_profile['name']}, "
                    f"here is your AI news digest for {current_date}."
                ),
                introduction=(
                    "Here are today's top AI stories, "
                    "ranked according to your interests."
                )
            )

    def create_email_digest_response(
        self,
        ranked_articles: List[dict],
        total_ranked: int,
        limit: int = 10
    ) -> EmailDigestResponse:

        top_articles = ranked_articles[:limit]

        introduction = self.generate_introduction(top_articles)

        articles = [
            RankedArticleDetail(**article)
            for article in top_articles
        ]

        return EmailDigestResponse(
            introduction=introduction,
            articles=articles,
            total_ranked=total_ranked,
            top_n=len(articles)
        )