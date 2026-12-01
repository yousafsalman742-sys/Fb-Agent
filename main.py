import os, random, requests, json, re, urllib.parse, time

GROQ_KEY = os.environ.get("GROQ_KEY")
FB_TOKEN = os.environ.get("FB_TOKEN")
PAGE_ID = os.environ.get("PAGE_ID")

THEMES = [
    "Black single mom in Detroit working 2 jobs",
    "White retired dad in Texas missing his grown son",
    "Latino dad in California skipping lunch for his kids",
    "Asian mom in New York staying awake in hospital",
    "Single dad in Ohio learning to braid daughter's hair",
    "Elderly couple in Florida married 50 years",
    "Young mom in Chicago awake at 2 AM with baby",
    "Immigrant parents in New Jersey sacrificing for kids education",
    "Military dad in Virginia returning home after 8 months",
    "Grandma in Georgia raising her grandkids alone",
    "Dad in Arizona who lost job but still smiles for kids",
    "Nurse mom in Seattle working night shift"
]

def run():
    theme = random.choice(THEMES)
    seed = random.randint(1, 9999999)

    story_prompt = f"""
    You are a professional Facebook storyteller for USA page 'The Unspoken Parent Life'.
    Create ONE unique, emotional, untold parent story inspired by real life.
    Theme: {theme}. Unique Seed: {seed}.
    STRICT RULES:
    - Do NOT claim this is a real specific person. Write as 'inspired by real parent stories'.
    - No fake news, no death, no violence, no sickness details, no medical advice, no politics, no religion hate.
    - Story must be about parents' hidden sacrifice, love, care for children.
    - Simple American English, real human tone, emotional.
    - Return ONLY valid JSON.
    JSON Format:
    {{
      "title": "Short 5 word title",
      "image_prompt": "Realistic photo, no text, no watermark, no logo, no words on image, cinematic, warm light, real life photography. Detailed scene of: {theme} ...",
      "caption": "Start with a HOOK line. Then tell the full story in 6-8 short lines like a real human is telling it. Make reader feel emotional. End with a direct question to get comments, like 'Did your parents do this for you?' Do NOT use hashtags in story. Do NOT say 'As an AI'."
    }}
    """

    # 1. STORY FROM GROQ
    print("Getting story from Groq...")
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
        json={
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": story_prompt}],
            "temperature": 0.9
        },
        timeout=60
    )
    print("Groq Response:", r.status_code)
    print
