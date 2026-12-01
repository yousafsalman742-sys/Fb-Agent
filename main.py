import os, random, requests, base64, json, re, time
from google import genai

GEMINI_KEY = os.environ.get("GEMINI_KEY")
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

def try_models(client, prompt, models):
    for m in models:
        try:
            print(f"Trying {m}...")
            res = client.models.generate_content(model=m, contents=prompt)
            return res
        except Exception as e:
            print(f"{m} failed: {e}")
            time.sleep(5)
            continue
    raise Exception("All models busy")

def run():
    client = genai.Client(api_key=GEMINI_KEY)
    theme = random.choice(THEMES)
    seed = random.randint(1, 9999999)

    story_prompt = f"""
    You are a professional Facebook storyteller for USA page 'The Unspoken Parent Life'.
    Create ONE unique, emotional, untold parent story inspired by real life.
    Theme: {theme}. Unique Seed: {seed}.
    STRICT RULES FOR MONETIZATION:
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
    # Pehle 3.8 try karega, busy hua to 2.5-flash-lite try karega
    res = try_models(client, story_prompt, ["gemini-3.8-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash-lite"])
    text = re.sub(r'```json|```', '', res.text.strip()).strip()
    data = json.loads(text)

    img_res = try_models(client, data["image_prompt"], ["gemini-3-pro-image-preview", "gemini-2.5-flash-image"])
    image_data = img_res.candidates[0].content.parts[0].inline_data.data
    with open("pic.jpg", "wb") as f:
        f.write(base64.b64decode(image_data))

    full_caption = data["caption"] + "\n\n---\n🤖 AI Info: This image is AI-generated and inspired by real parent stories. Shared to honor all parents.\n\nFollow The Unspoken Parent Life for a new story every hour."

    url = f"https://graph.facebook.com/{PAGE_ID}/photos"
    with open("pic.jpg", "rb") as img:
        r = requests.post(url, data={
            "message": full_caption,
            "access_token": FB_TOKEN
        }, files={"source": img})
    print(r.text)
    print("POSTED:", data["title"])

if __name__ == "__main__":
    run()
