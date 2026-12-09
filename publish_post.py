import json
import os
from pathlib import Path
from dotenv import load_dotenv
import requests

load_dotenv()

POSTS_FILE = Path("generated_posts.json")
ACCESS_TOKEN = os.environ.get("LINKEDIN_ACCESS_TOKEN", "")
AUTHOR_URN = os.environ.get("LINKEDIN_AUTHOR_URN", "")


def publish_to_linkedin(text: str) -> dict:
    if not ACCESS_TOKEN or not AUTHOR_URN:
        raise RuntimeError("Missing LINKEDIN_ACCESS_TOKEN or LINKEDIN_AUTHOR_URN in .env file.")

    url = "https://api.linkedin.com/rest/posts"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": "202601",
    }
    payload = {
        "author": AUTHOR_URN,
        "commentary": text,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)
    if not response.ok:
        raise RuntimeError(f"LinkedIn API error {response.status_code}: {response.text}")

    return {
        "status_code": response.status_code,
        "post_urn": response.headers.get("x-restli-id"),
    }


def main():
    if not POSTS_FILE.exists():
        print(f"Error: {POSTS_FILE} not found.")
        return

    posts = json.loads(POSTS_FILE.read_text(encoding="utf-8"))
    next_post = next((p for p in posts if not p.get("published")), None)

    if not next_post:
        print("No unpublished posts found.")
        return

    result = publish_to_linkedin(next_post["full_post"])
    next_post["published"] = True
    next_post["linkedin_post_urn"] = result.get("post_urn")
    POSTS_FILE.write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Published successfully! Post URN:", result.get("post_urn"))


if __name__ == "__main__":
    main()