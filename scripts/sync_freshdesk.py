import os
import glob
import markdown
import frontmatter
import requests

DOMAIN = os.environ["FRESHDESK_DOMAIN"]
API_KEY = os.environ["FRESHDESK_API_KEY"]
FOLDER_ID = os.environ["FRESHDESK_FOLDER_ID"]

HOST = DOMAIN + ".freshdesk" + ".com"
BASE_URL = f"https://{HOST}/api/v2/solutions"
AUTH = (API_KEY, "X")

def get_existing_articles():
    url = f"{BASE_URL}/folders/{FOLDER_ID}/articles"
    response = requests.get(url, auth=AUTH)
    response.raise_for_status()
    return {article["title"]: article["id"] for article in response.json()}

def sync_articles():
    existing = get_existing_articles()
    
    for filepath in glob.glob("docs/*.md"):
        post = frontmatter.load(filepath)
        title = post.get("title")
        if not title:
            print(f"Skipping {filepath}: missing 'title' in frontmatter.")
            continue
            
        html_content = markdown.markdown(post.content, extensions=["fenced_code", "tables"])
        payload = {
            "title": title,
            "description": html_content,
            "status": 2
        }
        
        if title in existing:
            article_id = existing[title]
            res = requests.put(f"{BASE_URL}/articles/{article_id}", json=payload, auth=AUTH)
            action = "Updated"
        else:
            res = requests.post(f"{BASE_URL}/folders/{FOLDER_ID}/articles", json=payload, auth=AUTH)
            action = "Created"
            
        res.raise_for_status()
        print(f"{action}: {title}")

if __name__ == "__main__":
    sync_articles()
