from dataclasses import dataclass
from typing import Optional
from collections import Counter
import re
import os
import json
from pathlib import Path

from nltk.stem import PorterStemmer

STOP_WORDS = {
    "the",
    "is",
    "on",
    "and",
    "do",
    "i",
    "my",
    "to",
    "from",
    "or",
    "can",
    "how",
    "what",
    "after",
}
stemmer = PorterStemmer()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


@dataclass
class Ticket:
    ticket_id: str
    category: str
    query: Optional[str]
    status: str
    tokens: Optional[list[str]] = None


def clean_tickets(tickets: list[Ticket]) -> list[Ticket]:
    seen_ids = set()
    cleaned_tickets = []

    for ticket in tickets:
        # remove duplicate id
        if not ticket.ticket_id or ticket.ticket_id in seen_ids:
            continue

        # remove invalid tickets
        if (
            ticket.query is None
            or not isinstance(ticket.query, str)
            or not ticket.query.strip()
        ):
            continue

        # Clean HTML and whitespace
        # first replacing html tag with space, and then later, filtering extra whitespace
        cleaned_query = re.sub(r"<[^>]+>", " ", ticket.query)
        cleaned_query = re.sub(r"\s+", " ", cleaned_query).strip()
        if not cleaned_query:
            continue

        seen_ids.add(ticket.ticket_id)
        ticket.query = cleaned_query
        cleaned_tickets.append(ticket)

    return cleaned_tickets


def preprocess_text(text) -> list[str]:
    if not text:
        return []

    text = text.lower()

    tokens = re.findall(r"\b[a-z0-9]+\b", text)
    cleaned_tokens = [stemmer.stem(word) for word in tokens if word not in STOP_WORDS]

    return cleaned_tokens


def analyze_tickets(cleaned_tickets):
    counter = {}

    all_keywords = []
    enriched_records = []

    for ticket in cleaned_tickets:
        # Counting based on category
        counter[ticket.category] = counter.get(ticket.category, 0) + 1

        # tokens
        tokens = preprocess_text(ticket.query)
        ticket.tokens = tokens

        all_keywords.extend(tokens)
        enriched_records.append(ticket.__dict__)

    keyword_counts = Counter(all_keywords)
    top_5_keywords = keyword_counts.most_common(5)

    print("Category Counts", counter)
    for word, count in top_5_keywords:
        print(f"  {word}: {count}")

    os.makedirs("data", exist_ok=True)
    with open("data/cleaned_tickets.json", "w", encoding="utf-8") as f:
        json.dump(enriched_records, f, indent=2)

    return {
        "category_counts": counter,
        "top_5_keywords": top_5_keywords,
        "cleaned_tickets": enriched_records,
    }


if __name__ == "__main__":
    input_file = DATA_DIR / "support_tickets.json"

    with open(input_file, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    tickets = [Ticket(**t) for t in raw_data]
    cleaned = clean_tickets(tickets)
    results = analyze_tickets(cleaned)
