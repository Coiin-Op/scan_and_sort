import requests

LM_STUDIO_URL = "http://192.168.1.138:1234/v1/chat/completions"
MODEL = "mistralai/mistral-7b-instruct-v0.3"


def _parse_response(response):
    try:
        data = response.json()
        raw = data["choices"][0]["message"]["content"].strip().lower()
    except:
        return None

    allowed = [
        "fiction",
        "programming",
        "science",
        "history",
        "technical",
        "documents",
        "notes"
    ]

    for cat in allowed:
        if cat in raw:
            return cat.capitalize()

    return None


def ai_classify(text):
    try:
        if not text or len(text.strip()) < 250:
            return None

        response = requests.post(
            LM_STUDIO_URL,
            json={
                "model": MODEL,
                "messages": [{
                    "role": "user",
                    "content":
                    f"Choose one only: "
                    f"Fiction, Programming, Science, History, "
                    f"Technical, Documents, Notes.\n\n{text[:900]}"
                }],
                "temperature": 0,
                "max_tokens": 5,
            },
            timeout=0.10
        )

        return _parse_response(response)

    except:
        return None