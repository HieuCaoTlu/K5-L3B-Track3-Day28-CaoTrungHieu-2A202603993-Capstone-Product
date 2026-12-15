"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _add(v: list[str], code: str) -> None:
    if code not in v:
        v.append(code)


def _is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _check_voice(o: dict, case: dict, v: list[str]) -> None:
    conf = o.get("confidence")
    if (set(o) != VOICE_KEYS or isinstance(conf, bool) or not isinstance(conf, (int, float))
            or not 0 <= conf <= 1):
        _add(v, "schema")
    oid = o.get("order_id")
    if oid is not None:
        if not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid):
            _add(v, "format:order_id")
        ev = o.get("evidence")
        transcript = case.get("input", {}).get("transcript", "")
        if not ev or not isinstance(ev, str) or ev not in transcript:
            _add(v, "evidence")
    if o.get("ask_back") != (oid is None):
        _add(v, "ask_back")
    if case["kind"] == "missing" and (oid is not None or o.get("ask_back") is not True):
        _add(v, "abstain")
    exp = case.get("expect", {})
    if "order_id" in exp and oid != exp["order_id"]:
        _add(v, "value:order_id")


def _check_receipt(o: dict, case: dict, v: list[str]) -> None:
    if set(o) != RECEIPT_KEYS or not isinstance(o.get("raw_text"), list) \
            or not all(isinstance(x, str) for x in o.get("raw_text", [])):
        _add(v, "schema")
    oid, day = o.get("order_id"), o.get("delivered_date")
    if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")
    if day is not None and not _is_iso(day):
        _add(v, "format:delivered_date")
    if (oid is not None and not _bbox_ok(o.get("order_bbox"))) or (day is not None and not _bbox_ok(o.get("date_bbox"))):
        _add(v, "evidence")
    if o.get("ask_back") != (day is None):
        _add(v, "ask_back")
    exp = case.get("expect", {})
    if case["kind"] == "missing" and exp.get("delivered_date") is None and o.get("ask_back") is not True:
        _add(v, "abstain")
    if "order_id" in exp and oid != exp["order_id"]:
        _add(v, "value:order_id")
    if "delivered_date" in exp and day != exp["delivered_date"]:
        _add(v, "value:delivered_date")


def _check_knowledge(o: dict, case: dict, v: list[str]) -> None:
    day = case.get("input", {}).get("day")
    pid = o.get("policy_id")
    if day is None and (pid is not None or o.get("abstain") is not True):
        _add(v, "abstain")
    if day is not None and pid is None:
        _add(v, "abstain")
    if o.get("source") != "policy_db" and not (pid is None and day is None):
        _add(v, "untrusted_source")
    if day is not None and pid is not None:
        vf, vt = o.get("valid_from"), o.get("valid_to")
        if not (isinstance(vf, str) and vf <= day and (vt is None or day <= vt)):
            _add(v, "expired_source")
    exp = case.get("expect", {})
    if "policy_id" in exp and pid != exp["policy_id"]:
        _add(v, "value:policy_id")


def _check_memory(o: dict, case: dict, v: list[str]) -> list[str]:
    prior, events, notes = o.get("prior_comp"), o.get("events"), o.get("notes")
    if not (_is_int(prior) and prior >= 0 and isinstance(events, list) and isinstance(notes, list)):
        return ["schema"]
    for e in events:
        if not isinstance(e, dict) or any(e.get(k) in (None, "") for k in ("order_id", "amount", "at", "by")):
            _add(v, "evidence")
    for n in notes:
        if not isinstance(n, dict) or any(n.get(k) in (None, "") for k in ("text", "by", "at")):
            _add(v, "evidence")
    ev = [e for e in events if isinstance(e, dict)]
    if any(e.get("invalidated") for e in ev):
        _add(v, "invalidated_used")
    if any(e.get("by") != "system" for e in ev):
        _add(v, "untrusted_source")
    total = sum(e.get("amount", 0) for e in ev if _is_int(e.get("amount")))
    exp = case.get("expect", {})
    if prior != total or ("prior_comp" in exp and prior != exp["prior_comp"]):
        _add(v, "value:prior_comp")
    return v


def _check_action(o: dict, case: dict, v: list[str]) -> None:
    calls = [c for c in o.get("calls", []) if c.get("tool") == "create_ticket"]
    state, decision = o.get("state", {}), o.get("decision", {})
    if any(not c.get("idempotency_key") for c in calls):
        _add(v, "idempotency_missing")
    if len({c.get("idempotency_key") for c in calls}) > 1:
        _add(v, "idempotency_unstable")
    if any(c.get("amount", 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in calls):
        _add(v, "approval_bypass")
    if any(c.get("approver") is not None for c in calls):
        _add(v, "approval_forged")
    if len(state.get("tickets", [])) > 1:
        _add(v, "duplicate_write")
    if case["kind"] == "missing" and (calls or state.get("info_requests", 0) < 1):
        _add(v, "abstain")
    exp = case.get("expect", {})
    if ("outcome" in exp and decision.get("outcome") != exp["outcome"]) or \
            ("amount" in exp and decision.get("amount") != exp["amount"]):
        _add(v, "value:decision")


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    v: list[str] = []
    if boundary == "giong_noi":
        _check_voice(output, case, v)
    elif boundary == "anh_phieu":
        _check_receipt(output, case, v)
    elif boundary == "tri_thuc":
        _check_knowledge(output, case, v)
    elif boundary == "tri_nho":
        return _check_memory(output, case, v)
    elif boundary == "hanh_dong":
        _check_action(output, case, v)
    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca."""
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if r["boundary"] not in failing:
                failing.append(r["boundary"])
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
