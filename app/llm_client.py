import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

def generate_response(system_prompt: str, message: str):

    client = Anthropic(
        api_key=os.environ["ANTHROPIC_API_KEY"]
    )

    response = client.messages.create(
        model=os.environ["ANTHROPIC_MODEL"],
        max_tokens=1024,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": message
            }
        ]
    )

    print("response.content", response.content)

    return "".join(
        block.text
        for block in response.content
        if block.type == "text"
    )