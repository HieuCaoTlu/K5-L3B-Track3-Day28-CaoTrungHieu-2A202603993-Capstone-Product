"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm; "không" là chữ số 0, KHÔNG phải từ đệm
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_MARK = "đê hát"
_TOKEN = re.compile(r"[^\s,.!?]+")


def _spoken(low: str, pos: int) -> tuple[str | None, int]:
    """Đọc chữ số sau một lần "đê hát". Trả (mã hoặc None nếu không đủ 3 chữ số, vị trí kết thúc)."""
    start = pos + len(_MARK)
    digits: list[str] = []
    end = start
    for m in _TOKEN.finditer(low, start):
        tok = m.group(0)
        if tok in FILLERS:
            continue
        if tok in WORD2DIGIT:
            digits.append(WORD2DIGIT[tok])
            end = m.end()
            if len(digits) == 3:
                break
        else:
            break
    return ("DH-" + "".join(digits) if len(digits) == 3 else None), end


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md). Khách tự sửa: mã nói SAU CÙNG thắng."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    low = transcript.lower()
    found: list[tuple[int, str | None, int, float]] = []     # (vị trí, mã, vị trí cuối, độ tin cậy)
    for m in _WRITTEN.finditer(transcript):
        found.append((m.start(), f"DH-{m.group(2)}", m.end(), 0.95))
    for m in re.finditer(_MARK, low):
        code, end = _spoken(low, m.start())
        found.append((m.start(), code, end, 0.8))
    if not found:
        return out
    pos, code, end, conf = max(found, key=lambda f: f[0])     # lần nhắc cuối cùng
    if code is None:                                          # đọc dở: không tự điền, hỏi lại
        return out
    out.update(order_id=code, confidence=conf, evidence=transcript[pos:end], ask_back=False)
    return out
