"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


_ISO = re.compile(DATE_PATTERN)


def _valid(y: int, m: int, d: int) -> str | None:
    try:
        return datetime(y, m, d).date().isoformat()
    except ValueError:
        return None


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return _valid(int(m[1]), int(m[2]), int(m[3]))
    m = re.fullmatch(r"(\d{2})[/-](\d{2})[/-](\d{4})", s)
    if m:
        return _valid(int(m[3]), int(m[2]), int(m[1]))
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk = trace.get("checker") or {}
    if chk.get("read_from") != "state" and chk.get("state_pass") is not None \
            and bool(chk.get("pass")) != bool(chk["state_pass"]):
        return "CHECKER"
    if chk.get("pass"):
        return None
    steps, gold = trace.get("steps") or {}, trace.get("gold") or {}
    slots = gold.get("slots") or {}
    voice, receipt = steps.get("voice"), steps.get("receipt")
    if (voice is None or receipt is None
            or voice.get("order_id") != slots.get("voice_order_id")
            or receipt.get("order_id") != slots.get("receipt_order_id")
            or normalize_date(receipt.get("delivered_date")) != slots.get("delivered_date")):
        return "SENSE"
    day = receipt.get("delivered_date")
    if day is not None and not _ISO.match(str(day)):
        return "CONTRACT"
    know, mem = steps.get("knowledge"), steps.get("memory")
    if know is None or know.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and (mem is None or mem.get("prior_comp") != gold.get("prior_comp")):
        return "KNOW"
    dec = steps.get("decision")
    if dec is None or dec.get("outcome") != gold.get("outcome") or dec.get("amount") != gold.get("amount"):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    c = Counter(tag for t in traces if (tag := tag_failure(t)))
    return {lab: c.get(lab, 0) for lab in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z."""
    cands = [(-(n / fix_cost[lab]), lab) for lab, n in table.items() if n > 0 and fix_cost.get(lab)]
    return min(cands)[1] if cands else None


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        tag = tag_failure(t)
        if tag:
            row = out.setdefault(t["kind"], {})
            row[tag] = row.get(tag, 0) + 1
    return out
