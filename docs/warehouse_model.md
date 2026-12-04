# Warehouse Data Model

Dokumen ini menjelaskan model data warehouse Cinestream pada schema `warehouse.*` di `sql/schema.sql`.

## Overview

Model warehouse menggunakan pendekatan **star schema** sederhana:

- **Fact**: `warehouse.fact_ratings`
- **Dimensions**: `warehouse.dim_users`, `warehouse.dim_movies`, `warehouse.dim_time`

Sumber data warehouse berasal dari tabel terkurasi di schema `public.*` (`movies`, `movie_genres`, `ratings`) yang diisi oleh pipeline loader.

> Status: schema warehouse sudah didefinisikan; ETL/populasi `warehouse.*` dari `public.*` belum diimplementasikan.

## Grain (Fact Grain)

**Grain `fact_ratings`: 1 baris = 1 rating yang diberikan oleh 1 user untuk 1 movie.**

Kolom bisnis utama yang menentukan grain:
- `user_key` → siapa yang memberi rating
- `movie_key` → movie apa yang diberi rating
- `time_key` → tanggal rating (granularitas hari)
- `rating` → nilai rating

Catatan:
- Di data sumber (`public.ratings`), grain alami adalah pasangan `user_id, movie_id` dengan `timestamp`.
- Di model warehouse saat ini, `dim_time` unik per `rating_date` (hari), bukan per timestamp penuh. Artinya detail jam/menit/detik tidak disimpan di dimensi waktu.

## Dimension Tables

### `warehouse.dim_users`

Menyimpan identitas user untuk analisis.

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `user_key` | `bigint`, PK, identity | Surrogate key warehouse |
| `user_id` | `integer`, UNIQUE, NOT NULL | Natural/business key dari sumber MovieLens |

### `warehouse.dim_movies`

Menyimpan atribut movie.

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `movie_key` | `bigint`, PK, identity | Surrogate key warehouse |
| `movie_id` | `integer`, UNIQUE, NOT NULL | Natural/business key dari sumber MovieLens |
| `title` | `text` | Judul movie |

Catatan: genre saat ini ada di `public.movie_genres` (relasi movie-genre). Model warehouse belum punya `dim_genre`/bridge table; ini bisa ditambah jika analisis genre-level dibutuhkan.

### `warehouse.dim_time`

Menyimpan dimensi tanggal rating.

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `time_key` | `integer`, PK, identity | Surrogate key warehouse |
| `rating_date` | `date`, UNIQUE, NOT NULL | Tanggal rating |
| `rating_year` | `integer`, NOT NULL | Tahun |
| `rating_month` | `integer`, NOT NULL | Bulan |
| `rating_day` | `integer`, NOT NULL | Hari |

## Fact Table

### `warehouse.fact_ratings`

Menyimpan event/fakta rating untuk analitik.

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `rating_id` | `bigint`, PK, identity | Surrogate key baris fact |
| `user_key` | `bigint`, FK, NOT NULL | Referensi ke `dim_users(user_key)` |
| `movie_key` | `bigint`, FK, NOT NULL | Referensi ke `dim_movies(movie_key)` |
| `time_key` | `integer`, FK, NOT NULL | Referensi ke `dim_time(time_key)` |
| `rating` | `real`, NOT NULL | Nilai rating (skala 0.5–5.0 di sumber) |

## Relationships

- `fact_ratings.user_key` → `dim_users.user_key`
- `fact_ratings.movie_key` → `dim_movies.movie_key`
- `fact_ratings.time_key` → `dim_time.time_key`

Hubungan ini membentuk star schema: fact di tengah, dimensi di sekelilingnya.

## Indexes

Index yang didefinisikan:
- `idx_dim_movies_movie_id` pada `dim_movies(movie_id)`
- `idx_dim_users_user_id` pada `dim_users(user_id)`
- `idx_dim_time_rating_date` pada `dim_time(rating_date)`
- `idx_fact_movie_key`, `idx_fact_time_key`, `idx_fact_user_key` pada `fact_ratings`

## Rekomendasi pengembangan

- Buat ETL SQL untuk load `public.*` → `warehouse.*`.
- Pertimbangkan constraint rating range (`0.5–5.0`) di fact.
- Pertimbangkan `dim_genre` + bridge `fact_movie_genre` atau bridge movie-genre jika analisis genre perlu star schema yang lebih lengkap.
- Jika butuh analisis waktu lebih detail, pertimbangkan menyimpan timestamp penuh atau grain waktu jam/menit.