import logging
from datetime import datetime

from app.agent.email_agent import (
    EmailAgent,
    RankedArticleDetail,
    EmailDigestResponse,
)
from app.agent.curator_agent import CuratorAgent
from app.profiles.user_profile import USER_PROFILE
from app.database.repository import Repository
from app.services.email import send_email, digest_to_html


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def generate_email_digest(
    hours: int = 24,
    top_n: int = 10
) -> EmailDigestResponse:

    curator = CuratorAgent(USER_PROFILE)
    email_agent = EmailAgent(USER_PROFILE)
    repo = Repository()

    # 1. Get recent digests
    digests = repo.get_recent_digests(hours=hours)
    total = len(digests)

    if total == 0:
        logger.warning(
            f"No digests found from the last {hours} hours"
        )
        raise ValueError("No digests available")

    logger.info(
        f"Ranking {total} digests for email generation"
    )

    # 2. Rank digests
    ranked_articles = curator.rank_digests(digests)

    if not ranked_articles:
        logger.error("Failed to rank digests")
        raise ValueError("Failed to rank articles")

    ranked_articles.sort(key=lambda article: article.rank)

    # 3. Make lookup easier
    digest_map = {
        digest["id"]: digest
        for digest in digests
    }

    logger.info(
        f"Generating email digest with top {top_n} articles"
    )

    # 4. Combine ranking + digest information
    article_details = []

    for ranked in ranked_articles:
        digest = digest_map.get(ranked.digest_id)

        if not digest:
            continue

        article_details.append(
            RankedArticleDetail(
                digest_id=ranked.digest_id,
                rank=ranked.rank,
                relevance_score=ranked.relevance_score,
                reasoning=ranked.reasoning,
                title=digest["title"],
                summary=digest["summary"],
                url=digest["url"],
                article_type=digest["article_type"],
            )
        )

    # 5. Generate email content
    email_digest = email_agent.create_email_digest_response(
        ranked_articles=[
            article.model_dump()
            for article in article_details
        ],
        total_ranked=len(article_details),
        limit=top_n,
    )

    logger.info("Email digest generated successfully")

    logger.info("\n=== Email Introduction ===")
    logger.info(email_digest.introduction.greeting)
    logger.info(email_digest.introduction.introduction)

    return email_digest


def send_digest_email(
    hours: int = 24,
    top_n: int = 10
) -> dict:

    try:
        # 1. Generate digest
        result = generate_email_digest(
            hours=hours,
            top_n=top_n
        )

        # 2. Generate plain text + HTML
        markdown_content = result.to_markdown()
        html_content = digest_to_html(result)

        # 3. Email subject
        current_date = datetime.now().strftime("%B %d, %Y")

        subject = f"Daily AI News Digest - {current_date}"

        # 4. Send
        send_email(
            subject=subject,
            body_text=markdown_content,
            body_html=html_content,
        )

        logger.info("Email sent successfully!")

        return {
            "success": True,
            "subject": subject,
            "articles_count": len(result.articles),
        }

    except ValueError as e:
        logger.error(f"Email generation error: {e}")

        return {
            "success": False,
            "error": str(e),
        }

    except Exception as e:
        logger.error(f"Email sending error: {e}")

        return {
            "success": False,
            "error": str(e),
        }


if __name__ == "__main__":
    result = send_digest_email(hours=500,top_n=10)

    if result["success"]:
        print("\n=== Email Digest Sent ===")
        print(f"Subject: {result['subject']}")
        print(f"Articles: {result['articles_count']}")
    else:
        print(f"Error: {result['error']}")