# 🎬 CineMatch — Movie Recommendation System

CineMatch is an advanced beginner-friendly movie discovery app built with **Python, Streamlit, scikit-learn, Pandas, SQLite and The Movie Database (TMDB) API**.

## Features
- Account registration and sign-in
- Passwords stored as salted PBKDF2-HMAC-SHA256 hashes (never stored as plain text)
- Movie discovery/search by title, genre or synopsis
- Content-based recommendations using TF-IDF and cosine similarity
- Personal watchlist stored in SQLite
- Movie posters through TMDB (optional API key)
- Sample CSV dataset included so the project runs without an API key

## Project structure

```text
CineMatch/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   └── movies.csv
└── src/
    ├── __init__.py
    ├── auth.py
    ├── config.py
    ├── database.py
    ├── recommender.py
    └── tmdb.py
```

## 1. Requirements
- Python 3.9 or newer
- Internet connection for fetching posters
- Optional TMDB API key for poster lookup

## 2. Setup (Windows / PyCharm / VS Code)

Open a terminal in the `CineMatch` folder.

```bash
python -m venv .venv
```

Activate it:

**Windows CMD**
```bat
.venv\Scripts\activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 3. Add a TMDB API key (optional, recommended for posters)

1. Create a free account at https://www.themoviedb.org/
2. Request an API key in your account settings.
3. In the project root, create `.streamlit/secrets.toml`:

```toml
TMDB_API_KEY = "paste_your_key_here"
```

Alternatively, set an environment variable named `TMDB_API_KEY`.

Without a key, the app still works and displays a movie placeholder where no poster is available. The sample CSV's `poster_path` values are blank; TMDB is used to look up posters by title.

## 4. Run the application

```bash
streamlit run app.py
```

Streamlit will print a local URL, normally http://localhost:8501.

## 5. How to use
1. Create an account from the **Create account** tab.
2. Sign in.
3. Use **Discover** to search the sample catalogue.
4. Use **Recommendations** to select a movie and get similar titles.
5. Add titles to **My Watchlist** and remove them when watched.

## 6. How the machine-learning part works
1. The app combines each movie's genres, overview and keywords into one text document.
2. `TfidfVectorizer` converts those documents into weighted numerical vectors. Common words receive less weight; more informative words receive more.
3. `cosine_similarity` compares each movie vector with every other vector.
4. The recommender sorts similarity scores and returns the most similar titles, excluding the selected movie itself.

This is **content-based filtering**. It does not need ratings from other users. A future collaborative-filtering version could use user ratings and viewing behaviour.

## 7. Database
SQLite automatically creates `data/cinematch.db` on first run:
- `users`: username and password hash
- `watchlist`: saved movie titles linked to user IDs

The database file is local and is excluded from Git by `.gitignore`.

## 8. Replace the sample dataset
You can replace `data/movies.csv` with a larger catalogue. Keep at least these columns:
- `title`
- `genres`
- `overview`

Optional columns:
- `keywords`
- `release_year`
- `poster_path`

`poster_path` can be a full image URL or a TMDB image path beginning with `/`.

## 9. Important notes before deployment
This is a learning/demo app, not a production authentication service. For a public deployment, use HTTPS, add rate limiting and password reset flows, use managed secrets, and consider a managed database. SQLite on ephemeral hosting may not persist data between deployments. Follow TMDB's current API and attribution requirements when using its data and images.

## 10. GitHub
Do not commit `.streamlit/secrets.toml`, `.env`, or `data/cinematch.db`. Commit source code and the sample CSV only.
