# Day 20 · B-M1 · Công bố bảng orders có kiểm soát

Nhóm nền tảng của một nhà phân phối thiết bị văn phòng có kênh bán trực tuyến cần công bố bảng `orders` cho dashboard, tập huấn luyện và agent hỗ trợ khách hàng. Đơn O-1042 được nhận lại ở cùng offset và bị cộng thành 480.000 VND. Cùng lúc, producer đề nghị đổi cột `status` mà các consumer đang đọc.

![Sơ đồ các checkpoint công bố orders](assets/lab-map.svg)

## Thời lượng và điểm

Bài cá nhân, khoảng 210 phút core theo kế hoạch (chưa đo bằng pilot), gồm 120 phút trên lớp và 90 phút sau lớp. Cài đặt và CP0 thực hiện trước buổi học. Điểm D lấy từ phép kiểm chạy lại, điểm J từ báo cáo. Bảng dưới lấy từ [rubric chính thức](RUBRIC.md).

<!-- rubric:start -->
| ID | Hạng mục | Điểm | Loại | Bằng chứng |
|---|---|---:|---|---|
| R1 | Q01–Q06 đúng đơn vị, ID và mẫu số (2 × 6). `NO_DATA`, severity và action (2). | 14 | D | `results/quality.json`, CP1 |
| R2 | Bronze (4), Silver replay (3) và xung đột (4), đối soát Gold (4), giữ con trỏ (2), công bố (1), tích hợp (2). | 20 | D | `results/gate.json`, `results/integration.json`, `results/quarantine.jsonl`, CP2 |
| R3 | Phân loại (7), minor, phê duyệt và fixture (2 × 3), JUnit và mã thoát (3), workflow dùng registry base (2). | 18 | D | `results/ci/{summary.json,results.xml}`, `.github/workflows/contracts.yml`, CP3 |
| R4 | Schema và lifecycle (3), `_ol_run_id` (1), facet version (1), `FAIL` khi hold (1), đường cột (3), độ phủ (2), hai mức tác động (2). | 13 | D | `results/lineage/{deck,full,hold}/`, CP4 |
| R5 | PII giá trị (2), span theo bậc (3), nhãn (1), PDP (4), lọc vùng (2), che dữ liệu (2), 0 SQL khi deny (1), audit (2). Trần R5 là 5 khi lộ PII thô hoặc đọc được bảng gốc. | 17 | D | `contracts/customers.odcs.yaml`, `results/{pii.json,access.json,audit.jsonl}`, CP5 |
| R6 | Tái tạo kết quả từ clone sạch, manifest frozen khớp, bản nộp sạch tệp cục bộ. | 3 | D | Lượt chạy lại `python run.py all` và `FROZEN.sha256` |
| R7 | Báo cáo 5 câu × 3 điểm. | 15 | J | `submission/REPORT.md` |
| Bonus | S1–S14 theo phần mở rộng. | +10 tối đa | D | [Bằng chứng stretch](docs/STRETCH.md) |
<!-- rubric:end -->

`final = min(100, core + bonus)` với `core = D + J`, sàn 0. Điều kiện áp trần nêu trong [quy định](RULES.md).

## Mục tiêu học tập

1. Đo sáu chiều chất lượng theo đúng đơn vị đo (grain), mẫu số và nguồn đối chứng.
2. Giữ con trỏ Gold khi ứng viên lệch đối soát ở bất kỳ nhóm nào.
3. Phân loại thay đổi ODCS và kiểm điều kiện chuyển major trong CI.
4. Truy tác động cấp cột bằng OpenLineage và báo cáo độ phủ (coverage).
5. Phân loại thông tin định danh cá nhân (PII), lọc theo vùng và kiểm quyền đọc có audit.

## Đọc theo thứ tự

1. [SETUP](SETUP.md) và [ENVIRONMENT](ENVIRONMENT.md).
2. [GUIDE](GUIDE.md) và [CHECKPOINTS](CHECKPOINTS.md) trong lúc thực hành. Mở [CONTRACTS](docs/CONTRACTS.md) và [PSEUDOCODE](PSEUDOCODE.md) khi cần tra. [ECOSYSTEM](docs/ECOSYSTEM.md) nối các phần của lab với Airflow, MLflow, Prometheus và catalog dữ liệu.
3. [RUBRIC](RUBRIC.md), [RULES](RULES.md) và [SUBMISSION](SUBMISSION.md) trước khi chốt bài.

