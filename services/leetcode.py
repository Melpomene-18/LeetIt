import httpx

# Constants corresponding to the url, query,, and headers, respectively.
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