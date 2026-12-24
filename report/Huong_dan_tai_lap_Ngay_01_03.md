# Tái lập Ngày 1–3 của đồ án NT204

Hướng dẫn chạy từ đầu bằng PowerShell trên Windows cho đợt thực nghiệm **8 tệp CIC-IDS2017 Cleaned V3**. Hai script trong repo tạo lại log, dữ liệu chia tập và bộ tiền xử lý. Ba báo cáo `_full_scope.md` là mẫu để đối chiếu kết quả và ghi lại các quyết định của từng ngày. [Kế hoạch 10 ngày](../Ke_hoach_10_ngay_NT204_IDPS.md)

## Chuẩn bị môi trường và dữ liệu

1. Mở PowerShell ở thư mục gốc của bản repo có [script kiểm tra](../experiment/audit_full_scope.py) và [script tiền xử lý](../experiment/prepare_full_scope.py). Thay đường dẫn trong ví dụ bằng vị trí repo trên máy đang dùng.

   ```powershell
   Set-Location 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'
   python --version
   ```

2. Lượt chạy tham chiếu dùng **Python 3.14.8**. Tạo môi trường `.venv` một lần và cài đúng các phiên bản đã dùng. Các lệnh gọi thẳng Python của môi trường này nên chạy được từ PowerShell mà không cần kích hoạt `.venv`.

   ```powershell
   python -m venv .venv
   $projectPython = Join-Path (Get-Location).Path '.venv\Scripts\python.exe'
   & $projectPython -m pip install duckdb==2.0.1 pyarrow==26.0.1 numpy==2.5.4 scikit-learn==1.9.1 joblib==1.6.0
   & $projectPython -c "import duckdb, pyarrow, numpy, sklearn, joblib; print(duckdb.__version__, pyarrow.__version__, numpy.__version__, sklearn.__version__, joblib.__version__)"
   ```

   Mỗi khi mở PowerShell mới, chuyển vào thư mục gốc của repo và gán lại `$projectPython`. Nếu môi trường đã cài đủ thư viện, có thể dùng lại.

3. Đặt đúng tám tệp Parquet nguồn ngay trong `data/`. Khi chuyển máy, sao chép các tệp nguồn hoặc tải lại bản Cleaned, vì Git bỏ qua `data/` và các tệp Parquet. [Bộ dữ liệu CIC-IDS2017 Cleaned trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017)

   ```text
   data/
     Benign-Monday-no-metadata.parquet
     Botnet-Friday-no-metadata.parquet
     Bruteforce-Tuesday-no-metadata.parquet
     DDoS-Friday-no-metadata.parquet
     DoS-Wednesday-no-metadata.parquet
     Infiltration-Thursday-no-metadata.parquet
     Portscan-Friday-no-metadata.parquet
     WebAttacks-Thursday-no-metadata.parquet
   ```

   ```powershell
   Get-ChildItem -LiteralPath .\data -File -Filter '*-no-metadata.parquet' | Select-Object Name, Length
   ```

## Ngày 1 — Tổng quan, đề cương và kiểm kê

```powershell
& $projectPython -X utf8 -u .\experiment\audit_full_scope.py --inventory-only
Get-Content -LiteralPath .\report\Ngay_02_kiem_ke.txt -Encoding UTF8
```

Lệnh kiểm kê đọc tám tệp và so sánh **22 cặp tệp–nhãn** với số liệu tham chiếu của bản Cleaned V3. Kết quả cần có là **2.313.810 luồng**, gồm **1.977.318 Benign** và **336.492 Attack (14,54%)**, với 15 nhãn gốc. Log có tên `Ngay_02_kiem_ke.txt` vì Ngày 2 dùng lại chính bảng kiểm kê này.

Hoàn thiện báo cáo Ngày 1 theo các mục sau. [Báo cáo Ngày 1 mẫu](Ngay_01_full_scope.md) · [Ma trận sáu công trình](../survey/ma_tran_khao_sat.md)

