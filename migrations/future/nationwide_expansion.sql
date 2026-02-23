-- ============================================================
-- FUTURE: 전국 확장
-- provinces 테이블 추가, cities에 province_id FK
-- 현재 cities.province('서울','경기') → provinces 테이블 정규화
-- ============================================================

CREATE TABLE provinces (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,       -- 서울특별시
    short_name  TEXT NOT NULL UNIQUE        -- 서울
);

INSERT INTO provinces (name, short_name) VALUES
    ('서울특별시','서울'), ('경기도','경기'), ('부산광역시','부산'),
    ('대구광역시','대구'), ('인천광역시','인천'), ('광주광역시','광주'),
    ('대전광역시','대전'), ('울산광역시','울산'), ('세종특별자치시','세종'),
    ('강원특별자치도','강원'), ('충청북도','충북'), ('충청남도','충남'),
    ('전북특별자치도','전북'), ('전라남도','전남'), ('경상북도','경북'),
    ('경상남도','경남'), ('제주특별자치도','제주');

-- cities 테이블에 province_id 추가
ALTER TABLE cities ADD COLUMN province_id INTEGER REFERENCES provinces(id);
UPDATE cities SET province_id = (SELECT id FROM provinces WHERE short_name = cities.province);
