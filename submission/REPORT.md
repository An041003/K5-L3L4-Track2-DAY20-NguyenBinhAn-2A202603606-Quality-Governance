# Báo cáo công bố orders

Trả lời năm câu R7 bằng kết quả của chính lần chạy đã nộp. Mỗi câu 3–6 câu văn, toàn báo cáo tối đa 2 trang. Nêu số đo hoặc ID, đường dẫn và cơ chế tạo kết quả.

Giữ các tiêu đề và viết câu trả lời ngay dưới dòng nguồn số liệu.

## R1 · Chất lượng và đối soát

Trên dữ liệu tích hợp, từng chiều có bao nhiêu đơn vị lỗi và action nào được áp dụng? Rule nào dùng `WARN` thay cho `HOLD`, và điều gì xảy ra nếu đổi mức? Vì sao Gold so theo nhóm? Dẫn chênh lệch O-1042.

Nguồn số liệu: `results/quality.json` (khóa `integration`), `results/integration.json`, `results/gate.json` (`hold.order_diffs`).

Q01–Q06 có lần lượt 32/4.054 lỗi → HOLD, 8/2.000 → HOLD, 9/4.252 → QUARANTINE, 27/4.252 → QUARANTINE, 162/4.090 → WARN và 60/4.252 → PASS; lượt recovery sau xử lý lỗi còn 1.992 dòng Silver và Gold được PUBLISH. Q05 dùng WARN cho trùng khóa; Q06 dùng WARN khi không đạt ngưỡng 95%, nhưng lượt này đạt 98,59% nên PASS, đồng thời vẫn phát thông báo có sự kiện trễ. Đổi WARN thành HOLD sẽ chặn cả replay xử lý được bằng dedup hoặc độ trễ còn chấp nhận được, làm giảm khả năng công bố. Gold đối soát theo `(cutoff_utc, order_date_utc, region, currency)` để sai lệch giữa các nhóm không bù trừ nhau; `hold.order_diffs` ghi O-1042 có Silver 240.000 VND, candidate 480.000 VND nên HOLD và giữ `gold-prev`.

## R2 · Nguồn đối chứng

Chỉ ra một đơn cụ thể bị Q01 bắt nhưng qua Q04. Vì sao validity chưa đủ để bảo đảm accuracy và hệ thật cần nguồn đối chứng gì?

Nguồn số liệu: `results/quarantine.jsonl` (dòng `rule_id` = `Q01`), `data/integration/order_events.jsonl` (đọc dòng theo `raw_ref`), `data/integration/payments_ledger.csv`.

Dòng 73 của `results/quarantine.jsonl` ghi Q01 cho `orders:0:816`, tham chiếu `order_events.jsonl#L817`, tương ứng `O-00141`, `source_seq = 2`. Amount 261.500 VND là số nguyên không âm và status `paid` hợp lệ nên qua Q04, nhưng dòng 291 của ledger ghi cùng khóa 261.000 VND, lệch 500 VND. Validity chỉ kiểm kiểu và miền; accuracy cần đối chứng độc lập, trong hệ thật là sổ giao dịch thanh toán đã đối soát với cùng khóa nghiệp vụ, mốc thời gian và đơn vị tiền tệ.

## R3 · Hợp đồng và RACI

Giải thích ba kết quả bằng reason trong JUnit. Đề xuất version, thời gian giữ song song hai cột và người duyệt khi đổi `status` sang `order_status`. Ghi một dòng RACI từ ownership, có đúng một A. Nếu làm S2, đối chiếu với datacontract-cli.

Nguồn số liệu: `results/ci/results.xml`, `results/ci/summary.json`, `contracts/ownership.yaml`.

JUnit ghi 1.5.0 BLOCK với `BREAKING_REQUIRES_MAJOR`, 2.0.0 chưa duyệt BLOCK với `MISSING_CONSUMER_APPROVAL`, còn 2.0.0 đủ điều kiện PASS với `MIGRATION_VERIFIED`; hai failure là hai ca chặn có chủ đích. Đổi tên gồm REMOVE và ADD cột bắt buộc nên chọn major 2.0.0, cần phê duyệt từ `revenue_dashboard`, `cancel_training_set`, `orders_agent` trong registry base, gắn đúng phiên bản và SHA-256 candidate. RACI theo ownership: `orders_owner = A; orders_steward = R; platform_custodian = R; privacy_officer = C`, có đúng một A. S2 chưa thực hiện nên không có kết quả datacontract-cli.

