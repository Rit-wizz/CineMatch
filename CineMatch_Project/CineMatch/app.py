import streamlit as st
from src.database import init_db, add_to_watchlist, remove_from_watchlist, get_watchlist
from src.auth import register, login
from src.recommender import load_movies, build_similarity, recommend, search_movies
from src.tmdb import poster_url

st.set_page_config(page_title="CineMatch | Movie Discovery", page_icon="🎬", layout="wide")

init_db()

@st.cache_data
def get_movie_data():
    return load_movies()

@st.cache_resource
def get_similarity_model():
    data = get_movie_data()
    return build_similarity(data)

movies = get_movie_data()
similarity = get_similarity_model()

if "user" not in st.session_state:
    st.session_state.user = None

def show_movie_card(movie, user_id=None, show_add=True):
    title = str(movie["title"])
    poster = poster_url(movie)
    with st.container(border=True):
        if poster:
            st.image(poster, use_container_width=True)
        else:
            st.markdown(
                "<div style='height:210px;display:flex;align-items:center;"
                "justify-content:center;background:#20242c;border-radius:8px;"
                "font-size:56px'>🎬</div>",
                unsafe_allow_html=True
            )
        st.markdown(f"**{title}**")
        year = str(movie.get("release_year", "")).strip()
        if year and year.lower() != "nan":
            st.caption(year)
        st.caption(str(movie.get("genres", "Genre unavailable")))
        with st.expander("Synopsis"):
            st.write(str(movie.get("overview", "No synopsis available.")))
        if show_add and user_id is not None:
            if st.button("＋ Add to watchlist", key=f"add_{user_id}_{title}"):
                add_to_watchlist(user_id, title)
                st.toast(f"{title} added to your watchlist")
                st.rerun()

def movie_grid(frame, user_id=None, columns=3):
    if frame.empty:
        st.info("No movies found.")
        return
    for start in range(0, len(frame), columns):
        cols = st.columns(columns)
        for col, (_, movie) in zip(cols, frame.iloc[start:start+columns].iterrows()):
            with col:
                show_movie_card(movie, user_id)

def auth_screen():
    st.title("🎬 CineMatch")
    st.subheader("Your next favourite movie is waiting.")
    st.write("Create an account or sign in to save movies to your personal watchlist.")
    tab_login, tab_register = st.tabs(["Sign in", "Create account"])
    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        if submitted:
            user = login(username, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    with tab_register:
        with st.form("register_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            if new_password != confirm:
                st.error("Passwords do not match.")
            else:
                ok, message = register(new_username, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

if st.session_state.user is None:
    auth_screen()
    st.stop()

user = st.session_state.user
with st.sidebar:
    st.title("🎬 CineMatch")
    st.write(f"Signed in as **{user['username']}**")
    page = st.radio("Navigate", ["Discover", "Recommendations", "My Watchlist"])
    st.divider()
    if st.button("Sign out", use_container_width=True):
        st.session_state.user = None
        st.rerun()
    st.caption("Recommendations use movie content similarity.")

if page == "Discover":
    st.title("Discover movies")
    st.write("Search by movie title, genre, or a word from the synopsis.")
    query = st.text_input("Search movies", placeholder="Try 'space', 'romance', or 'Batman'")
    if query:
        results = search_movies(query, movies)
    else:
        results = movies
    st.caption(f"{len(results)} movie(s)")
    movie_grid(results, user["id"])

elif page == "Recommendations":
    st.title("Recommended for you")
    st.write("Choose a movie you enjoy. CineMatch finds titles with similar genres, themes, and descriptions.")
    selected = st.selectbox("I liked this movie:", movies["title"].tolist())
    count = st.slider("Number of recommendations", min_value=3, max_value=12, value=6)
    if st.button("Find similar movies", type="primary"):
        results = recommend(selected, movies, similarity, count)
        st.session_state.recommendation_results = results
        st.session_state.recommendation_source = selected
    if "recommendation_results" in st.session_state:
        st.subheader(f"Because you liked {st.session_state.recommendation_source}")
        movie_grid(st.session_state.recommendation_results, user["id"])

else:
    st.title("My watchlist")
    saved = get_watchlist(user["id"])
    if not saved:
        st.info("Your watchlist is empty. Browse movies and add the ones you want to watch.")
    else:
        st.write(f"You have saved **{len(saved)}** movie(s).")
        for item in saved:
            title = item["movie_title"]
            match = movies[movies["title"] == title]
            cols = st.columns([1, 4, 1])
            with cols[0]:
                if not match.empty:
                    poster = poster_url(match.iloc[0])
                    if poster:
                        st.image(poster, use_container_width=True)
                    else:
                        st.markdown("🎬")
            with cols[1]:
                st.markdown(f"**{title}**")
                st.caption(f"Added: {item['added_at']}")
                if not match.empty:
                    st.caption(str(match.iloc[0]["genres"]))
            with cols[2]:
                if st.button("Remove", key=f"remove_{title}"):
                    remove_from_watchlist(user["id"], title)
                    st.rerun()
            st.divider()

st.caption("CineMatch is a learning project. Movie similarity is based on metadata, not personal ratings.")
