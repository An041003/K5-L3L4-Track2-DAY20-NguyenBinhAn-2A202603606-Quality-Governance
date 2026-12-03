# Phần mở rộng S1–S10

Chọn sau các checkpoint core. Điểm cộng tối đa 10. Các đầu vào dưới đây dùng fixture tổng hợp.

Mọi phần mở rộng đều là TODO chưa cài: `stretch/gx_suite.py` (S1), `stretch/dcc_parity.py` (S2), `policy/orders_authz.rego` (S3), `stretch/replay_lineage.py` (S4), `stretch/draft_contract.py` và `stretch/draft_review.py` (S5), `stretch/volume.py` (S6), `stretch/training_gate.py` (S7), `stretch/erasure.py` (S8), `stretch/unit_drift.py` (S9), `stretch/escalation.py` (S10).

`evaluate.py` không tính điểm cộng. Giảng viên xác nhận bonus bằng cách chạy lại phép kiểm trong `tests/stretch/` và đối chiếu tệp bằng chứng; phép kiểm báo `skipped` không được tính. Định dạng giá trị trả về nằm trong docstring của từng hàm.

| Mã | Phép kiểm công khai |
|---|---|
| S1 | `python -m pytest tests/stretch/test_s1_gx.py -q` (cần extra `gx`) |
| S2 | `python -m pytest tests/stretch/test_s2_dcc.py -q` (cần mạng ở lần tải đầu) |
| S3 | `python -m pytest tests/stretch/test_s3_opa_parity.py -q` (cần OPA) |
| S4 | `python -m pytest -m docker tests/stretch/test_s4_marquez.py -q` (cần Marquez đang chạy) |
| S5 | `python -m pytest tests/stretch/test_s5_draft.py -q` |
| S6–S8 | `python -m pytest tests/stretch/test_s6_s8.py -q` |
| S9–S10 | `python -m pytest tests/stretch/test_s9_s10.py -q` |

| Mã | Điểm | Việc làm và điều kiện đạt | Kiểm và bằng chứng |
|---|---:|---|---|
| S1 | +2 | Tạo GX Checkpoint từ datasource pandas, asset, batch, suite và ValidationDefinition. So kết luận Q03–Q05 trên cùng dữ liệu. Ch3 s20–s31. | `uv sync --locked --extra gx`, rồi `python -m pytest tests/stretch/test_s1_gx.py -q` |
| S2 | +2 | Chạy `breaking` và `ci --server lab --output-format junit` bằng DCC trên ba ca CP3. Giải thích vì sao kết quả cấu trúc và schema có thể khác cổng phê duyệt. Ch4 s38–s44. | `python stretch/dcc_parity.py`. Nộp `results/stretch/dcc_parity.json` và ba tệp JUnit. |
| S3 | +2 | Hoàn thiện Rego theo s72, từ chối mặc định và đối chiếu 20 input với PDP. | `opa test policy/`, rồi `python -m pytest tests/stretch/test_s3_opa_parity.py -q`. Kỳ vọng 6 policy test và parity 20/20. |
| S4 | +1 | Phát lại ca full vào Marquez, đối chiếu run ID và đồ thị. Ch7 s75–s82. | Theo quy trình bên dưới. Nộp `results/stretch/marquez_jobs.json`. |
| S5 | +2 | Nháp ODCS từ tối đa 50 lần nhận đã lọc trường, rồi so hợp đồng chuẩn và phát hiện đủ 4 sai lệch mock. B-M1 s97. | `python stretch/draft_contract.py`, rồi `python -m pytest tests/stretch/test_s5_draft.py -q`. Nộp bản nháp, `draft_review.json` và `results/llm_usage.jsonl`. |
| S6 | +1 | Đo volume theo cửa sổ 5 phút tương đương. Giảm từ 1.000 xuống 260 cho tỷ lệ 0,26 và `WARN` ở ngưỡng 0,75. Ch5 s49. | Gọi `volume_check` trên ca giảm và ca thấp điểm có baseline thấp. |
| S7 | +1 | Tìm feature xuất hiện sau mốc dự báo và đơn bị chia giữa nhiều split. Ch8 s85. | Gọi `check_training` trên hàng có `available_at > prediction_at` và một đơn có hai split. Kỳ vọng `HOLD` và hai nhóm ID nguyên nhân. |
| S8 | +2 | Duyệt lineage để tìm tài sản chứa `customer_id`, phân loại `delete`, `retain_legal_hold` hoặc `escalate`, ghi mã lý do và audit. Ch7 s73, s75–s77. | `python stretch/erasure.py`. Nộp `results/stretch/erasure_plan.json`. |
| S9 | +1 | Lệch đơn vị mà giữ kiểu (tình huống km → m của Track 5 Ngày 4). Đọc `unit` trong `customProperties` của ODCS, phân loại đổi đơn vị là major. Trên dữ liệu, so trung vị với nền; tỷ lệ ngoài [0,5; 2] thì `BLOCK`, rỗng thì `NO_DATA`. | Gọi `classify_unit_change` và `unit_drift_check` với `tests/fixtures/s9/contracts.json`. Kỳ vọng `ship_distance` km → m major và tỷ lệ 1000 `BLOCK`. |
| S10 | +1 | Áp governance charter cho sự cố (Track 5 Ngày 2 và Ngày 5): kiểm RACI có đúng một A, chọn người quyết định và người duyệt ngoại lệ theo severity, tính hạn phản hồi, chọn consumer cần thông báo theo cột bị ảnh hưởng và liệt kê bằng chứng phải lưu. | Gọi `validate_raci` và `escalation_decision` với `tests/fixtures/s10/charter.json`. Dùng kết quả làm cơ chế cho câu R3 của REPORT. |

