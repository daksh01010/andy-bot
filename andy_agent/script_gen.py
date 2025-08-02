"""
script_gen.py
Generates scripts, SEO titles, tags, and viral hooks using LLMs
"""
import openai
from config import OPENAI_API_KEY

openai.api_key = OPENAI_API_KEY

# Generate script text using OpenAI (replace with open-source LLM as needed)
def generate_video_script(trend_topic):
    prompt = f"Write a concise, engaging YouTube video script about: '{trend_topic}'. Include a viral hook, a captivating intro, and a strong call-to-action at the end."
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=300
    )
    return response.choices[0].text.strip()

def generate_title_and_tags(trend_topic):
    prompt = f"Suggest a viral YouTube title and 8 tags given this topic: {trend_topic}"
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=50
    )
    return response.choices[0].text.strip()

