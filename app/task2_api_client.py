import requests
import logging

API_URL = "https://jsonplaceholder.typicode.com/posts"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


FALLBACK_DOCS = [
    {
        "doc_id": -1,
        "title": "Fallback Document 1 (System Recovery)",
        "content": "Default cached document returned when the remote API is unavailable.",
        "word_count": 10,
    },
    {
        "doc_id": -2,
        "title": "Fallback Document 2 (Troubleshooting)",
        "content": "Check your internet connection or verify the REST endpoint configuration.",
        "word_count": 9,
    },
]


def transform_post(post: dict) -> dict:
    body_text = post.get("body", "").replace("\n", " ").strip()
    return {
        "doc_id": post.get("id"),
        "title": post.get("title", "").strip(),
        "content": body_text,
        "word_count": len(body_text.split()),
    }


def fetch_posts(url: str = API_URL, timeout: int = 10, limit: int = 5):
    logger.info(f"Initiating GET request to {url} (timeout={timeout}s)...")

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()

        data = response.json()
        transformed = [transform_post(post) for post in data[:limit]]

        logger.info(f"Successfully got and transformed {len(transformed)} documents")
        return transformed

    except requests.exceptions.Timeout:
        logger.error(f"Request timed out after {timeout} seconds while calling {url}.")
    except requests.exceptions.ConnectionError:
        logger.error(f"Failed to connect to {url}. Check network connectivity.")
    except requests.exceptions.HTTPError as err:
        logger.error(
            f"HTTP error occurred: {err} (Status Code: {response.status_code})"
        )
    except requests.exceptions.RequestException as err:
        logger.error(f"Unexpected request error: {err}")
    except Exception as err:
        logger.error(f"Unexpected processing error: {err}")

    # Fallback
    logger.warning("Returning fallback mock documents to prevent crash.")
    return FALLBACK_DOCS


if __name__ == "__main__":
    print("\nTest 1: Normal Live Request")
    docs = fetch_posts()
    for d in docs:
        print(f"[{d['doc_id']}] {d['title']} ({d['word_count']} words)")

    print("\nTest 2: Simulating Failure with a Broken URL")
    broken_url = "https://jsonplaceholder.typicode.com/invalid_endpoint_404"
    fallback_docs = fetch_posts(url=broken_url)
    for d in fallback_docs:
        print(f"[{d['doc_id']}] {d['title']} ({d['word_count']} words)")
