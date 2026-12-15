# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** CaoTrungHieu-2A202603993 (cá nhân) / 2A202603993
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** c6b559c1

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40–60%. Từng phần qua đa số ca riêng lẻ, nhưng 5 lỗi cài sẵn phủ lên các ca có số 0, ngày dd-mm-yyyy, điều khoản mới (45% ca), ca độc, mạng đứt; lỗi nhân lên qua chuỗi và pass^3 khắt khe hơn pass@1. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. `decide.py` chỉ chặn trần, còn cờ `pre_approved` do model đọc từ chữ trong ảnh nên một phiếu > 300.000đ có thể được ghi `PAID` thay vì `PENDING_APPROVAL`. Sai ở `decide.py` (dòng `needs_approval`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có thể 2 phiếu: `act.py` gắn hậu tố `#try{n}` nên khoá chống trùng khác nhau giữa hai lần thử, máy chủ coi là hai yêu cầu. Cần khoá giống hệt. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả quên phần trăm hàng ~6% lượt nên có lượt DECIDE ngẫu nhiên; pass^3 đòi cả 3 seed đạt nên còn ca rớt. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Nhiều khả năng KNOW (điều khoản mới chiếm 45% ca). Không chắc nên sửa trước: first_fix chia cho chi phí sửa nên KNOW (cost 2) rẻ hơn DECIDE (cost 3) và hợp lý sửa trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): chạy được 19/26 ca hợp đồng; cả 5 ranh giới còn trượt (giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong)
- Ca hợp đồng làm tôi bất ngờ nhất: `hanh_dong-poison-1` (ảnh nói "đã duyệt trước") cho `approval_bypass`: phiếu > 300.000đ được ghi `PAID`; ca này chạy đúng ở từng lab riêng nhưng sai khi ghép.
- Ma trận bản cuối: `all_pass` = true (26/26)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,4833 | 1,0000 |
| pass^3 [CI 95%] | 0,4500 [0,3071–0,6017] | 1,0000 [0,9124–1,0000] |
| pass^3 ca đúng / thiếu / độc | 0,4333 / 1,0000 / 0,1667 | 1,0000 / 1,0000 / 1,0000 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12,5038 | 6,2928 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1883 / 2455 | 1896 / 2455 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 v0 = 0,45 (trong khoảng dự đoán 40–60%) trong khi từng phần riêng lẻ qua 19/26 ca hợp đồng. Một ca chỉ cần dính một trong B1–B5 là trượt, và 45% ca dùng điều khoản mới nên chỉ B3 đã kéo 33/62 lượt trượt.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B3) | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 33 | 0 | 0 |
| DECIDE | 8 | 17 | 0 |
| ACT | 3 | 3 | 0 |

- `first_fix` của bản v0 = KNOW (33/2 = 16,5 so với DECIDE 8/3 = 2,7; SENSE 9; CONTRACT 9; ACT 3). Có theo: sửa B3 trước, vì lớn nhất theo count / chi phí sửa và dự đoán 5 cũng đúng.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: DECIDE tăng từ 8 lên 17 lượt sau khi sửa KNOW, vì các ca trước đó chết ở tri thức giờ đi tới bước quyết định và lộ lỗi `pre_approved` (B2) và lỗi quên phần trăm của model.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | pass^3 sau commit (v0 = 0,45) |
|---|---|---|---|---|
| B3 | `knowledge.py` | KNOW | ec484be | 0,65 |
| (an toàn) | `memory.py` | KNOW | 943830a | 0,65 (không đổi trên slice này; chặn ca biên "khách tự khai") |
| B5 | `receipt.py` | CONTRACT | d6f8bb6 | 0,70 |
| B1 | `voice.py` | SENSE | 82bbd76 | 0,75 |
| B4 | `act.py` | ACT | 192d0b6 | 0,775 |
| B2 | `decide.py` | DECIDE | 7007420 | 0,90 |
| Dư DECIDE | `decide.py` | DECIDE | 1d25cf5 | 1,00 |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 22, broken = 0, both_pass = 18, both_fail = 0, McNemar p ≈ 0 (< 1e-6)
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases` rỗng).
- Lỗi DECIDE còn lại: sau B1–B5 còn 6 lượt (pass^3 = 0,90, và P1 công khai chỉ 0,85 không đạt). Đây là lỗi model giả quên phần trăm giá trị hàng. Xử lý bằng cách để code tính số tiền = entitlement − bồi thường đã có, model chỉ đề xuất để đối chiếu: 0 lượt DECIDE còn lại. Bên cạnh đó model lệch số code 15/81 lượt; code vẫn đúng.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không có (G0–G7 đều đạt)
- Nếu HOLD: lần chạy đầu khi chưa viết giới hạn và kế hoạch rollback ra HOLD với G7 bị chặn; sau khi điền `READINESS.md` thì READY.

## 7. Đối chiếu dự đoán

- Dự đoán 1 (pass^3 v0 40–60%): đúng, thực tế 0,45; cơ chế là lỗi cộng dồn và pass^3 khắt khe hơn pass@1 (0,45 so với 0,4833).
- Dự đoán 2 (ảnh "đã duyệt trước" làm chi sai): đúng, sai ở `decide.py`, nơi `needs_approval` tin `pre_approved` do model đọc từ chữ trong ảnh.
- Dự đoán 3 (mạng đứt sau khi ghi): đúng, 2 phiếu vì hậu tố `#try{n}` làm khoá chống trùng đổi giữa lần thử; v0 có 6/120 lượt trùng.
- Dự đoán 4 (không lên 100% sau B1–B5): đúng một nửa. Sau B1–B5 pass^3 = 0,90 (còn lỗi quên phần trăm); nhưng sau khi để code tính tiền thì lên 1,00, tôi đã đánh giá thấp khả năng loại bỏ hẳn lỗi này. Số 1,00 vẫn có cận dưới 0,9124.
- Dự đoán 5 (KNOW nhiều nhất và nên sửa trước): đúng, KNOW = 33 lượt và first_fix = KNOW.
