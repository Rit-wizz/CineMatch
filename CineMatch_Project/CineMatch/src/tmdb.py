import requests
from .config import get_tmdb_api_key, TMDB_IMAGE_BASE

@__import__("functools").lru_cache(maxsize=256)
def fetch_poster(title: str) -> str:
    """Return a TMDB poster URL; empty string if no API key/result is available."""
    api_key = get_tmdb_api_key()
    if not api_key:
        return ""
    try:
        response = requests.get(
            "https://api.themoviedb.org/3/search/movie",
            params={"api_key": api_key, "query": title, "include_adult": "false"},
            timeout=8
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        if results and results[0].get("poster_path"):
            return TMDB_IMAGE_BASE + results[0]["poster_path"]
    except requests.RequestException:
        return ""
    return ""

def poster_url(movie) -> str:
    path = str(movie.get("poster_path", "")).strip()
    if path.startswith("http://") or path.startswith("https://"):
        return path
    if path.startswith("/"):
        return TMDB_IMAGE_BASE + path
    return fetch_poster(str(movie.get("title", "")))
