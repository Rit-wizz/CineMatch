import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .config import MOVIES_CSV

def load_movies():
    df = pd.read_csv(MOVIES_CSV).fillna("")
    required = {"title", "genres", "overview"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"movies.csv is missing columns: {', '.join(sorted(missing))}")
    for col in ["keywords", "release_year", "poster_path"]:
        if col not in df.columns:
            df[col] = ""
    df["title"] = df["title"].astype(str)
    df["combined_features"] = (
        df["genres"].astype(str) + " " +
        df["overview"].astype(str) + " " +
        df["keywords"].astype(str)
    ).str.lower().str.replace(r"[^a-z0-9 ]", " ", regex=True)
    return df

def build_similarity(df):
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(df["combined_features"])
    return cosine_similarity(matrix)

def recommend(movie_title, df, similarity, limit=6):
    matches = df.index[df["title"].str.casefold() == movie_title.casefold()].tolist()
    if not matches:
        return pd.DataFrame()
    movie_idx = matches[0]
    scores = list(enumerate(similarity[movie_idx]))
    scores.sort(key=lambda item: item[1], reverse=True)
    ranked = [(idx, score) for idx, score in scores if idx != movie_idx][:limit]
    result = df.iloc[[idx for idx, _ in ranked]].copy()
    result["similarity_score"] = [score for _, score in ranked]
    return result

def search_movies(query, df):
    query = query.strip().casefold()
    if not query:
        return df.iloc[0:0]
    mask = (
        df["title"].str.casefold().str.contains(re.escape(query), na=False) |
        df["genres"].str.casefold().str.contains(re.escape(query), na=False) |
        df["overview"].str.casefold().str.contains(re.escape(query), na=False)
    )
    return df[mask]
