import os
import requests
import random
import urllib.parse
from PIL import Image
import io

GROQ_KEY = os.environ.get("GROQ_KEY")
FB_TOKEN = os.environ.get("FB_TOKEN")
PAGE_ID = os.environ.get("PAGE_ID")

def run():
    topics = [
        "An old mother who hides her tears to keep her family happy",
        "An old father who works hard silently for his family",
        "An old mother who misses her grown up son",
        "An elderly parent who sacrifices dreams for children",
        "An old lonely mother waiting for her son's call",
        "An old father who never says I love you but shows it everyday"
    ]
    topic = random.choice(topics)
    print("Getting story for:", topic)

    headers = {
        "Authorization": f"Bearer {GROQ_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"Write a short emotional Facebook post story in simple English, 80-100 words, with 3-4 hashtags, on this topic: {topic}. Make it heart touching. Start directly with story, no title."

    data = {
        "model": "openai/gpt-oss-20b",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.8
    }

    r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data, timeout=60)
    print("Groq Response:", r.status_code)

    if r.status_code != 200:
        print("GROQ FAILED, STOPPING")
        return

    story = r.json()["choices"][0]["message"]["content"]
    print("Story:", story)

    # HD Image - 1080 is best for Facebook, 1920 se file bari ho jati hai
    img_prompt = urllib.parse.quote(f"Emotional cinematic HD photo, elderly loving parent alone at home, warm light, ultra detailed, {topic}")
    img_url = f"https://image.pollinations.ai/prompt/{img_prompt}?width=1080&height=1080&seed={random.randint(1,999999)}&nologo=true&model=flux"
    print("Downloading image...")
    img = requests.get(img_url, timeout=90)
    
    # Pic ko chhota kar ke 10 MB se neeche lao - Facebook wala masla khatam
    image = Image.open(io.BytesIO(img.content)).convert("RGB")
    image.save("post.jpg", "JPEG", quality=85, optimize=True)
    print("Image size:", os.path.getsize("post.jpg"))

    # Facebook pe post - AI Label Caption me
    fb_url = f"https://graph.facebook.com/{PAGE_ID}/photos"
    files = {"source": open("post.jpg", "rb")}
    post_data = {"caption": story + "\n\n✨ AI Generated Story & Image", "access_token": FB_TOKEN}
    fb = requests.post(fb_url, files=files, data=post_data, timeout=60)
    print("POSTED:", fb.text)

run()
