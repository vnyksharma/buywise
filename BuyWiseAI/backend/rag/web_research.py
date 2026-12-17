
from datetime import datetime, timezone
from urllib.parse import urlparse

from ddgs import DDGS

from backend.rag.vector_store import add_web_knowledge


# --------------------------------------------------
# WEB SEARCH CONFIGURATION
# --------------------------------------------------

MAX_SEARCH_RESULTS = 5


# --------------------------------------------------
# SEARCH THE WEB AND SAVE KNOWLEDGE
# --------------------------------------------------

def search_web_and_save(
    query: str,
    max_results: int = MAX_SEARCH_RESULTS
):
    """
    Search the web, collect useful result snippets,
    save them in ChromaDB and return the results.
    """

    if not query or not query.strip():
        return {
            "status": "error",
            "message": "Search query cannot be empty.",
            "results": []
        }

    try:

        search_results = DDGS().text(
            query,
            max_results=max_results
        )

        saved_results = []

        for item in search_results:

            title = item.get("title", "").strip()
            body = item.get("body", "").strip()
            url = item.get("href", "").strip()

            if not body or not url:
                continue

            parsed_url = urlparse(url)
            domain = parsed_url.netloc.lower()

            # Store title and search-result text.
            content = (
                f"Title: {title}\n"
                f"Information: {body}\n"
                f"Source: {url}"
            )

            try:

                save_result = add_web_knowledge(
                    title=title or "Web search result",
                    content=content,
                    source_url=url,
                    source_domain=domain,
                    topic=query,
                    retrieved_at=datetime.now(
                        timezone.utc
                    ).isoformat()
                )

                saved_results.append({
                    "title": title,
                    "content": body,
                    "url": url,
                    "domain": domain,
                    "saved": True,
                    "document_id": save_result["document_id"]
                })

            except Exception as save_error:

                print(
                    f"Could not save web result: {save_error}"
                )

                saved_results.append({
                    "title": title,
                    "content": body,
                    "url": url,
                    "domain": domain,
                    "saved": False
                })

        return {
            "status": "success",
            "query": query,
            "total_results": len(saved_results),
            "results": saved_results
        }

    except Exception as error:

        print(f"Web research error: {error}")

        return {
            "status": "error",
            "message": str(error),
            "results": []
        }


# --------------------------------------------------
# FORMAT WEB RESULTS FOR AI
# --------------------------------------------------

def format_web_results(results: list):

    if not results:
        return "No useful web information was found."

    formatted = []

    for index, item in enumerate(results, start=1):

        formatted.append(
            f"""
Source {index}: {item.get('title', 'Unknown')}

Information:
{item.get('content', '')}

URL:
{item.get('url', '')}
"""
        )

    return "\n".join(formatted)
