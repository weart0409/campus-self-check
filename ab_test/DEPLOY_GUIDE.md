# 🚀 서버 비용 0원 A/B 테스트 무료 배포 및 실험 운영 가이드

본 가이드는 **`ab_test/index.html`**을 **Google Sheets(데이터 자동 저장)** + **GitHub Pages(또는 Cloudflare Pages)**로 5분 만에 무료 배포하고, 통계적으로 유효한 A/B 테스트 데이터를 수집하는 절차를 정리합니다.

---

## 1단계. Google Sheets + Apps Script 백엔드 연결 (3분)

1. 새 **Google 스프레드시트**를 생성합니다. (이름 예: `AB_Test_SelfUnderstanding_Logs`)
2. 상단 메뉴 **[확장 프로그램] → [Apps Script]** 클릭.
3. 기본 코드를 모두 지우고, [google_apps_script.gs](file:///C:/Users/samsung/Desktop/final/ab_test/google_apps_script.gs) 전체 코드를 복사해 붙여넣은 뒤 저장(`Ctrl+S`).
4. 우측 상단 **[배포] → [새 배포]** 클릭:
   - 유형 선택(톱니바퀴): **웹 앱(Web app)**
   - 실행 주체: **나(Me)**
   - 액세스 권한이 있는 사용자: **모든 사용자(Anyone)** *(중요!)*
5. **[배포]** 클릭 후 권한 승인 → 생성된 **웹 앱 URL (`https://script.google.com/macros/s/.../exec`)** 복사.
6. [index.html](file:///C:/Users/samsung/Desktop/final/ab_test/index.html)에서 아래 줄을 찾아 복사한 URL을 입력하고 저장합니다.
   ```javascript
   const GAS_WEB_APP_URL = "여기에_복사한_웹앱_URL_붙여넣기";
   ```

---

## 2단계. 무료 정적 웹 호스팅 배포 (2분)

### 방법 A: GitHub Pages (가장 추천)
1. GitHub에 새 Public 저장소(예: `campus-self-check`) 생성.
2. `ab_test/index.html` 파일을 저장소 루트에 업로드(Commit).
3. 저장소 **[Settings] → [Pages]** → Branch를 `main` / `(root)`로 설정 후 Save.
4. 약 1분 뒤 발급되는 `https://아이디.github.io/campus-self-check/` 링크로 접속 테스트!

### 방법 B: Cloudflare Pages / Netlify Drop (회원가입 후 드래그 앤 드롭)
- [Netlify Drop](https://app.netlify.com/drop) 또는 Cloudflare Pages에 `ab_test/` 폴더를 그대로 드래그 앤 드롭하면 30초 만에 HTTPS URL이 생성됩니다.

---

## 3단계. 발표 시연용 미리보기 URL 팁
실제 실험 데이터를 오염시키지 않고 PPT 발표 중 A안/B안 프로토타입 화면을 바로 띄워 시연하려면 URL 뒤에 파라미터를 붙이세요.
- **A안(통제군) 시연**: `https://내주소/?preview=A`
- **B안(실험군 — 통합 아카이빙 대시보드) 시연**: `https://내주소/?preview=B`
  *(상단 노란 안내 배너가 표시되며, 클릭·평가 로그가 Google Sheets에 기록되지 않습니다.)*

---

## 4단계. 실험 설계 검증 포인트 & 목표 표본 수

1. **카피 동등성(Parity) 보정**:
   - 초기 초안은 A안(제목 18자/본문 42자)과 B안(제목 26자/본문 59자)의 길이 편차가 컸으나, 실험 편향을 막기 위해 **제목(21자 vs 24자)·본문(51자 vs 53자)·버튼(16자 vs 16자)** 수준으로 분량과 어조를 균형화했습니다.
2. **목표 표본 수 (유의수준 $\alpha=0.05$, 검정력 $80\%$ 기준)**:
   - 예상 전환율 $15\% \to 35\%$ ($\text{MDE}=+20\%p$): 그룹당 **71명** (총 **142명**)
   - 예상 전환율 $20\% \to 40\%$ ($\text{MDE}=+20\%p$): 그룹당 **81명** (총 **162명**)
   - 예상 전환율 $15\% \to 30\%$ ($\text{MDE}=+15\%p$): 그룹당 **119명** (총 **238명**)
   - **권장**: 학과 단톡방·에브리타임·지인 공유 시 최소 **총 150명 이상**(그룹당 약 75명 이상) 노출이 쌓일 때까지 수집한 뒤, Google Sheets에서 `파일 → 다운로드 → 쉼표로 구분된 값(.csv)`으로 내려받아 `src/ab_test_power_and_analysis.py`로 자동 분석하세요.
3. **블라인드 유지 원칙**:
   - 공유 멘트에도 *"심리검사/행복도 설문"* 대신 **"대학생 진로·자기이해 안내 페이지 피드백 테스트(1분 소요)"**처럼 중립적으로 안내해야 실험 의도 노출(Hawthorne/Demand Effect)을 방지할 수 있습니다.
