import json
from pathlib import Path
from flask import Flask, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
TOPICS_FILE = BASE_DIR / "topics.json"

app = Flask(__name__)


def load_topics() -> list[dict]:
    if not TOPICS_FILE.exists():
        return []
    return json.loads(TOPICS_FILE.read_text(encoding="utf-8"))


def save_topics(topics: list[dict]) -> None:
    TOPICS_FILE.write_text(json.dumps(topics, ensure_ascii=False, indent=2), encoding="utf-8")


@app.route("/", methods=["GET", "POST"])
def index():
    topics = load_topics()

    if request.method == "POST":
        domain = request.form.get("domain", "").strip()
        lang = request.form.get("lang", "ar").strip()
        topic_text = request.form.get("topic", "").strip()
        status = request.form.get("status", "pending").strip()

        if domain and topic_text:
            next_id = max((item.get("id", 0) for item in topics), default=0) + 1
            topics.append({
                "id": next_id,
                "domain": domain,
                "lang": lang if lang in {"ar", "en"} else "ar",
                "topic": topic_text,
                "status": status if status in {"pending", "drafted"} else "pending",
            })
            save_topics(topics)
            return redirect(url_for("index"))

    return render_template("index.html", topics=topics)


@app.route("/toggle/<int:topic_id>", methods=["POST"])
def toggle_status(topic_id: int):
    topics = load_topics()
    for item in topics:
        if item.get("id") == topic_id:
            item["status"] = "drafted" if item.get("status") == "pending" else "pending"
            break
    save_topics(topics)
    return redirect(url_for("index"))


@app.route("/delete/<int:topic_id>", methods=["POST"])
def delete_topic(topic_id: int):
    topics = [item for item in load_topics() if item.get("id") != topic_id]
    save_topics(topics)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)