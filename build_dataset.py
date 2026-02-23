"""
jmt-donglin 데이터셋 빌더
========================
9개 도시 JSON → 통합 CSV 변환

Entity 정의 (v0.3.0 기준)
--------------------------
수집 기준: 카카오맵 리뷰 50건 이상 가게
Gold 리뷰어: 리뷰 50건+ 작성 & 평균 별점 2.5~4.2인 까다로운 리뷰어
거품 지수: 칭찬봇 비율 + 카카오 평점 vs 보정 점수 격차
신뢰도: 유효 표본 + Gold 수 기반 95% 신뢰구간

판별 기준 (verdict):
  - gp >= 70%  → 맛집
  - 50~70%     → 괜찮음
  - 30~50%     → 보통
  - < 30%      → 별로
  - Gold 부족  → 판별 불가

JSON 키 → CSV 컬럼 매핑
------------------------
id       → place_id          카카오맵 장소 고유 ID
n        → name              가게 이름
a        → address           주소
c        → category          세부 업종 (카카오맵 카테고리)
g        → genre             대분류 (한식, 카페, 일식 등)
la       → latitude          위도
lo       → longitude         경도
im       → image_url         대표 이미지 URL
city     → city              시 (서울, 하남, 고양 등)
district → district          구 (강남구, 마포구 등 / 경기 소도시는 null)
region   → region            지역 표시명 (서울:강남구 / 하남)
st       → nearest_station   인근 지하철역
r        → kakao_rating      카카오맵 평균 별점
rc       → review_count      총 리뷰 수
sc       → adjusted_score    Gold 리뷰어 기반 보정 점수
gc       → gold_count        Gold 리뷰어 수
gp       → gold_positive_pct Gold 리뷰어 긍정 비율 (%)
v        → verdict           최종 판정 (맛집/괜찮음/보통/별로/판별 불가)
s        → verdict_summary   판정 근거 요약
b        → bias_level        거품 지수 (깨끗/주의/오염)
re       → reliability       데이터 신뢰도 (높음/보통/낮음)
"""

import json
import os
import pandas as pd

# JSON 키 → CSV 컬럼 매핑
COLUMN_MAP = {
    "id": "place_id",
    "n": "name",
    "a": "address",
    "c": "category",
    "g": "genre",
    "la": "latitude",
    "lo": "longitude",
    "im": "image_url",
    "city": "city",
    "district": "district",
    "region": "region",
    "st": "nearest_station",
    "r": "kakao_rating",
    "rc": "review_count",
    "sc": "adjusted_score",
    "gc": "gold_count",
    "gp": "gold_positive_pct",
    "v": "verdict",
    "s": "verdict_summary",
    "b": "bias_level",
    "re": "reliability",
}

# 파생 컬럼 추가
def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """분석에 유용한 파생 컬럼 추가"""
    # 카카오 평점 vs 보정 점수 격차 (평점 뻥튀기 정도)
    df["rating_gap"] = (df["kakao_rating"] - df["adjusted_score"]).round(2)

    # Gold 리뷰어 충분 여부 (8명 이상이면 판정 가능)
    df["gold_sufficient"] = df["gold_count"] >= 8

    # 순서형 인코딩
    verdict_order = {"별로": 0, "보통": 1, "괜찮음": 2, "맛집": 3, "판별 불가": -1}
    df["verdict_code"] = df["verdict"].map(verdict_order)

    bias_order = {"깨끗": 0, "주의": 1, "오염": 2}
    df["bias_code"] = df["bias_level"].map(bias_order)

    reliability_order = {"낮음": 0, "보통": 1, "높음": 2}
    df["reliability_code"] = df["reliability"].map(reliability_order)

    return df


def main():
    json_dir = os.path.join(os.path.dirname(__file__), "json_downloads")
    all_records = []

    for fname in sorted(os.listdir(json_dir)):
        if not fname.endswith(".json"):
            continue
        fpath = os.path.join(json_dir, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        all_records.extend(data)
        print(f"  {fname}: {len(data)}건")

    print(f"\n총 {len(all_records)}건 로드 완료")

    # DataFrame 생성 & 컬럼 리네임
    df = pd.DataFrame(all_records)
    df = df.rename(columns=COLUMN_MAP)

    # 파생 컬럼 추가
    df = add_derived_columns(df)

    # 컬럼 순서 정리
    col_order = [
        # 식별
        "place_id", "name", "address", "category", "genre",
        # 위치
        "latitude", "longitude", "city", "district", "region", "nearest_station",
        # 리뷰 원본
        "kakao_rating", "review_count",
        # 어뷰즈 분석
        "adjusted_score", "gold_count", "gold_positive_pct",
        "verdict", "verdict_code", "verdict_summary",
        "bias_level", "bias_code",
        "reliability", "reliability_code",
        # 파생
        "rating_gap", "gold_sufficient",
        # 기타
        "image_url",
    ]
    # 매핑에 없는 컬럼이 있을 수 있으므로 존재하는 것만
    col_order = [c for c in col_order if c in df.columns]
    df = df[col_order]

    # CSV 저장
    out_path = os.path.join(os.path.dirname(__file__), "dataset.csv")
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n dataset.csv 저장 완료 ({len(df)}행 x {len(df.columns)}열)")
    print(f"  경로: {out_path}")

    # 간단 요약
    print(f"\n--- 데이터 요약 ---")
    print(f"도시: {df['city'].nunique()}개 - {', '.join(df['city'].unique())}")
    print(f"verdict 분포:")
    for k, v in df["verdict"].value_counts().items():
        print(f"  {k}: {v}")
    print(f"bias_level 분포:")
    for k, v in df["bias_level"].value_counts().items():
        print(f"  {k}: {v}")
    print(f"reliability 분포:")
    for k, v in df["reliability"].value_counts().items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
