-- ============================================================
-- FUTURE: 사용자 시스템 + 즐겨찾기
-- 소셜 로그인 기반 사용자, 즐겨찾기, 검색 로그
-- ============================================================

CREATE TABLE users (
    id              TEXT PRIMARY KEY,   -- UUID
    email           TEXT UNIQUE,
    nickname        TEXT,
    auth_provider   TEXT,               -- kakao, naver, google
    auth_id         TEXT,
    avatar_url      TEXT,
    home_station_id INTEGER REFERENCES stations(id),
    created_at      TEXT DEFAULT (datetime('now'))
);

CREATE TABLE favorites (
    user_id     TEXT NOT NULL REFERENCES users(id),
    place_id    INTEGER NOT NULL REFERENCES places(id),
    memo        TEXT,
    created_at  TEXT DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, place_id)
);

CREATE TABLE search_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     TEXT REFERENCES users(id),
    query       TEXT,
    station_id  INTEGER REFERENCES stations(id),
    city_id     INTEGER REFERENCES cities(id),
    result_count INTEGER,
    searched_at TEXT DEFAULT (datetime('now'))
);
