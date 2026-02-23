"""
build_app.py - dataset.csv -> jmt-donglin.html 빌드 스크립트
=============================================================
CSV 데이터를 압축 JSON으로 변환하고 HTML 템플릿에 삽입하여
단일 파일 인터랙티브 앱을 생성한다.
"""

import csv
import json
import math
import os
import re
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "dataset.csv"
TEMPLATE_PATH = BASE_DIR / "app_template.html"
OUTPUT_PATH = BASE_DIR / "jmt-donglin.html"


def build_dict(values):
    """고유 값 목록 → {값: 인덱스} 딕셔너리 + 정렬된 리스트"""
    unique = sorted(set(v for v in values if v and str(v) != "nan"))
    return {v: i for i, v in enumerate(unique)}, unique


def compress_image_url(url):
    """이미지 URL 접두사 압축"""
    if not url or str(url) == "nan":
        return ""
    prefixes = [
        ("0:", "http://t1.kakaocdn.net/mystore/"),
        ("1:", "http://t1.daumcdn.net/local/kakaomapPhoto/review/"),
        ("2:", "https://postfiles.pstatic.net/"),
        ("3:", "http://t1.kakaocdn.net/fiy_reboot/place/"),
        ("4:", "http://t1.daumcdn.net/localfiy/"),
        ("5:", "http://t1.daumcdn.net/place/"),
        ("6:", "https://t1.kakaocdn.net/one/store/"),
    ]
    for code, prefix in prefixes:
        if url.startswith(prefix):
            return code + url[len(prefix):]
    return url


def parse_stations(station_str):
    """nearest_station 문자열을 역 이름 리스트로 파싱"""
    if not station_str or str(station_str) == "nan" or station_str.strip() == "":
        return []
    return [s.strip() for s in station_str.split() if s.strip()]


def compute_station_coords(rows):
    """역별 좌표 = 해당 역 주변 가게들의 중앙 좌표"""
    station_lats = defaultdict(list)
    station_lons = defaultdict(list)
    for row in rows:
        stations = parse_stations(row.get("nearest_station", ""))
        lat = float(row["latitude"])
        lon = float(row["longitude"])
        for st in stations:
            station_lats[st].append(lat)
            station_lons[st].append(lon)

    coords = {}
    for st in station_lats:
        lats = sorted(station_lats[st])
        lons = sorted(station_lons[st])
        mid = len(lats) // 2
        coords[st] = (round(lats[mid], 6), round(lons[mid], 6))
    return coords


def build_data():
    """CSV 로드 → 압축 JSON 데이터 구조체 생성"""
    print("1. CSV 로드...")
    with open(CSV_PATH, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    print(f"   {len(rows)}건 로드")

    # 딕셔너리 인코딩 구축
    print("2. 딕셔너리 인코딩...")
    genre_map, genre_list = build_dict(r["genre"] for r in rows)
    city_map, city_list = build_dict(r["city"] for r in rows)
    district_map, district_list = build_dict(
        r["district"] for r in rows if r["district"] and str(r["district"]) != "nan"
    )
    category_map, category_list = build_dict(r["category"] for r in rows)
    verdict_list = ["맛집", "괜찮음", "보통", "별로", "판별 불가"]
    verdict_map = {v: i for i, v in enumerate(verdict_list)}
    bias_list = ["깨끗", "주의", "오염"]
    bias_map = {v: i for i, v in enumerate(bias_list)}
    rel_list = ["높음", "보통", "낮음"]
    rel_map = {v: i for i, v in enumerate(rel_list)}

    # 역 딕셔너리
    all_stations = set()
    for r in rows:
        for st in parse_stations(r.get("nearest_station", "")):
            all_stations.add(st)
    station_list = sorted(all_stations)
    station_map = {v: i for i, v in enumerate(station_list)}

    # 역 좌표
    print("3. 역 좌표 계산...")
    station_coords = compute_station_coords(rows)
    station_coord_arr = []
    for st in station_list:
        if st in station_coords:
            lat, lon = station_coords[st]
            station_coord_arr.append([st, lat, lon])

    # 레코드 배열 변환
    print("4. 레코드 배열 변환...")
    records = []
    for r in rows:
        stations = parse_stations(r.get("nearest_station", ""))
        station_idxs = [station_map[s] for s in stations if s in station_map]

        dist_val = r.get("district", "")
        dist_idx = district_map.get(dist_val, -1) if dist_val and str(dist_val) != "nan" else -1

        rec = [
            r["place_id"],                                    # 0: id
            r["name"],                                        # 1: name
            round(float(r["latitude"]), 6),                   # 2: lat
            round(float(r["longitude"]), 6),                  # 3: lon
            category_map.get(r["category"], 0),               # 4: catIdx
            genre_map.get(r["genre"], 0),                     # 5: genreIdx
            city_map.get(r["city"], 0),                       # 6: cityIdx
            float(r["kakao_rating"]),                         # 7: kakaoRating
            int(r["review_count"]),                           # 8: reviewCount
            int(r["gold_count"]),                             # 9: goldCount
            int(r["gold_positive_pct"]),                      # 10: goldPositivePct
            verdict_map.get(r["verdict"], 4),                 # 11: verdictIdx
            bias_map.get(r["bias_level"], 1),                 # 12: biasIdx
            rel_map.get(r["reliability"], 2),                 # 13: reliabilityIdx
            station_idxs,                                     # 14: stationIdxArr
            compress_image_url(r.get("image_url", "")),       # 15: compressedImg
            r["address"],                                     # 16: address
            float(r["adjusted_score"]),                       # 17: adjustedScore
            dist_idx,                                         # 18: districtIdx
        ]
        records.append(rec)

    data = {
        "_g": genre_list,
        "_ci": city_list,
        "_di": district_list,
        "_ca": category_list,
        "_v": verdict_list,
        "_b": bias_list,
        "_r": rel_list,
        "_st": station_list,
        "_sc": station_coord_arr,
        "d": records,
    }

    json_str = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    print(f"   JSON 크기: {len(json_str) / 1024 / 1024:.1f} MB")
    return json_str


def build_html(json_data_str):
    """HTML 템플릿에 데이터를 삽입하여 최종 HTML 생성"""
    print("5. HTML 빌드...")
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        template = f.read()

    html = template.replace("/*__JMT_DATA__*/", f"const D={json_data_str};")

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    size_mb = os.path.getsize(OUTPUT_PATH) / 1024 / 1024
    print(f"   {OUTPUT_PATH.name} 생성 완료 ({size_mb:.1f} MB)")


def main():
    print("=== jmt-donglin 앱 빌드 ===\n")
    json_str = build_data()
    build_html(json_str)
    print("\n빌드 완료!")


if __name__ == "__main__":
    main()