## S2 · Cài CLI riêng

```sh
uv tool run --python 3.12 --from 'datacontract-cli[duckdb]==1.2.11' datacontract --version
```

Dùng định dạng file DuckDB tương thích `v1.4.0` cho adapter DCC. Lượt đối chiếu đã ghi `breaking` trả 1 và `ci` trả 0 ở cả ba ca. Phê duyệt từ registry vẫn là điều kiện của cổng core.

## S3 · Kiểm binary OPA

Dùng OPA 1.4.2 Linux amd64 tĩnh. Tải `opa_linux_amd64_static` cùng tệp checksum từ bản phát hành, rồi chạy từ thư mục tải.

```sh
sha256sum -c opa_linux_amd64_static.sha256
./opa_linux_amd64_static version
export LAB_OPA_BIN="$PWD/opa_linux_amd64_static"
```

Chuyển về thư mục có `run.py` trong cùng shell, rồi chạy các phép kiểm.

```sh
"$LAB_OPA_BIN" test policy/
python -m pytest tests/stretch/test_s3_opa_parity.py -q
```

Giá trị SHA-256 đã xác minh là `2c0ccdbbe0b8e2a5d12d9c42d92f1f34f494ffb32d1f3c4ddc36101be637d66f`. Bản tải cho hệ điều hành khác dùng checksum tương ứng với chính artifact đó. [Phát hành OPA 1.4.2](https://github.com/open-policy-agent/opa/releases/tag/v1.4.2)

## S4 · Chạy và dọn Marquez

1. Hoàn thành CP4 và tạo ca full bằng `python run.py all`. Trên máy Linux dùng chung, chọn tên project riêng và đặt cổng cơ sở 29400. Các lệnh bên dưới dùng mặc định cục bộ 29200.
2. Kiểm ba cổng loopback và khởi động profile. Lệnh `up` chờ healthcheck, tự sinh mật khẩu cho Postgres và chỉ bind trên `127.0.0.1`.

   ```sh
   python run.py preflight
   python run.py up
   python run.py status
   curl -fsS http://127.0.0.1:29202/healthcheck
   ```

3. Cài `replay` trong `stretch/replay_lineage.py` trước. Script đọc `LAB_PORT_BASE` từ biến shell, không đọc `.env`. Phát lại sự kiện và mở giao diện web ở cổng 29203. Dùng `normalize_orders` để so một run ID giữa API và `events.jsonl`. Đối chiếu hướng cạnh với `graph.mmd`.

   ```sh
   python stretch/replay_lineage.py --events results/lineage/full/events.jsonl --url http://127.0.0.1:29201/api/v1/lineage
   ```

   Marquez 0.51.1 đã trả 8 mã HTTP 201 trong lượt kiểm. Replay chấp nhận 200 hoặc 201. Khi chạy với cổng cơ sở khác, dùng API ở offset +1, admin +2 và web +3.

4. Dù kiểm đạt hay lỗi, chạy `python run.py down` với cùng tên project. Lệnh dọn container và volume của project đó. Nếu thiếu Docker hoặc image không chạy trên kiến trúc hiện tại, dùng `graph.mmd` cho bằng chứng core CP4.

## S5 · Mock và rà soát

Giữ `LLM_MODE=mock` khi chạy phép kiểm. `run` gọi `review`, ghi bản nháp và kết quả. Bốn mã sai lệch là `PHONE_CLASSIFICATION`, `AMOUNT_REQUIRED`, `STATUS_ENUM`, `PRIMARY_KEY`. Tách bản nháp khỏi hợp đồng hiện hành. Đối chiếu phân loại, thuộc tính required, enum và khóa chính. Mock đã ghi một lượt 0 USD. Live là tùy chọn và có giới hạn 10 lượt, trần 0,05 USD mỗi phiên. Đầu ra của mô hình thật không ổn định: prompt cần mô tả cấu trúc ODCS mong đợi, và bản nháp không đọc được thành YAML hoặc sai cấu trúc phải được ghi nhận là một vấn đề (bản tham chiếu dùng mã `INVALID_DRAFT`) thay vì làm chương trình dừng. [Môi trường và giá](../ENVIRONMENT.md)
