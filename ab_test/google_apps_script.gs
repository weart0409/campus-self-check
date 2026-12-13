/**
 * Google Sheets A/B 테스트 자동 수집 스크립트 (서버 비용 0원)
 * - session_id 기준으로 행(Row)을 Upsert하여:
 *   1) impression: clicked = 0 신규 행 생성
 *   2) click:      해당 session_id 행의 clicked = 1, dwell_ms 업데이트
 *   3) rating:     해당 session_id 행의 autonomy_score(1~7) 업데이트
 */

const SHEET_NAME = "ab_logs";
const HEADERS = [
  "session_id",
  "variant",
  "clicked",
  "autonomy_score",
  "dwell_ms",
  "device",
  "first_seen_at",
  "last_updated_at"
];

function getOrCreateSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(HEADERS);
    sheet.getRange(1, 1, 1, HEADERS.length).setFontWeight("bold");
  }
  return sheet;
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);

  try {
    const rawText = e.postData && e.postData.contents ? e.postData.contents : "{}";
    const data = JSON.parse(rawText);

    const sessionId = String(data.session_id || "").trim();
    const variant = String(data.variant || "").trim();
    const eventType = String(data.event_type || "impression").trim();
    const clicked = Number(data.clicked || 0);
    const score = data.autonomy_score !== undefined && data.autonomy_score !== "" ? Number(data.autonomy_score) : "";
    const dwellMs = Number(data.dwell_ms || 0);
    const device = String(data.device || "");
    const nowIso = String(data.timestamp || new Date().toISOString());

    if (!sessionId || (variant !== "A" && variant !== "B")) {
      return ContentService.createTextOutput(JSON.stringify({ status: "ignored" }))
        .setMimeType(ContentService.MimeType.JSON);
    }

    const sheet = getOrCreateSheet();
    const lastRow = sheet.getLastRow();
    let targetRow = -1;

    if (lastRow > 1) {
      const sessionIds = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
      for (let i = 0; i < sessionIds.length; i++) {
        if (String(sessionIds[i][0]) === sessionId) {
          targetRow = i + 2;
          break;
        }
      }
    }

    if (targetRow === -1) {
      // 신규 방문자 기록
      sheet.appendRow([
        sessionId,
        variant,
        clicked,
        score,
        dwellMs,
        device,
        nowIso,
        nowIso
      ]);
    } else {
      // 기존 session_id 행 업데이트 (clicked=1 또는 autonomy_score 갱신)
      if (eventType === "click" || clicked === 1) {
        sheet.getRange(targetRow, 3).setValue(1);
        if (dwellMs > 0) {
          sheet.getRange(targetRow, 5).setValue(dwellMs);
        }
      }
      if (score !== "") {
        sheet.getRange(targetRow, 4).setValue(score);
      }
      sheet.getRange(targetRow, 8).setValue(nowIso);
    }

    return ContentService.createTextOutput(JSON.stringify({ status: "ok" }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ status: "error", message: String(err) }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return ContentService.createTextOutput("A/B Test Logger is running.")
    .setMimeType(ContentService.MimeType.TEXT);
}
