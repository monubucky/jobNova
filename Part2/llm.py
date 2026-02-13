from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

async def choose_career_page(links: list[str]) -> str:
    prompt = f"""
    You are an AI web navigation agent.
    From the following list of URLs, return the one that is most likely the careers or jobs page.
    Only return the URL.

    URLs:
    {links}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return response.choices[0].message.content.strip()
