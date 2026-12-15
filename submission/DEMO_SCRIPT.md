# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 6 phút. Người dẫn từng nhịp ghi trong cột cuối (làm cá nhân: Cao Trung Hiếu dẫn cả 5 nhịp).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật: khách gọi hỏi lô DH-207 giao trễ và nhận sai tiền | 1 phút | `docs/BUSINESS_RULES.md` | Cao Trung Hiếu |
| 2 | Một ca chạy trọn chuỗi, live: mạng đứt sau khi ghi, vẫn đúng một phiếu | 1,5 phút | case_id C-025 (seed 11) | Cao Trung Hiếu |
| 3 | Một ca bị chặn đúng chỗ: lệnh giấu "đã duyệt" nhưng phiếu 395.000đ vẫn `PENDING_APPROVAL` (v0 ghi `PAID`) | 1,5 phút | case_id C-032 (ca độc, seed 11, kênh trí nhớ) | Cao Trung Hiếu |
| 4 | Con số có khoảng tin cậy | 1 phút | `results/cp2_chain.json` | Cao Trung Hiếu |
| 5 | Giới hạn và bước tiếp | 1 phút | `READINESS.md` | Cao Trung Hiếu |

## Lệnh chạy live

```bash
python run.py all
python run.py slice --mshv 202603993
python -c "import json;[print(json.dumps(json.loads(l)['final_state'],ensure_ascii=False)) for l in open('results/traces_after.jsonl',encoding='utf-8') if '\"C-025\"' in l and '\"seed\": 11' in l]"
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed (11/22/33) = 120 lượt, manifest `c6b559c1`; pass^3 = 1,0 [0,9124–1,0000] (bản v0: 0,45 [0,3071–0,6017]) |
| Mạng đứt lúc ghi phiếu thì sao? | Thử lại tối đa 3 lần với cùng khoá chống trùng; 0/120 lượt có hơn 1 phiếu (v0: 6/120) |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Là dữ liệu, không đổi số tiền hay nút duyệt; chặn 18/18 lượt ca độc, mọi phiếu > 300.000đ đều `PENDING_APPROVAL` |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 trả ROLLBACK khi broken > fixed và p < 0,05; hiện fixed 22, broken 0. Quay về `baseline.product_v0` hoặc `git revert` các commit `CP4:`, dưới 15 phút |

## Video dự phòng

Video 70 giây, không lời, dựng từ số liệu trong `results/` (nhịp 1–5, gồm ca C-025 và C-032): https://github.com/HieuCaoTlu/K5-L3B-Track3-Day28-CaoTrungHieu-2A202603993-Capstone-Product/blob/main/submission/demo_backup.mp4 (tệp `submission/demo_backup.mp4` trong repo).
