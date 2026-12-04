-- CineStream database schema
-- Source of truth for database objects used by this repo.
-- Notes:
-- - public.* is used by src/loader/load_to_postgres.py
-- - warehouse.* is the data warehouse model (kept; dw.* removed)

CREATE SCHEMA IF NOT EXISTS warehouse;

-- =====================
-- public
-- =====================

CREATE TABLE IF NOT EXISTS public.staging_movies (
    movieid integer,
    title text,
    genres text
);

CREATE TABLE IF NOT EXISTS public.movies (
    movie_id integer NOT NULL,
    title text NOT NULL,
    CONSTRAINT movies_pkey PRIMARY KEY (movie_id)
);

CREATE TABLE IF NOT EXISTS public.movie_genres (
    movie_id integer NOT NULL,
    genre text NOT NULL,
    CONSTRAINT movie_genres_pkey PRIMARY KEY (movie_id, genre),
    CONSTRAINT movie_genres_movie_id_fkey FOREIGN KEY (movie_id) REFERENCES public.movies(movie_id)
);

CREATE TABLE IF NOT EXISTS public.ratings (
    user_id integer NOT NULL,
    movie_id integer NOT NULL,
    rating real NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    CONSTRAINT uq_ratings_user_movie UNIQUE (user_id, movie_id)
);

CREATE INDEX IF NOT EXISTS idx_ratings_movie_id ON public.ratings USING btree (movie_id);
CREATE INDEX IF NOT EXISTS idx_ratings_timestamp ON public.ratings USING btree ("timestamp");
CREATE INDEX IF NOT EXISTS idx_ratings_user_id ON public.ratings USING btree (user_id);

-- =====================
-- warehouse
-- =====================

CREATE TABLE IF NOT EXISTS warehouse.dim_movies (
    movie_key bigint NOT NULL GENERATED ALWAYS AS IDENTITY (
        SEQUENCE NAME warehouse.dim_movies_movie_key_seq
        START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1
    ),
    movie_id integer NOT NULL,
    title text,
    CONSTRAINT dim_movies_pkey PRIMARY KEY (movie_key),
    CONSTRAINT dim_movies_movie_id_key UNIQUE (movie_id)
);

CREATE TABLE IF NOT EXISTS warehouse.dim_time (
    time_key integer NOT NULL GENERATED ALWAYS AS IDENTITY (
        SEQUENCE NAME warehouse.dim_time_time_key_seq
        START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1
    ),
    rating_date date NOT NULL,
    rating_year integer NOT NULL,
    rating_month integer NOT NULL,
    rating_day integer NOT NULL,
    CONSTRAINT dim_time_pkey PRIMARY KEY (time_key),
    CONSTRAINT dim_time_rating_date_key UNIQUE (rating_date)
);

CREATE TABLE IF NOT EXISTS warehouse.dim_users (
    user_key bigint NOT NULL GENERATED ALWAYS AS IDENTITY (
        SEQUENCE NAME warehouse.dim_users_user_key_seq
        START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1
    ),
    user_id integer NOT NULL,
    CONSTRAINT dim_users_pkey PRIMARY KEY (user_key),
    CONSTRAINT dim_users_user_id_key UNIQUE (user_id)
);

CREATE TABLE IF NOT EXISTS warehouse.fact_ratings (
    rating_id bigint NOT NULL GENERATED ALWAYS AS IDENTITY (
        SEQUENCE NAME warehouse.fact_ratings_rating_id_seq
        START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1
    ),
    user_key bigint NOT NULL,
    movie_key bigint NOT NULL,
    time_key integer NOT NULL,
    rating real NOT NULL,
    CONSTRAINT fact_ratings_pkey PRIMARY KEY (rating_id),
    CONSTRAINT fk_fact_movie FOREIGN KEY (movie_key) REFERENCES warehouse.dim_movies(movie_key),
    CONSTRAINT fk_fact_time FOREIGN KEY (time_key) REFERENCES warehouse.dim_time(time_key),
    CONSTRAINT fk_fact_user FOREIGN KEY (user_key) REFERENCES warehouse.dim_users(user_key)
);

CREATE INDEX IF NOT EXISTS idx_dim_movies_movie_id ON warehouse.dim_movies USING btree (movie_id);
CREATE INDEX IF NOT EXISTS idx_dim_time_rating_date ON warehouse.dim_time USING btree (rating_date);
CREATE INDEX IF NOT EXISTS idx_dim_users_user_id ON warehouse.dim_users USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_fact_movie_key ON warehouse.fact_ratings USING btree (movie_key);
CREATE INDEX IF NOT EXISTS idx_fact_time_key ON warehouse.fact_ratings USING btree (time_key);
CREATE INDEX IF NOT EXISTS idx_fact_user_key ON warehouse.fact_ratings USING btree (user_key);
