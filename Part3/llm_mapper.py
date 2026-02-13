import json
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def map_fields(labels, resume_data):
    prompt = f"""
    You are an AI job application assistant.

    Resume Data:
    {resume_data}

    Form Labels:
    {labels}

    Match each label to the correct resume field key.
    Return JSON format:
    {{
      "Form Label": "resume_key"
    }}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return json.loads(response.choices[0].message.content)
