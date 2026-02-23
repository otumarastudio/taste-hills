-- ============================================================
-- FUTURE: B2B 사장님 대시보드
-- 가게 인증 → 구독 → 경쟁 분석 → 개선 가이드
-- ============================================================

CREATE TABLE business_owners (
    id          TEXT PRIMARY KEY,
    email       TEXT NOT NULL UNIQUE,
    name        TEXT,
    phone       TEXT,
    created_at  TEXT DEFAULT (datetime('now'))
);

-- 사장님 ↔ 가게 인증
CREATE TABLE business_claims (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id    TEXT NOT NULL REFERENCES business_owners(id),
    place_id    INTEGER NOT NULL REFERENCES places(id),
    status      TEXT DEFAULT 'pending',     -- pending/verified/rejected
    verify_method TEXT,                     -- 사업자등록번호, 전화인증
    claimed_at  TEXT DEFAULT (datetime('now')),
    verified_at TEXT,
    UNIQUE (owner_id, place_id)
);

-- 구독 플랜
CREATE TABLE subscription_plans (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,              -- 무료/베이직/프로/프리미엄
    price       INTEGER DEFAULT 0,         -- 월 요금 (원)
    features    TEXT                        -- JSON
);

CREATE TABLE business_subscriptions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id    TEXT NOT NULL REFERENCES business_owners(id),
    plan_id     INTEGER NOT NULL REFERENCES subscription_plans(id),
    status      TEXT DEFAULT 'active',
    started_at  TEXT DEFAULT (datetime('now')),
    expires_at  TEXT
);

-- Verified Clean 배지
CREATE TABLE verified_badges (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    place_id    INTEGER NOT NULL REFERENCES places(id),
    badge_type  TEXT NOT NULL,              -- verified_clean, hidden_gem, consistent
    granted_at  TEXT DEFAULT (datetime('now')),
    is_active   INTEGER DEFAULT 1,
    UNIQUE (place_id, badge_type)
);