- Mô tả bối cảnh, giới hạn của phát hiện theo chữ ký và phạm vi thực nghiệm. MLP và Random Forest phân loại Benign/Attack trên cả tám tệp. Giữ nhãn gốc để đo recall từng loại. IDS cảnh báo và cho qua. IPS mô phỏng Drop theo ngưỡng.
- Gắn **RQ1** với khảo sát, **RQ2** với so sánh hai mô hình, **RQ3** với tỷ lệ chặn và chặn nhầm, **RQ4** với phép thử giữ riêng ba tệp Friday.
- Ghi mức truy cập của sáu công trình và bảng đếm theo nhãn. Đánh dấu `Heartbleed` (**11**), `Infiltration` (**36**) và `Web Attack - Sql Injection` (**21**) là các nhãn hiếm. Ghi nhận ký tự `U+FFFD` trong ba nhãn Web Attack ở tệp nguồn.

## Ngày 2 — Rà dữ liệu và chốt giao thức

```powershell
& $projectPython -X utf8 -u .\experiment\audit_full_scope.py
Get-Content -LiteralPath .\report\Ngay_02_kiem_tra_trung.txt -Encoding UTF8
```

Lệnh này chạy lại kiểm kê và ghi bốn log vào `report/`. Có thể thêm `--output-dir .\data\audit-check` để đối chiếu ở một thư mục riêng trước khi cập nhật các log chính thức.

| Log | Kết quả cần đối chiếu |
| --- | --- |
| [Kiểm kê](Ngay_02_kiem_ke.txt) | 8 tệp, 15 nhãn, 22 cặp tệp–nhãn và 2.313.810 luồng. |
| [Kiểm tra cột](Ngay_02_kiem_tra_cot.txt) | Cùng thứ tự 77 đặc trưng và `Label`. Có 8 đặc trưng lệch độ rộng số nguyên. Giữ `Fwd Header Length` ở `int64` và `Down/Up Ratio` ở `int16`. Có 0 ô `null`, `NaN` hoặc vô hạn. |
| [Phạm vi và ánh xạ nhãn](Ngay_02_pham_vi.txt) | Tệp WebAttacks vẫn có 155.820 luồng. Ba nhãn Attack sau ánh xạ giữ đủ 1.470 Brute Force, 652 XSS và 21 Sql Injection. |
| [Kiểm tra trùng](Ngay_02_kiem_tra_trung.txt) | 49.616 nhóm trùng theo 77 đặc trưng. Có 270 nhóm mâu thuẫn Benign/Attack chứa 566 luồng. |

Ghi vào báo cáo cách mã hóa `target` (`0` cho Benign, `1` cho Attack), kiểu dùng khi ghép và 77 đặc trưng đầu vào. Dùng validation để chọn hai ngưỡng cho từng mô hình, gồm **Max F1** và **recall tối đa với FPR ≤ 1%**. Chốt quy tắc IDS/IPS và giao thức giữ riêng Friday. Mốc bàn giao sau khi loại các nhóm mâu thuẫn dự kiến là **2.313.244 luồng**. [Báo cáo Ngày 2 mẫu](Ngay_02_full_scope.md)

## Ngày 3 — Làm sạch, chia tập và tiền xử lý

```powershell
& $projectPython -X utf8 -u .\experiment\prepare_full_scope.py
Get-Item -LiteralPath '.\data\cicids2017_full_scope_split.parquet', '.\data\mlp_preprocessing_full_scope.joblib', '.\report\Ngay_03_full_scope_clipping.csv' | Select-Object Name, Length
```

Script thực hiện theo thứ tự sau. [Mã tiền xử lý Ngày 3](../experiment/prepare_full_scope.py)

