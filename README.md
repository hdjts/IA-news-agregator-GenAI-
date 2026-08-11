# AI News Aggregator

AI News Aggregator is an end-to-end pipeline designed to collect, process, summarize, rank, and deliver personalized artificial intelligence news.

The goal of the project is to reduce the amount of time spent manually searching through AI news by automatically selecting the most relevant content according to a user's interests and technical background.

## How It Works

The pipeline collects AI-related content from several sources:

- YouTube channels
- OpenAI News
- Anthropic News, Research, and Engineering

The collected content is stored in a PostgreSQL database before going through several processing stages.

For YouTube videos, the system retrieves transcripts when they are available.

For Anthropic articles, the full article content is extracted and converted into Markdown using Docling.

Once the content has been enriched, Google Gemini generates a concise digest for each item. Each digest contains a short title and a summary highlighting the most important information.

The generated digests are then passed to a personalized curation system.

## Personalized Curation

The project includes a user profile describing:

- Professional background
- Expertise level
- AI interests
- Content preferences

The Curator Agent uses this profile together with Google Gemini to evaluate each digest.

Each article receives:

- A relevance score between 0 and 10
- A ranking position
- A short explanation of why the content is relevant to the user

This allows the system to prioritize technically relevant and useful content while reducing less relevant or overly promotional news.

## AI Agents

The project uses several specialized AI agents.

### Digest Agent

The Digest Agent transforms raw or enriched content into concise summaries.

It focuses on extracting the main technical information, practical implications, and significance of each article or video.

### Curator Agent

The Curator Agent ranks the generated digests according to the user's profile, interests, and expertise level.

This ranking step is separated from summarization, meaning the same digest could later be ranked differently for different users.

### Email Agent

The Email Agent prepares a personalized introduction for the final newsletter based on the highest-ranked articles.

## Email Digest

After ranking, the most relevant articles are selected for the final personalized newsletter.

The email contains:

- A personalized introduction
- Ranked AI news
- Article summaries
- Relevance scores
- Links to the original content

Both HTML and text versions of the newsletter are generated before being sent through Gmail.

## Data Storage

PostgreSQL is used to persist the collected and processed information.

The system stores:

- YouTube videos
- OpenAI articles
- Anthropic articles
- Generated AI digests

The repository layer also prevents duplicate content from being inserted or summarized multiple times.

## Technologies

The project is built with:

- Python
- PostgreSQL
- Docker
- SQLAlchemy
- Pydantic
- Google Gemini
- Docling
- YouTube Transcript API
- RSS / Feedparser
- Gmail SMTP
- uv
