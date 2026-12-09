import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY was not found in .env file.")

client = genai.Client(api_key=api_key)

TOPICS_FILE = BASE_DIR / "topics.json"
OUTPUT_FILE = BASE_DIR / "generated_posts.json"

TEXT_MODELS_TO_TRY = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
]


class LinkedInPost(BaseModel):
    hook: str = Field(description="First two attention-grabbing lines of the post")
    body: str = Field(description="Main practical content formatted with short paragraphs")
    cta_question: str = Field(description="Engaging closing question to spark comments")
    hashtags: list[str] = Field(description="3 to 5 relevant hashtags without spaces")
    visual_idea: str = Field(description="Simple diagram or image idea to accompany the post")


def build_prompt(domain: str, lang: str, topic: str) -> str:
    if lang == "ar":
        return f"""
        أنت مهندس برمجيات ونظم معلومات جغرافية (GIS) ومدير أنظمة (IT System Administrator) تشارك خبرتك العملية على LinkedIn.
        اكتب بوست باللغة العربية بأسلوب مهني بسيط، عملي، ومباشر، بدون مقدمات إنشائية أو مبالغة أو إيموجي كثيرة.

        المجال: {domain}
        الموضوع: {topic}

        التعليمات:
        - اكتب بلهجة مهنية قريبة من واقع الشغل الحقيقي (عربي واضح مع الإبقاء على المصطلحات التقنية بالإنجليزية).
        - اجعل الفقرات قصيرة ومريحة للقراءة على الموبايل.
        - اختم بسؤال حقيقي يفتح نقاشًا تقنيًا أو عمليًا.
        - لا تذكر أي أسماء شركات أو بيانات سرية.
        """
    return f"""
    You are a Senior GIS & Full-Stack Software Engineer and IT System Administrator sharing real-world insights on LinkedIn.
    Write a clear, practical, and authentic LinkedIn post in English without fluff, buzzwords, or excessive emojis.

    Domain: {domain}
    Topic: {topic}

    Guidelines:
    - Start with a sharp, concrete hook in the first two lines.
    - Focus on practical engineering trade-offs, spatial logic, or operational reliability.
    - Keep paragraphs short and scannable for mobile readers.
    - End with a specific, thought-provoking question for peers.
    - Do not include confidential details or company names.
    """


def generate_post_with_fallback(prompt: str) -> types.GenerateContentResponse:
    last_error = None
    for model_name in TEXT_MODELS_TO_TRY:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=LinkedInPost,
                        temperature=0.7,
                    ),
                )
                print(f"Text generated using model: {model_name}")
                return response
            except Exception as exc:
                last_error = exc
                err_str = str(exc)
                print(f"Text model {model_name} (attempt {attempt + 1}) failed: {exc}")
                if "404" in err_str or "NOT_FOUND" in err_str:
                    break
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"All text models failed. Last error: {last_error}")


def main():
    if not TOPICS_FILE.exists():
        print(f"Error: {TOPICS_FILE} not found.")
        return

    topics = json.loads(TOPICS_FILE.read_text(encoding="utf-8"))
    next_item = next((item for item in topics if item.get("status") == "pending"), None)

    if not next_item:
        print("No pending topics found.")
        return

    prompt = build_prompt(next_item["domain"], next_item["lang"], next_item["topic"])
    response = generate_post_with_fallback(prompt)

    post_data = json.loads(response.text)
    formatted_hashtags = " ".join(
        tag if tag.startswith("#") else f"#{tag}" for tag in post_data["hashtags"]
    )
    full_post = (
        f"{post_data['hook']}\n\n"
        f"{post_data['body']}\n\n"
        f"{post_data['cta_question']}\n\n"
        f"{formatted_hashtags}"
    )

    existing_posts = []
    if OUTPUT_FILE.exists():
        existing_posts = json.loads(OUTPUT_FILE.read_text(encoding="utf-8"))

    existing_posts.append({
        "topic_id": next_item["id"],
        "domain": next_item["domain"],
        "lang": next_item["lang"],
        "full_post": full_post,
        "visual_idea": post_data["visual_idea"],
        "published": False,
    })
    OUTPUT_FILE.write_text(json.dumps(existing_posts, ensure_ascii=False, indent=2), encoding="utf-8")

    next_item["status"] = "drafted"
    TOPICS_FILE.write_text(json.dumps(topics, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nGenerated Post:\n")
    print(full_post)
    print("\nVisual Idea:", post_data["visual_idea"])


if __name__ == "__main__":
    main()