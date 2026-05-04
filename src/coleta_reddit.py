from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Iterable
#RECOMENDO VOCES BAIXAREM A EXTENSAO RAINBOW CSV
import nltk
import pandas as pd
import praw
from dotenv import load_dotenv
from nltk.sentiment import SentimentIntensityAnalyzer


COMMENT_COLUMN = "coment\u00e1rio"
IGNORED_COMMENT_BODIES = {"[deleted]", "[removed]", "deleted", "removed"}


def classify_sentiment(text: str, analyzer: SentimentIntensityAnalyzer) -> str:
    compound = analyzer.polarity_scores(text or "")["compound"]

    if compound >= 0.05:
        return "positivo"
    if compound <= -0.05:
        return "negativo"
    return "neutro"


def create_reddit_client() -> praw.Reddit:
    load_dotenv()

    required_vars = [
        "REDDIT_CLIENT_ID",
        "REDDIT_CLIENT_SECRET",
        "REDDIT_USER_AGENT",
    ]
    missing = [name for name in required_vars if not os.getenv(name)]
    if missing:
        missing_text = ", ".join(missing)
        raise RuntimeError(f"Credenciais ausentes: {missing_text}")

    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ["REDDIT_USER_AGENT"],
    )

# Retorna o nome do autor, tratando usuarios deletados
def author_name(author: object) -> str | None:
    return str(author) if author is not None else None


def post_to_row(submission: praw.models.Submission, analyzer: SentimentIntensityAnalyzer) -> dict:
    text = submission.selftext or ""
    sentiment_text = f"{submission.title} {text}".strip()

    return {
        "subreddit": str(submission.subreddit),
        "title": submission.title,
        "text": text,
        "upvotes": submission.score,
        "downvotes": 0,
        "sentimento": classify_sentiment(sentiment_text, analyzer),
        "author": author_name(submission.author),
        "submission_id": submission.id,
        "data": pd.to_datetime(submission.created_utc, unit="s").strftime("%Y-%m-%d %H:%M:%S"),
    }

#aqui ele percorre recursivamente a arvore de comentarios mantendo a profundidade
def iter_comments(comment_forest: Iterable, depth: int = 0) -> Iterable[tuple[object, int]]:
    for comment in comment_forest:
        yield comment, depth
        yield from iter_comments(comment.replies, depth + 1)


def comments_to_rows(
    submission: praw.models.Submission,
    analyzer: SentimentIntensityAnalyzer,
) -> list[dict]:
    submission.comments.replace_more(limit=None)
    rows = []

    for comment, depth in iter_comments(submission.comments):
        body = (comment.body or "").strip()
        if not body or body.lower() in IGNORED_COMMENT_BODIES:
            continue

        rows.append(
            {
                COMMENT_COLUMN: body,
                "sentimento": classify_sentiment(body, analyzer),
                "upvotes": comment.score,
                "depth": depth,
                "autor": author_name(comment.author),
                "data": pd.to_datetime(comment.created_utc, unit="s").strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    return rows


def save_csv(rows: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_path, index=False, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Coleta dados de um post do Reddit com PRAW.")
    parser.add_argument("--submission-id", required=True, help="ID do post do Reddit.")
    parser.add_argument(
        "--post-output",
        default="data/post_coletado.csv",
        help="Caminho do CSV de saida do post.",
    )
    parser.add_argument(
        "--comments-output",
        default="data/comentarios_coletados.csv",
        help="Caminho do CSV de saida dos comentarios.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    nltk.download("vader_lexicon", quiet=True)
    analyzer = SentimentIntensityAnalyzer()
    reddit = create_reddit_client()
    submission = reddit.submission(id=args.submission_id)

    post_row = post_to_row(submission, analyzer)
    comment_rows = comments_to_rows(submission, analyzer)

    save_csv([post_row], Path(args.post_output))
    save_csv(comment_rows, Path(args.comments_output))

    print(f"Post salvo em: {args.post_output}")
    print(f"Comentarios salvos em: {args.comments_output}")
    print(f"Total de comentarios validos: {len(comment_rows)}")


if __name__ == "__main__":
    main()
