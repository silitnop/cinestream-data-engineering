-- Dashboard views for CineStream (Power BI / BI tools)
-- Run against the `cinestream` database after public tables are loaded.

-- KPI summary
CREATE OR REPLACE VIEW public.v_dashboard_summary AS
SELECT
    COUNT(*)::bigint AS total_ratings,
    COUNT(DISTINCT user_id)::bigint AS total_users,
    COUNT(DISTINCT movie_id)::bigint AS total_rated_movies,
    AVG(rating)::numeric(10, 2) AS avg_rating,
    MIN("timestamp") AS first_rating_at,
    MAX("timestamp") AS last_rating_at
FROM public.ratings;

-- Rating distribution (0.5 - 5.0)
CREATE OR REPLACE VIEW public.v_rating_distribution AS
SELECT
    rating,
    COUNT(*)::bigint AS total_ratings
FROM public.ratings
GROUP BY rating
ORDER BY rating;

-- Rating trend by year
CREATE OR REPLACE VIEW public.v_ratings_by_year AS
SELECT
    EXTRACT(YEAR FROM "timestamp")::int AS rating_year,
    COUNT(*)::bigint AS total_ratings,
    COUNT(DISTINCT user_id)::bigint AS active_users,
    AVG(rating)::numeric(10, 2) AS avg_rating
FROM public.ratings
GROUP BY 1
ORDER BY 1;

-- Genre performance (a movie can belong to multiple genres)
CREATE OR REPLACE VIEW public.v_genre_stats AS
SELECT
    mg.genre,
    COUNT(*)::bigint AS total_ratings,
    COUNT(DISTINCT r.movie_id)::bigint AS total_movies,
    AVG(r.rating)::numeric(10, 2) AS avg_rating
FROM public.ratings r
JOIN public.movie_genres mg ON mg.movie_id = r.movie_id
GROUP BY mg.genre
ORDER BY total_ratings DESC;

-- Top movies with minimum rating count to reduce noise
CREATE OR REPLACE VIEW public.v_top_movies AS
SELECT
    m.movie_id,
    m.title,
    COUNT(*)::bigint AS total_ratings,
    AVG(r.rating)::numeric(10, 2) AS avg_rating
FROM public.ratings r
JOIN public.movies m ON m.movie_id = r.movie_id
GROUP BY m.movie_id, m.title
HAVING COUNT(*) >= 1000
ORDER BY avg_rating DESC, total_ratings DESC;
