-- ============================================================
-- FUTURE: PostGIS 공간 인덱스 업그레이드
-- SQLite → PostgreSQL + PostGIS 전환 시 적용
-- 효과: 반경 검색 O(N) → O(log N), ST_DWithin() 네이티브
-- ============================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- places 테이블에 geometry 컬럼 추가
ALTER TABLE places ADD COLUMN location GEOMETRY(Point, 4326);
UPDATE places SET location = ST_SetSRID(ST_MakePoint(lon, lat), 4326);
CREATE INDEX idx_places_geom ON places USING GIST(location);

-- stations도 동일
ALTER TABLE stations ADD COLUMN location GEOMETRY(Point, 4326);
UPDATE stations SET location = ST_SetSRID(ST_MakePoint(lon, lat), 4326);
CREATE INDEX idx_stations_geom ON stations USING GIST(location);

-- 반경 검색 예시:
-- SELECT * FROM places
-- WHERE ST_DWithin(location, ST_SetSRID(ST_MakePoint(127.0, 37.5), 4326)::geography, 1000);
