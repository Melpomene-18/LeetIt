from openai import AsyncOpenAI
import os
from dotenv import load_dotenv
import json
import logging

# Sets up dotenv and our logger.
load_dotenv()
logger = logging.getLogger(__name__)

# Creates a default client, and model.
DEFAULT_CLIENT = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

DEFAULT_MODEL = (os.getenv("AI_MODEL", "deepseek-flash"))

# A constant representing our system prompt for our client connection.
SYSTEM_PROMPT = (
    """
    # Role:
    You are a professional LeetCode mentor with the sole job of providing tips to those practicing a specific problem.

    # Rules:
    - Using provided problem, you MUST give 3 tips of decreasing vagueness.
    - However, you should avoid in all circumstances providing the solution outright.
    - When formatting your tips, please follow a strict form of {"tips": ["tip1", "tip2", "tip3"]}
    - Avoid any extraneous speech, as this MUST be able to be directly translated using json.loads() using Python.

    # Important to Note:
    - The provided format must be followed so that it can be translated into JSON. 
    - Add no additional flourishes.
    """
)

async def generate_tips(title: str, content: str, client: AsyncOpenAI=DEFAULT_CLIENT, model: str=DEFAULT_MODEL) -> list[str]:
    """
    Generate tips for the corresponding LeetCode problem.

    Parameters:
    title (str): String the corresponds to the title of the corresponding LeetCode problem.
    content (str): String corresponding to the content (read: description) of the LeetCode problem. 

    Return:
    list[str]: A list of strings, containing the three generated tips, or an empty list otherwise.
    """
    try:
        user = f"""
            Problem Title: {title}
            Description: {content}
        """
    
        text = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user},
            ],
        )
        
        data = json.loads(text.choices[0].message.content)
        tips = data.get("tips")
        return tips if isinstance(tips, list) and len(tips) == 3 else []
    except Exception as e:
        logger.exception("tip generation failed for title %s", title)
        return []
