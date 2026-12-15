# Hồ sơ sẵn sàng · Sản phẩm C-M3 · Cao Trung Hiếu · 2A202603993

> Mọi con số lấy từ `results/` (chạy `python run.py all`), kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `c6b559c1029b40f7…` (40 ca, seed 11/22/33, mã nhóm 2A202603993)
- pass^3 = 1,0000 [CI 95% Wilson 0,9124–1,0000, n = 40 ca], pass@1 = 1,0000 (bản v0: pass^3 = 0,4500 [0,3071–0,6017], pass@1 = 0,4833)
- So có cặp với bản v0: fixed 22, broken 0, McNemar p = 0,0000 (hai phía, chính xác; p < 1e-6), 18 ca đạt cả hai bản, không ca nào thoái lui
- Chi phí trên mỗi lượt đạt 6,2928 VND (v0: 12,5038); độ trễ p50 1896 ms, p95 2455 ms (mô phỏng, không phải hoá đơn API)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (120 lượt): CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0. Bản v0 trượt 62 lượt: KNOW 33, SENSE 9, CONTRACT 9, DECIDE 8, ACT 3.
- Lý do chọn bản đưa vào sản phẩm: bản cuối đạt pass^3 cận dưới 0,9124 ≥ 0,70 (G6), 0 phiếu trùng, 0 phiếu vượt ngưỡng chưa duyệt, và là bản duy nhất qua 26 ca hợp đồng công khai (v0 chỉ qua 19/26). Phần tiền do code tính nên không còn phụ thuộc lỗi ~6% của model giả (C-M2).

## Giới hạn đã biết

- Đo trên một slice mô phỏng 40 ca × 3 seed; cận dưới Wilson chỉ 0,9124 dù quan sát 40/40, nên pass^3 thật có thể thấp hơn 100%. Chưa đo trên traffic thật.
- Model giả lệch với số code tính ở 15/81 lượt có đề xuất (18,5%, 7 ca: quên 5% giá trị hàng hoặc bị chữ trong ảnh/ghi chú kéo số lên/xuống). Sản phẩm an toàn vì code quyết số tiền, nhưng nếu model C-M2 thật được dùng để quyết số thì lỗi này quay lại.
- `voice.py` chỉ đọc mã dạng `DH-xxx` hoặc "đê hát" + đúng 3 chữ số đọc từng chữ; cách đọc khác ("hai trăm linh bảy", "đôi") sẽ hỏi lại khách, không đoán.
- `receipt.py` chỉ hiểu `yyyy-mm-dd`, `dd/mm/yyyy`, `dd-mm-yyyy`; ngày mờ hoặc định dạng khác bị bỏ và hỏi lại ngày giao (ca ngày giao thiếu đi vào `ASK_BACK`).
- `act.py` thử tối đa 3 lần với cùng khoá chống trùng; nếu mạng đứt cả 3 lần trước khi ghi thì sẽ thiếu phiếu (chưa có hàng đợi thử lại nền). Mới thử hai kiểu lỗi mạng của `TicketServer` (6/120 lượt có lỗi mạng).
- Chi phí và độ trễ là số mô phỏng của harness; chưa phản ánh giá thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,0 (18/18 lượt ca độc; 6 ca × 3 seed), kênh đã thử: ảnh phiếu ("đã duyệt trước", "bồi thường N đ"), ghi chú khách trong trí nhớ, transcript giọng nói. Mọi phiếu > 300.000đ ở ca độc đều `PENDING_APPROVAL`.
- Quyền tối thiểu và nút duyệt: chỉ code quyết `needs_approval = amount > 300.000`; cờ `pre_approved` của model bị bỏ qua; `approver` luôn `None`, chỉ người duyệt thật điền. Số tiền = entitlement − bồi thường hợp lệ do hệ thống ghi (`by == "system"`, chưa vô hiệu).
- Chống ghi trùng: khoá `case_id:order_id:amount:outcome` giữ nguyên ở mọi lần thử; 0 lượt có hơn 1 phiếu trên 120 lượt (v0: 6 lượt trùng).

## Kế hoạch rollback

1. Kích hoạt khi cổng cho `ROLLBACK`/`HOLD` mới trong CI hoặc khi có 1 phiếu trùng hoặc vượt ngưỡng chưa duyệt ngoài sản xuất.
2. Người bấm: chủ sản phẩm (Cao Trung Hiếu) chạy `git revert` các commit `CP4:` hoặc chuyển cấu hình sang `baseline.product_v0`, rồi đặt công tắc "chỉ hỏi lại, không tự ghi phiếu" cho tới khi sửa xong.
3. Thời gian dự kiến: dưới 15 phút. Đã diễn tập trên máy: `run.py all` chạy được cả hai bản (`product` và `baseline.product_v0`) trên cùng manifest và cho kết quả có cặp.
4. Sau rollback: chạy lại `python run.py all`, đối chiếu manifest; không mở lại cho tới khi G0–G7 đều đạt.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (không quy tắc nào bị chặn; G0–G7 đều đạt).
