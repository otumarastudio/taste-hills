-- ============================================================
-- 001_schema.sql
-- jmt-donglin v1.0 — AS-IS 기준 스키마
-- 현재 dataset.csv 구조를 그대로 DB화
-- ============================================================

CREATE TABLE IF NOT EXISTS genres (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS categories (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_id INTEGER NOT NULL REFERENCES genres(id),
    name     TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS cities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,          -- '서울' or '성남시'
    province    TEXT NOT NULL,          -- '서울' or '경기'
    zone        TEXT,                   -- 경기: 북부/서부/남부/동부
    UNIQUE(name, province)
);

CREATE TABLE IF NOT EXISTS stations (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE,
    lat     REAL,
    lon     REAL
);

CREATE TABLE IF NOT EXISTS places (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    external_id         TEXT NOT NULL UNIQUE,    -- 카카오맵 place_id
    name                TEXT NOT NULL,
    address             TEXT,
    lat                 REAL NOT NULL,
    lon                 REAL NOT NULL,
    city_id             INTEGER REFERENCES cities(id),
    district            TEXT,                    -- 서울 구 이름 (경기는 NULL)
    category_id         INTEGER REFERENCES categories(id),
    genre_id            INTEGER REFERENCES genres(id),
    image_url           TEXT,

    -- 리뷰 지표 (크롤링 시점 스냅샷)
    kakao_rating        REAL,
    review_count        INTEGER DEFAULT 0,
    adjusted_score      REAL,
    rating_gap          REAL,

    -- Gold 분석
    gold_count          INTEGER DEFAULT 0,
    gold_positive_pct   REAL DEFAULT 0,
    gold_sufficient     INTEGER DEFAULT 0,       -- 0/1

    -- 판정
    verdict             TEXT,       -- 맛집/괜찮음/보통/별로/판별불가
    verdict_code        INTEGER,   -- 3/2/1/0/-1
    bias_level          TEXT,      -- 깨끗/주의/오염
    bias_code           INTEGER,   -- 0/1/2
    reliability         TEXT,      -- 높음/보통/낮음
    reliability_code    INTEGER,   -- 2/1/0

    created_at          TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_places_city ON places(city_id);
CREATE INDEX IF NOT EXISTS idx_places_genre ON places(genre_id);
CREATE INDEX IF NOT EXISTS idx_places_verdict ON places(verdict);
CREATE INDEX IF NOT EXISTS idx_places_bias ON places(bias_level);
CREATE INDEX IF NOT EXISTS idx_places_latlon ON places(lat, lon);

-- 가게 ↔ 역 연결
CREATE TABLE IF NOT EXISTS place_stations (
    place_id    INTEGER NOT NULL REFERENCES places(id),
    station_id  INTEGER NOT NULL REFERENCES stations(id),
    PRIMARY KEY (place_id, station_id)
);

CREATE INDEX IF NOT EXISTS idx_ps_station ON place_stations(station_id);
