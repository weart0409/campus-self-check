# 데이터와 실험으로 설득하기 — 기말 과제 프로젝트

세계 행복 보고서(World Happiness Report, 2019–2025) 데이터 분석·예측모델·시뮬레이션을 기반으로, A/B 테스트 및 부산대 효원상담원 **'자기이해 아카이빙 개인 페이지'** 서비스 아젠다까지 하나의 논리로 연결하는 6단계 프로젝트 저장소입니다.

## 폴더 구조

```text
final/
├── README.md
├── ab_test/
│   ├── index.html                                               # 서버 비용 0원 모바일 반응형 A/B 테스트 & B안 프로토타입 웹앱
│   ├── google_apps_script.gs                                    # Google Sheets 자동 기록 백엔드 스크립트
│   └── DEPLOY_GUIDE.md                                          # 무료 배포(GitHub Pages) 및 실험 운영 가이드
├── data/
│   └── World_Happiness_Report_2019_to_2025_Decomposition.csv   # Kaggle 원천 데이터 (1,022행 × 14열)
├── docs/
│   └── NOTION_데이터분석_종합정리.md                              # 노션(Notion) 임포트·복붙용 종합 정리 문서
├── src/
│   ├── whr_analysis_and_simulation.py                           # 1~3단계 통계 분석·모델링·시뮬레이션·차트 생성 코드
│   └── ab_test_power_and_analysis.py                            # 4단계 A/B 테스트 표본수 산출 및 실측 CSV 통계 검정기
└── outputs/
    ├── figures/
    │   ├── fig1_high_gdp_paradox_and_korea.png                  # 고소득국의 역설 & 한국 6대 요인 백분위
    │   ├── fig2_statistical_drivers_2025.png                    # 대륙별 ANOVA & 표준화 회귀계수(β)
    │   ├── fig3_model_comparison_and_importance.png             # 트랙 A/B 모델 CV 비교 & 변수 중요도
    │   └── fig4_korea_whatif_simulation.png                     # 한국 What-If 시뮬레이션 점수 & 순위 궤적
    └── tables/
        ├── track_a_cv_comparison.csv                            # 트랙 A(패널 N=1,013) 교차검증 결과
        ├── track_b_cv_comparison.csv                            # 트랙 B(2025 N=145) 교차검증 결과
        ├── track_b_ols_coefficients.csv                         # 2025 OLS 계수·표준화 β·VIF 테이블
        ├── korea_whatif_simulation.csv                          # 한국 시나리오별 예측 점수 및 순위표
        └── ab_test_power_plan.csv                               # 4단계 A/B 테스트 검정력·목표 표본 수 테이블
```

## 과제 진행 현황 (6단계)

- [x] **1단계**: 데이터 수집 조사 및 실제 수집 (`kagglehub` 활용 WHR 2019–2025 확보 및 품질 감사)
- [x] **2단계**: 통계 기법 기반 분석 및 핵심 인사이트 도출 (ANOVA, 고소득국 역설, 다중회귀)
- [x] **3단계**: 예측모델 구축(Track A/B) 및 한국 행복 순위 상승 What-if 시뮬레이션
- [x] **4단계**: A/B 테스트 웹페이지·무료 백엔드 설계 완료 *(배포 및 실측 데이터 수집 대기)*
- [ ] **5단계**: 신규 서비스/아젠다 제안 (부산대 효원상담원 '자기이해 아카이빙 개인 페이지')
- [ ] **6단계**: 최종 설득용 PPT 제작

## 재실행 방법

```powershell
python src/whr_analysis_and_simulation.py
```