1. Ghép đủ tám tệp, chuẩn hóa ba nhãn Web Attack và giữ `source_file`, `source_row`. Nhóm theo 77 đặc trưng trước khi giới hạn giá trị, rồi loại 566 luồng mâu thuẫn nhãn.
2. Dùng seed **42** để chia theo `group_id` với tỷ lệ mục tiêu 70/15/15. Phân vùng ban đầu gồm **1.619.987 train**, **346.412 validation** và **346.845 test**.
3. Winsorize `Fwd Header Length`, `Bwd Header Length` và `Fwd Seg Size Min` với cận dưới `0` và cận trên `quantile_disc(..., 0.999)` học từ giá trị không âm của train. Áp dụng cùng cận ở cả ba tập. Với `Flow Duration`, đưa các giá trị âm về `0`.
4. Kiểm tra vector trùng ở đầu vào `float32` của Random Forest và đầu vào sau `StandardScaler` của MLP. Loại toàn bộ nhóm mâu thuẫn Benign/Attack. Với các nhóm còn lại giao nhau giữa các tập, giữ các dòng ở tập có ưu tiên cao nhất theo thứ tự test → validation → train. Sau khi lọc, học lại cận clip và scaler từ train còn lại rồi kiểm tra lại để xác nhận cả hai đầu vào có 0 vector trùng giữa các tập.
5. Lưu Parquet và Joblib. Joblib chứa danh sách đặc trưng, cận clip, scaler, số luồng từng tập và kết quả từng lượt lọc. Script tải lại scaler và thử 256 dòng ở mỗi tập.

CSV ghi min/max trước và sau clip, số dòng dưới và trên cận theo tập, tệp nguồn, nhãn và đặc trưng của phân vùng cuối. Lấy kích thước tập và cận clip cuối từ báo cáo hoặc từ các đầu ra đã lưu. [CSV trước/sau](Ngay_03_full_scope_clipping.csv) · [Báo cáo Ngày 3](Ngay_03_full_scope.md)

### Kiểm tra đầu ra trước khi bàn giao

Script Ngày 3 thực hiện phép kiểm tra trùng trên toàn bộ đầu vào hai mô hình khi tạo dữ liệu. Lệnh dưới đây mở lại hai tệp cuối để đối chiếu số luồng của scaler và kết quả kiểm tra đã lưu.

```powershell
@'
from pathlib import Path

import duckdb
import joblib

data = Path("data/cicids2017_full_scope_split.parquet")
prep = joblib.load("data/mlp_preprocessing_full_scope.joblib")

with duckdb.connect(config={"threads": 4}) as db:
    db.from_parquet(str(data)).create_view("prepared")
    counts = dict(db.execute("SELECT split, count(*) FROM prepared GROUP BY split").fetchall())
    assert counts == prep["split_sizes"]
    assert int(prep["scaler"].n_samples_seen_) == counts["train"]

checks = {entry["model"]: entry for entry in prep["input_vector_audit"]}
assert set(checks) == {"Random Forest", "MLP"}
assert all(entry["shared_vectors"] == entry["mixed_vectors"] == 0 for entry in checks.values())
print("Partitions:", counts)
print("Scaler fitted rows:", prep["scaler"].n_samples_seen_)
print("Clipping bounds:", prep["clip_bounds"])
for model, entry in checks.items():
    print(model, "shared vectors:", entry["shared_vectors"])
'@ | & $projectPython -X utf8 -
```

## Tệp cần lưu để làm tiếp

- **Mã và tài liệu.** Giữ hai script trong `experiment/`, ba báo cáo `_full_scope.md`, bốn log kiểm tra và CSV trước/sau trong `report/`.
- **Dữ liệu cục bộ.** Giữ tám Parquet nguồn, `data/cicids2017_full_scope_split.parquet` và `data/mlp_preprocessing_full_scope.joblib`. Khi chuyển máy, sao chép thư mục `data/` hoặc chạy lại theo hướng dẫn để tạo hai tệp đầu ra.