Đề xuất giữ song song `status` và `order_status` ít nhất 7 ngày, dựa trên giả định một chu kỳ chuyển đổi theo tuần trong lab, chưa phải SLA đã đo. Chỉ bỏ cột cũ khi cả ba consumer đã migration, kiểm thử đạt và phê duyệt, có `orders_owner` chịu trách nhiệm cuối cùng; nếu chưa đủ điều kiện thì kéo dài thời gian giữ.

## R4 · Lineage và độ phủ

Nêu run ID thật của `normalize_orders` và đường tới `serving.orders_agent/order_status`. Coverage 2/3 cho phép kết luận gì về view và cần sự kiện nào để xác nhận?

Nguồn số liệu: `results/lineage/deck/events.jsonl`, `results/lineage/deck/impact.json`, `results/lineage/full/impact.json`.

Run ID của `normalize_orders` trong deck là `7924f02e-8cad-5692-bb04-7b3993fccb16`, có cặp START/COMPLETE. Đường cột là `source.orders/status → bronze.order_events/after.status → silver.orders/status → serving.orders_agent/order_status`; `publish_gold` không nằm trên đường tới view này. Coverage 2/3 thiếu cạnh source → Bronze nên từ source chỉ kết luận POSSIBLE_IMPACT, trong khi từ Bronze đến view đã CONFIRMED_IMPACT. Cần run `ingest_orders` có START/COMPLETE hợp lệ và facet ánh xạ cột ở COMPLETE để xác nhận cạnh thiếu; ca full ghi đủ 3/3 và CONFIRMED_IMPACT từ source.

## R5 · Quyền đọc và lưu giữ

Đối chiếu một allow và một deny theo request ID. Nêu một ca detector báo nhầm hoặc bỏ sót, hoặc ghi rõ kết quả quan sát nếu không có lỗi. Nhãn hợp đồng bảo vệ gì khi detector bỏ sót? Dựa trên Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP, trường nào cần bảo vệ, view đáp ứng đến đâu và đề xuất giữ quarantine bao lâu? Dẫn điều khoản theo [LEGAL_NOTES](../docs/LEGAL_NOTES.md).

Nguồn số liệu: `results/audit.jsonl`, `results/access.json`, `results/pii.json` (`errors`), `docs/LEGAL_NOTES.md`.

`req-01` của `agent_north` đọc NORTH được `ALLOW_REGION`, trả một dòng đã che với một lượt SQL; `req-03` yêu cầu SOUTH bị `REGION_DENIED`, trả rỗng với 0 lượt SQL. Bộ public có 78 TP, 0 FP, 0 FN, precision/recall đều 1,0 và `errors = []`; nhãn theo ý nghĩa cột vẫn hạn chế công bố khi regex bỏ sót định dạng mới. Họ tên, email, điện thoại, số định danh và mã liên kết cá nhân cần bảo vệ theo Luật 91/2025/QH15 Điều 2 khoản 1, 11 và Nghị định 356/2025/NĐ-CP Điều 3 khoản 1, 7, 11; view giảm cột, lọc vùng và che giá trị nhưng chưa bảo đảm khử nhận dạng. Luật Điều 3 khoản 2–4, Điều 14 khoản 1 điểm b và khoản 3 yêu cầu giới hạn mục đích, thời gian lưu phù hợp và xóa an toàn; Nghị định Điều 9 khoản 2 điểm b–c yêu cầu chính sách lưu/xóa phù hợp khi xử lý dữ liệu lớn, theo [LEGAL_NOTES](../docs/LEGAL_NOTES.md) và [Công báo Luật](https://congbao.cdnchinhphu.vn/CongBaoCP/VanBan/2025/6/45578/57730-1-2025971-97291-2025-qh15.pdf), [Công báo Nghị định](https://congbaocdn.chinhphu.vn/180507251028987904/2026/1/17/356signed-1768638052103952849513.pdf).

Đề xuất giữ quarantine tối đa 30 ngày phục vụ điều tra, đối soát và replay trong lab, là trần vận hành đề xuất thay vì thời hạn bắt buộc theo luật. Xóa sớm khi hoàn thành mục đích; ngoại lệ legal hold hoặc lưu giữ bắt buộc cần ghi căn cứ, lý do và người có thẩm quyền phê duyệt.