## Chuẩn bị trước buổi học

Cài Python 3.12 và các gói theo [SETUP](SETUP.md). Core chạy cục bộ với DuckDB nhúng, chế độ mock và dữ liệu tổng hợp.

## Bắt đầu nhanh

Trong thư mục repo, chạy sau khi kích hoạt venv.

```sh
python run.py preflight
python run.py baseline
python run.py check CP1
```

Hai lệnh đầu ghi `results/preflight.json` và `results/baseline.json`. Bản khởi đầu báo TODO ở CP1 cho đến khi hoàn thành phần SQL và Python.

## Các bước

| Mốc | Việc chính | Lệnh tự kiểm |
|---|---|---|
| CP0 | Quan sát phép cộng lặp O-1042 | `python run.py baseline` |
| CP1 | Sáu phép đo và action của lô | `python run.py check CP1` |
| CP2 | Bronze, Silver và đối soát Gold | `python run.py check CP2` |
| CP3 | Ba ca tương thích trong CI | `python run.py check CP3` |
| CP4 | Truy vết (lineage) và độ phủ | `python run.py check CP4` |
| CP5 | View, chính sách và audit | `python run.py check CP5` |
| CP6 | Tái tạo bằng chứng và hoàn tất bài nộp | `python run.py submit-check` |

## Sản phẩm cần nộp

Nộp mã học viên, toàn bộ bằng chứng core sinh trong `results/`, `submission/REPORT.md` và `submission/REFLECTION.md`. Xem [danh mục tệp và quy trình](SUBMISSION.md).

## Cấu trúc repo

- `starter/`, `contracts/`, `.github/workflows/`, `policy/` và `stretch/` chứa những vị trí làm bài được chỉ định.
- `lib/`, `lab_api.py`, `schemas/`, `data/` và `tests/` cung cấp giao diện, harness, schema, dữ liệu và phép kiểm công khai.
- `results/` lưu bằng chứng do chương trình sinh. `submission/` lưu phần viết.

## Quy định

Chỉ sửa tệp trong [danh mục được phép](docs/CONTRACTS.md#tệp-học-viên-sửa). Tự kiểm tra và khai báo mức dùng AI. Xem [RULES](RULES.md).

## Nộp bài

Tạo repo private `ai20k-gd2-t2d20-<mssv>`, mời giảng viên và nộp SHA 40 ký tự trên LMS. Hạn và quy tắc nộp trễ theo [SUBMISSION](SUBMISSION.md).

## Xử lý sự cố

Tra [TROUBLESHOOTING](docs/TROUBLESHOOTING.md) theo thông báo đầu tiên. Khi một checkpoint bị chậm, dùng fixture độc lập để chuyển sang mốc tiếp theo theo [CHECKPOINTS](CHECKPOINTS.md).

## Liên kết với các ngày khác

| Hướng | Ngày | Liên kết với Day 20 |
|---|---|---|
| Nhận | Day 18 | Envelope CDC kiểu Debezium, nhận ít nhất một lần (at-least-once) và replay Kafka p0/40 ở O-1042. `source.source_seq` ánh xạ từ `source.lsn`. `ingest_id` và `ingest_ts` giữ nghĩa lần nhận. |
| Nhận | Day 19 | `lib/silver_rules.py` cấp luật `source_seq` lớn nhất thắng. Manifest ghim `delta_version` hoặc `snapshot_id` trở thành facet `version` trên input của `normalize_orders`. |
| Bàn giao | Day 28 | Ba cổng, cách ly theo `(rule_id, run_id)` và quy tắc chỉ chuyển Gold khi `PUBLISH` làm nền cho `publish_candidate`. `lib/runevent.py` và hai schema RunEvent, column lineage là nguồn cho hợp đồng OpenLineage dùng lại ở Day 28. |
| Liên quan | Day 21 | Q06 và cutoff Gold minh họa độ tươi (freshness) khi phục vụ feature hoặc vector store. |
