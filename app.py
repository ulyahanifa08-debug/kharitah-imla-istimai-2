const EXPECTED_TOKEN = "kharitah-imla-istimai-2";
const SHEET_NAME = "kharitah-imla-istimai-2";

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.tryLock(10000);

  try {
    if (!e || !e.postData || !e.postData.contents) {
      return jsonResponse({ ok: false, error: "Empty request body" });
    }

    const data = JSON.parse(e.postData.contents);
    if (!data.token || data.token !== EXPECTED_TOKEN) {
      return jsonResponse({ ok: false, error: "Unauthorized token" });
    }

    const ss = SpreadsheetApp.getActiveSpreadsheet();
    let sheet = ss.getSheetByName(SHEET_NAME);
    if (!sheet) sheet = ss.insertSheet(SHEET_NAME);

    if (sheet.getLastRow() === 0) {
      sheet.appendRow(["Timestamp", "Jenis", "Mustawa", "Skor", "Jawaban", "Ringkasan"]);
      sheet.setFrozenRows(1);
    }

    sheet.appendRow([
      new Date(),
      data.jenis || "Imla Istimai - Bab 2 (Alif Layyinah)",
      data.mustawa || "",
      data.skor ?? 0,
      data.jawaban || "",
      data.ringkasan || ""
    ]);

    return jsonResponse({ ok: true, message: "Saved to kharitah-imla-istimai-2" });
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  } finally {
    lock.releaseLock();
  }
}

function doGet(e) {
  try {
    const token = e && e.parameter ? e.parameter.token : "";
    if (!token || token !== EXPECTED_TOKEN) {
      return jsonResponse({ ok: false, error: "Unauthorized token" });
    }

    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = ss.getSheetByName(SHEET_NAME);
    if (!sheet || sheet.getLastRow() <= 1) {
      return jsonResponse({ ok: true, rows: [] });
    }

    const values = sheet.getDataRange().getValues();
    const headers = values[0];
    const rows = values.slice(1).map((row) => {
      const obj = {};
      headers.forEach((h, i) => { obj[h] = row[i]; });
      return obj;
    });

    return jsonResponse({ ok: true, rows: rows });
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  }
}

function jsonResponse(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
