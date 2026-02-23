-- ============================================================
-- FUTURE: 스코어 시계열 (트렌드 추적)
-- 크롤링 배치마다 스냅샷 보존 → "3개월 전 보통 → 지금 찐맛집"
-- ============================================================

CREATE TABLE crawl_batches (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at  TEXT DEFAULT (datetime('now')),
    finished_at TEXT,
    place_count INTEGER DEFAULT 0,
    status      TEXT DEFAULT 'running'
);

CREATE TABLE place_scores (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    place_id            INTEGER NOT NULL REFERENCES places(id),
    batch_id            INTEGER REFERENCES crawl_batches(id),
    kakao_rating        REAL,
    review_count        INTEGER,
    gold_count          INTEGER,
    gold_positive_pct   REAL,
    verdict             TEXT,
    bias_level          TEXT,
    scored_at           TEXT DEFAULT (datetime('now')),
    UNIQUE (place_id, batch_id)
);

-- 최신 스코어 뷰
CREATE VIEW current_scores AS
SELECT * FROM place_scores
WHERE (place_id, scored_at) IN (
    SELECT place_id, MAX(scored_at) FROM place_scores GROUP BY place_id
);
