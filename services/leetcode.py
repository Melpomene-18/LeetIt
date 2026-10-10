import httpx

# Constants corresponding to the url, query, and headers, respectively.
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

    async with httpx.AsyncClient() as client:
        response = await client.post(
            GRAPHQL_URL, json={"query": QUERY}, headers=HEADERS
        )
        response.raise_for_status()
        data = response.json()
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
