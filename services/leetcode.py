import httpx
import re
import html
import logging

# Sets up logging for the leetcode.py file.
logger = logging.getLogger(__name__)

# Constants corresponding to the url, query, description query, description variables, and header, respectively.
GRAPHQL_URL = "https://leetcode.com/graphql/"

QUERY = """
    query {
        activeDailyCodingChallengeQuestion {
            date
            link
            question { 
                title 
                titleSlug 
                difficulty 
            }
        }
    }
    """

DESCRIPTION_QUERY = """
    query getProblem($slug: String!) {
        question(titleSlug: $slug) {
            content
        }
    }
    """

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; leetit/1.0; +https://github.com/Melpomene-18/leetit)"
}

async def fetch_daily() -> dict:
    """
    Fetches the daily problem using the LeetCode GraphQL API. 

    Parameters:
    None

    Return:
    dict: Dictionary representing the returned values retrieved by our fetch API.
    """

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                GRAPHQL_URL, json={"query": QUERY}, headers=HEADERS
            )
            response.raise_for_status()
            data = response.json()
    except (httpx.HTTPError, KeyError, ValueError) as e:
        logger.error("Failed to fetch the daily LeetCode problem: %s", e)
        raise
    return data["data"]["activeDailyCodingChallengeQuestion"]

async def get_daily_problem() -> dict:
    """
    Translates the dictionary obtained from fetch_daily into an easier to read format,
    while also fixing up any minor inconsistencies.

    Parameters:
    None

    Returns:
    dict: A dictionary representing the unnested information about the daily LeetCode problem.
    """
    
    raw = await fetch_daily()
    question = raw["question"]

    return {
        "date": raw["date"],
        "link": "https://leetcode.com" + raw["link"],
        "title": question["title"],
        "slug": question["titleSlug"],
        "difficulty": question["difficulty"]
    }

def clean_content(content: str) -> str:
    """
    Cleans the content returned by the LeetCode GraphQL API.

    Parameters:
    content(str): String representing the HTML body returned by querying content from the LeetCode API.

    Returns:
    str: A string representing the cleaned content.
    """

    if not content:
        return ""
    
    content = re.sub(r"<[^>]+>", " ", content)
    content = html.unescape(content)
    content = re.sub(r"\s+", " ", content)
    return content.strip()

async def generate_problem_description(slug: str) -> dict:
    """
    Sends a request to the LeetCode API for a description query.

    Parameters:
    slug (str): A slug used as a variable to access the relevant problem.

    Returns:
    dict: A dictionary containing both the title, as well as description of the corresponding problem.
    """

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                GRAPHQL_URL, json={"query": DESCRIPTION_QUERY, "variables": {"slug": slug}}, headers=HEADERS
            )
            response.raise_for_status()
            data = response.json()
    except (httpx.HTTPError, KeyError, ValueError) as e:
        logger.error("Failed to fetch description for slug %s: %s", slug, e)
        raise

    return {
        "content": clean_content(data["data"]["question"]["content"])
    }
