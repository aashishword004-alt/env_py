
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
from urllib.parse import quote

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {"message": "Env Bot is running"}


@app.get("/chat")
@app.post("/chat")
def chat(user_query: str):

    env_keywords = [
        "environment", "climate", "pollution",
        "global warming", "carbon", "forest",
        "recycling", "energy", "water", "air",
        "soil", "waste", "ozone", "deforestation",
        "biodiversity", "weather", "earth",
        "plastic", "tree"
    ]

    if not any(word in user_query.lower() for word in env_keywords):
        return {
            "answer": "Sorry, I can only answer environment-related questions."
        }

    try:
        # Step 1: Search Wikipedia
        search_url = "https://en.wikipedia.org/w/api.php"

        params = {
            "action": "query",
            "list": "search",
            "srsearch": user_query,
            "format": "json"
        }

        headers = {
            "User-Agent": "EnvBot/1.0 (educational project)"
        }

        r = requests.get(
            search_url,
            params=params,
            headers=headers,
            timeout=15
        )

        r.raise_for_status()

        search_data = r.json()

        results = search_data.get("query", {}).get("search", [])

        if not results:
            return {"answer": "I couldn't find anything on that topic."}

        # Step 2: Get first result
        page_title = results[0]["title"]

        summary_url = (
        "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(page_title.replace(" ", "_"), safe=""))

        summary_r = requests.get(
            summary_url,
            headers=headers,
            timeout=15
        )

        summary_r.raise_for_status()

        summary_data = summary_r.json()

        # Step 3: Extract answer
        answer = summary_data.get(
            "extract",
            "No summary found."
        )

        source = (
            summary_data.get("content_urls", {})
            .get("desktop", {})
            .get("page", "")
        )

        return {
            "answer": answer,
            "source": source
        }

    except requests.exceptions.RequestException as e:
        return {
            "answer": "Wikipedia connection error.",
            "error": str(e)
        }

    except ValueError as e:
        return {
            "answer": "Wikipedia returned an invalid JSON response.",
            "error": str(e)
        }

    except Exception as e:
        return {
            "answer": "Something went wrong.",
            "error": str(e)
        }
