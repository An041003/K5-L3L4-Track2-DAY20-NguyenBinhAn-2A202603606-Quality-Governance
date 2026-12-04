# Phản tư kỹ thuật

| Nội dung | Ghi nhận |
|---|---|
| Một quyết định kỹ thuật đã đổi sau phép kiểm. Ghi tên phép kiểm và thay đổi. | Trong lượt tích hợp gói core, chưa thay đổi implementation sau phép kiểm: 88 test core pass ngay và evaluator công khai đạt 85/85. Các test `test_conflict_quarantines_whole_group`, `test_hold_keeps_previous_pointer` và `test_deny_makes_no_sql_call` xác nhận hành vi hiện có; chưa có bằng chứng về một thay đổi sau test để ghi nhận. |
| Một giới hạn còn lại và tình huống ảnh hưởng đến kết quả. | Regex chỉ nhận EMAIL, PHONE và NATIONAL_ID theo định dạng của lab; 0 FP/FN trên bộ public không chứng minh nhận diện đầy đủ họ tên, địa chỉ hoặc PII có định dạng khác trong dữ liệu thật. Gateway và audit được mô phỏng cục bộ; bảo vệ file dữ liệu và quyền lưu trữ cần cơ chế triển khai riêng. |
| Mức dùng AI theo RULES, công cụ và phần đã dùng nếu có, cùng cách tự kiểm. | Có dùng ChatGPT/Codex: gói cung cấp khai báo ChatGPT hỗ trợ sinh mã CP1–CP5; Codex tích hợp nguyên trạng 9 file. Kiểm chứng thực thi: preflight OK, 88 test core pass, `run.py all` đạt, `evaluate.py` đạt D công khai 85/85 và 157/157 file frozen khớp. |
