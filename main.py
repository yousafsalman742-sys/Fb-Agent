import os
import requests
import random
import urllib.parse
import time
import io
from PIL import Image

GROQ_KEY = os.environ.get("GROQ_KEY")
FB_TOKEN = os.environ.get("FB_TOKEN")
PAGE_ID = os.environ.get("PAGE_ID")

def run():
    # --- USA DIVERSITY - YOUNG + MIDDLE + OLD + DIFFERENT PLACES ---
    combos = [
        # YOUNG PARENTS
        {"city": "New York City, Times Square", "place": "walking on busy street holding hands", "people": "Young 26 year old American mother and her 4 year old daughter"},
        {"city": "Chicago, Illinois", "place": "having breakfast at kitchen table at home", "people": "Young 30 year old American couple with their 2 year old baby boy"},
        {"city": "Atlanta, Georgia", "place": "shopping in a big mall, mother carrying bags, kid excited", "people": "Young 29 year old American single mother and her 5 year old son"},
        {"city": "Dallas, Texas", "place": "sitting in car at drive-thru, kids smiling", "people": "Young 27 year old American mother with her two kids in car"},
        {"city": "Orlando, Florida", "place": "walking in a theme park, kid on dad's shoulders", "people": "Young 32 year old American father with his 6 year old daughter"},
        # MIDDLE AGE PARENTS
        {"city": "Los Angeles, California", "place": "sitting in a car, dad driving, kid in back seat laughing", "people": "Middle aged 38 year old American father and his 9 year old son"},
        {"city": "Miami, Florida", "place": "walking on beach boardwalk, holding ice cream", "people": "Middle aged 42 year old American mother with her 13 year old teenage daughter"},
        {"city": "Denver, Colorado", "place": "walking in a beautiful garden park, autumn leaves", "people": "Middle aged 45 year old American parents with their 11 year old daughter"},
        {"city": "San Francisco, California", "place": "sitting in living room, doing homework together", "people": "Middle aged 36 year old American father helping his 10 year old daughter with homework"},
        {"city": "Phoenix, Arizona", "place": "having breakfast on balcony, sunny morning", "people": "Middle aged 40 year old American couple with their 12 year old son"},
        # OLD PARENTS / GRANDPARENTS
        {"city": "Houston, Texas", "place": "having family dinner at dining table, warm light", "people": "Old 65 year old American grandmother and her 7 year old granddaughter"},
        {"city": "Seattle, Washington", "place": "sitting in a cozy living room with rain outside window", "people": "Old 70 year old American grandfather reading book to his 6 year old grandson"},
        {"city": "Las Vegas, Nevada", "place": "having lunch in a restaurant, family laughing", "people": "Old 68 year old American couple with their adult son and 8 year old grandchild"},
        {"city": "Boston, Massachusetts", "place": "sitting on a park bench in city park, feeding pigeons", "people": "Old 62 year old American dad and his 8 year old grandson"},
        {"city": "Nashville, Tennessee", "place": "having family dinner in backyard garden, BBQ", "people": "Old 66 year old American grandma cooking with her 9 year old granddaughter"},
    ]
    combo = random.choice(combos)
    topic = f"{combo['people']} in {combo['city']}, {combo['place']}"
    print("Selected:", topic)

    # --- STORY - GROQ SE, NA MILE TO BACKUP ---
    headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
    prompt = f"Write a short emotional Facebook post story in simple American English, 80-100 words, with 3-4 hashtags, on this EXACT scene: {topic}. Story must mention the city {combo['city']} and the place {combo['place']}. Make it heart touching, real, human tone. Start directly with story, no title."
    data = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.8}
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data, timeout=60)
        print("Groq Status:", r.status_code)
        j = r.json()
        if "choices" in j:
            story = j["choices"][0]["message"]["content"]
        else:
            raise Exception("No choices in Groq")
    except Exception as e:
        print("Groq Fail, using Backup Story:", e)
        story = f"In {combo['city']}, {combo['people'].lower()} were {combo['place']}. No one saw the sacrifice behind that smile. A parent's love is never loud, it is always quiet, always there. They skip their own dreams so their child can dream bigger. That is the real Unspoken Parent Life. Did your parents ever do this for you? ❤️\n\n#ParentLife #UnspokenParentLife #AmericanFamily #Love"
    print("Story OK")

    # --- PIC - OPENVERSE SE REAL AMERICAN FAMILY PHOTO - NO KEY ---
    # Story ke hisab se search karega, taake Pic aur Caption match karen
    search_queries = [
        f"American family {combo['place']}",
        f"American parents children {combo['city']}",
        f"American mother father child happy",
        f"American family in {combo['city']}",
        f"American parent and child {combo['place']}",
    ]
    query = random.choice(search_queries)
    print("Openverse Search:", query)

    img = None
    try:
        o_r = requests.get(
            f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(query)}&page_size=20&license_type=all&filter_dead=False",
            timeout=30
        )
        o_data = o_r.json()
        photos = o_data.get("results", [])
        print(f"Openverse Found: {len(photos)} photos")
        if photos:
            chosen = random.choice(photos)
            photo_url = chosen.get("url")
            print("Photo URL:", photo_url)
            img = requests.get(photo_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=90)
            print(f"Image Size: {len(img.content)}")
    except Exception as e:
        print("Openverse Fail:", e)

    if img is None or len(img.content) < 20000:
        print("Openverse fail, using backup...")
        img = requests.get(f"https://picsum.photos/seed/{random.randint(1,99999)}/1080/1350", timeout=60)

    # --- PIC 6 MB SE KAM - HD RAHEGI ---
    image = Image.open(io.BytesIO(img.content)).convert("RGB")
    image.thumbnail((1080, 1350), Image.LANCZOS)
    quality = 92
    while True:
        buf = io.BytesIO()
        image.save(buf, "JPEG", quality=quality, optimize=True)
        size_mb = len(buf.getvalue()) / (1024*1024)
        print(f"Quality {quality} -> Size {size_mb:.2f} MB")
        if size_mb < 6 or quality <= 60:
            break
        quality -= 8
    open("post.jpg", "wb").write(buf.getvalue())
    print(f"Final Size: {size_mb:.2f} MB")

    # --- FACEBOOK POST ---
    full_caption = story + "\n\n---\n🤖 AI Info: This image is AI-generated and inspired by real American parent stories.\n\nFollow for a new story every hour."
    fb_url = f"https://graph.facebook.com/{PAGE_ID}/photos"
    files = {"source": open("post.jpg", "rb")}
    post_data = {"caption": full_caption, "access_token": FB_TOKEN}
    fb = requests.post(fb_url, files=files, data=post_data, timeout=60)
    print("POSTED:", fb.text)

run()
