from pydantic import BaseModel
from docling.document_converter import DocumentConverter
from typing import List
import feedparser
from datetime import datetime , timezone , timedelta

class OpenAIArticle ( BaseModel):
    title : str
    description : str
    url : str
    guid : str
    published_at : str
    category : str

class OpenAIScraper:
    def __init__(self):
        self.rss_url = "https://openai.com/news/rss.xml"
        self.converter = DocumentConverter()

    def get_articles(self, hours =24) -> List[OpenAIArticle]:
       feed = feedparser.parse(self.rss_url) 
       if not feed.entries:
           return []

       cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
       articles = []

       for entry in feed.entries:
           published_parsed = getattr(entry, "published_parsed", None)
           if not published_parsed:
                continue

           published_time = datetime(*published_parsed[:6], tzinfo=timezone.utc)
           if published_time >= cutoff_time:
               article = OpenAIArticle(
                   title=entry.title,
                   description=entry.get("description", ""),
                   url=entry.link,
                   guid=entry.get("id", ""),
                   published_at =entry.published,
                   category=entry.get("category", "")
               )
               articles.append(article)

           return articles

if __name__ == "__main__":
    scraper = OpenAIScraper()
    articles: List[OpenAIArticle] = scraper.get_articles(hours=200)
    print("Number of articles:", len(articles))

    for article in articles:
        print(article.title)
        print(article.published_at)

           