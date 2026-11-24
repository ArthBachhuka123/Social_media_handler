from ddgs import DDGS
from ddgs.exceptions import DDGSException, RatelimitException, TimeoutException
from langchain_core.tools import tool

NO_RESULTS = "No results found. Try a shorter query with fewer, more general keywords."


@tool
def web_search(query: str) -> list[dict] | str:
    """Search the web for recent information, news, trends, or statistics.

    Use short keyword queries of 3-6 words, e.g. 'AI agents enterprise adoption'.
    Do not include dates: results are already limited to the past month.
    Returns a list of results with title, url and snippet.
    """
    try:
        results = DDGS().text(query, max_results=5, timelimit="m")
    # Most specific exceptions first: RatelimitException and TimeoutException are DDGSExceptions too
    except RatelimitException:
        return "Search is rate-limited right now. Use the results you already have."
    except TimeoutException:
        return "Search timed out. Try again with a shorter query."
    except DDGSException as e:
        # ddgs raises (instead of returning []) when a query has zero results
        if "no results" in str(e).lower():
            return NO_RESULTS
        return f"Search failed: {e}"
    except Exception as e:
        return f"Search failed: {e}"

    if not results:
        return NO_RESULTS

    return [
        {"title": r["title"], "url": r["href"], "snippet": r["body"]}
        for r in results
    ]
