import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize OpenAI Client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_summary(text: str):
    """
    Sends the transcript to OpenAI GPT-4o for summarization.
    """
    if not text:
        return "No text to summarize."

    system_prompt = (
        "You are an expert video analyst. "
        "Your task is to summarize the provided video transcript. "
        "Output your response in Markdown with two sections: "
        "\n1. **Abstract**: A concise 3-5 sentence summary of the video. "
        "\n2. **Key Takeaways**: A bulleted list of the most important points."
    )

    try:
        response = client.chat.completions.create(
            model="gpt-4o",  # or "gpt-3.5-turbo" for lower cost
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Transcript:\n{text}"}
            ],
            temperature=0.5,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating summary: {e}"