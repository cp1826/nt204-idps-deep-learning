# Tái lập Ngày 1–8 của đồ án NT204

Hướng dẫn chạy từ đầu bằng PowerShell trên Windows cho đợt thực nghiệm **8 tệp CIC-IDS2017 Cleaned V3**. Ngày 1–3 kiểm tra và chuẩn bị dữ liệu. Ngày 4–7 huấn luyện, khóa ngưỡng, chấm test và phát lại IDS/IPS trên phân vùng chia theo nhóm. Ngày 8 đánh giá riêng ba tệp Friday và thực hiện ablation DoS/DDoS. Dùng các báo cáo `_full_scope.md` để đối chiếu đầu ra từng mốc. [Kế hoạch 10 ngày](../Ke_hoach_10_ngay_NT204_IDPS.md)

Các lệnh ghi lại đầu ra tại các đường dẫn của từng ngày. Nếu cần giữ bộ kết quả tham chiếu để so sánh, hãy lưu một bản trước khi tái lập. Sau mỗi lệnh Python, kiểm tra kết quả hoặc thông báo thành công trước khi chạy bước tiếp theo. Với đầu ra thời gian và chỉ số làm tròn, dùng số ghi nhận của lượt chạy trên máy của bạn.

## Chuẩn bị môi trường và dữ liệu

1. Mở PowerShell ở thư mục gốc của bản repo có [script kiểm tra](../experiment/audit_full_scope.py) và [script tiền xử lý](../experiment/prepare_full_scope.py). Thay đường dẫn trong ví dụ bằng vị trí repo trên máy đang dùng.

   ```powershell
   Set-Location 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'
   python --version
   ```

2. Lượt chạy tham chiếu dùng **Python 3.14.8**. Tạo môi trường `.venv` một lần và cài các phiên bản dưới đây cho cả Ngày 1–8. Các lệnh gọi trực tiếp Python trong `.venv`.

   ```powershell
   python -m venv .venv
   $projectPython = Join-Path (Get-Location).Path '.venv\Scripts\python.exe'
   & $projectPython -m pip install duckdb==2.0.1 pyarrow==26.0.1 numpy==2.5.4 scikit-learn==1.9.1 joblib==1.6.0 pandas==3.1.2 matplotlib==3.11.2 threadpoolctl==3.8.0
   & $projectPython -c "from importlib.metadata import version; print({name: version(name) for name in ('duckdb', 'pyarrow', 'numpy', 'scikit-learn', 'joblib', 'pandas', 'matplotlib', 'threadpoolctl')})"
   ```

   Mỗi khi mở PowerShell mới, chuyển vào thư mục gốc của repo và gán lại `$projectPython`. Nếu môi trường đã cài đủ thư viện, có thể dùng lại.

3. Tạo `data/` nếu cần, rồi đặt đúng tám tệp Parquet nguồn ngay trong thư mục này. Khi chuyển máy, sao chép các tệp nguồn hoặc tải lại bản Cleaned, vì Git bỏ qua `data/` và các tệp Parquet. [Bộ dữ liệu CIC-IDS2017 Cleaned trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017)

   ```powershell
   New-Item -ItemType Directory -Path .\data -Force | Out-Null
   ```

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

Phân vùng cuối có **1.598.963 train**, **344.201 validation** và **346.831 test**. Cận trên cuối của `Fwd Header Length` là **8.544**. Đây là các đầu vào của giao thức `grouped` ở Ngày 4–7 và của ablation DoS/DDoS ở Ngày 8.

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

## Ngày 4 — Huấn luyện MLP và Random Forest

Đầu vào là `data/cicids2017_full_scope_split.parquet` và `data/mlp_preprocessing_full_scope.joblib`. Chạy kiểm tra mẫu nhỏ trước. Sau đó huấn luyện MLP rồi Random Forest 30 cây với `--protocol grouped`. Script RF kiểm tra định danh và nhãn validation bằng tệp điểm do MLP tạo. [Báo cáo Ngày 4](Ngay_04_full_scope.md)

```powershell
& $projectPython -B -X utf8 -u .\experiment\smoke_test_full_scope.py
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra mẫu Ngày 4 thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\train_mlp_full_scope.py --protocol grouped |
    Tee-Object -FilePath .\results\day4_mlp_full_scope_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện MLP thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\train_rf_full_scope.py --protocol grouped |
    Tee-Object -FilePath .\results\day4_rf_full_scope_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện Random Forest 30 cây thất bại.' }
```

Kiểm tra mẫu dùng **10.000 train** và **2.000 validation**. Lượt chính đọc **1.598.963 train** và **344.201 validation**, cùng 77 đặc trưng. Kết quả tham chiếu của MLP là epoch tốt nhất **7**, validation log loss **0,01216**. Kiểm tra đủ hai checkpoint `checkpoints/day4_mlp_full_scope.joblib`, `checkpoints/day4_rf_full_scope.joblib` và hai tệp `results/day4_*_full_scope_validation.parquet`.

### Tái lập so sánh Random Forest 30 và 60 cây

Thử cấu hình 60 cây sau khi có điểm validation của MLP. Lệnh so sánh tính các chỉ số từ điểm validation của hai cấu hình. Chốt **30 cây** làm đối chứng cho Ngày 5–8. [Ghi chú độ nhạy](Ngay_04_full_scope.md#4-ghi-chú-kiểm-tra-độ-nhạy-với-số-cây)

```powershell
& $projectPython -B -X utf8 -u .\experiment\train_rf_full_scope_60trees.py |
    Tee-Object -FilePath .\results\day4_rf_full_scope_60trees_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện Random Forest 60 cây thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\compare_rf_trees_full_scope.py
```

## Ngày 5 — Chọn và khóa ngưỡng trên validation

Dùng điểm validation của MLP và Random Forest **30 cây** ở Ngày 4. Script đối chiếu các bản ghi validation, so sánh ở ngưỡng 0,50, rồi chọn **Max F1** và ngưỡng tối đa hóa recall với **FPR ≤ 1%** cho mỗi mô hình. Giao thức `grouped` có **293.500 Benign** trên validation, nên ngân sách tương ứng là **2.935 FP**. [Báo cáo Ngày 5](Ngay_05_full_scope.md)

```powershell
& $projectPython -B -X utf8 -u .\experiment\select_thresholds_full_scope.py --protocol grouped
if ($LASTEXITCODE -ne 0) { throw 'Khóa ngưỡng Ngày 5 thất bại.' }
```

| Đầu ra | Cần kiểm tra |
| --- | --- |
| [day5_full_scope_validation_metrics.csv](../results/day5_full_scope_validation_metrics.csv) | Sáu dòng chỉ số của hai mô hình tại ba điểm vận hành. |
| [day5_full_scope_validation_recall_by_label.csv](../results/day5_full_scope_validation_recall_by_label.csv) | 84 dòng gồm số phát hiện, mẫu số và recall theo đủ 14 nhãn Attack. |
| [day5_full_scope_locked_config.json](../results/day5_full_scope_locked_config.json) | Hai checkpoint, SHA-256, bốn ngưỡng và cấu hình IDS/IPS dùng MLP tại Max F1. |

Nếu huấn luyện lại, chạy bước này để tạo JSON khớp với hai checkpoint vừa lưu. Nếu chấm lại lượt tham chiếu, dùng JSON và checkpoint của cùng lượt. Các script chấm test kiểm tra SHA-256 trước khi suy luận.

## Ngày 6 — Chấm test, đo độ trễ và trích các ca lỗi

Chấm theo JSON khóa Ngày 5. Sau khi có điểm MLP trên test, đo độ trễ và trích bốn ca FP/FN ở ngưỡng Max F1. [Báo cáo Ngày 6](Ngay_06_full_scope.md)

```powershell
& $projectPython -B -X utf8 -u .\experiment\evaluate_test_full_scope.py |
    Tee-Object -FilePath .\results\day6_full_scope_test_run.txt
if ($LASTEXITCODE -ne 0) { throw 'Chấm test Ngày 6 thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\benchmark_inference_full_scope.py
if ($LASTEXITCODE -ne 0) { throw 'Đo độ trễ Ngày 6 thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\extract_mlp_errors_full_scope.py
if ($LASTEXITCODE -ne 0) { throw 'Trích ca lỗi Ngày 6 thất bại.' }
```

- **Chấm test.** Kiểm tra **346.831 luồng** gồm 296.144 Benign và 50.687 Attack. Bảng chỉ số có bốn dòng, recall theo nhãn có 56 dòng, và tệp `results/day6_full_scope_mlp_test.parquet` có một điểm mỗi luồng. Ở ngưỡng Max F1 của lượt tham chiếu, MLP có **417 FP / 929 FN** và RF có **89 FP / 305 FN**. [Chỉ số test](../results/day6_full_scope_test_metrics.csv) · [Recall theo nhãn](../results/day6_full_scope_test_recall_by_label.csv) · [Biểu đồ PR](../results/day6_full_scope_test_pr_curve.png)
- **Độ trễ.** Mỗi mô hình dùng batch size 1, một luồng CPU, 100 lượt làm nóng và 1.000 lượt đo. p50/p95 được ghi theo mili giây mỗi lần gọi `predict_proba` trên đầu vào đã tiền xử lý. Đọc thời gian từ CSV của máy đang chạy. [CSV độ trễ](../results/day6_full_scope_inference_latency.csv)
- **Ca lỗi.** Kiểm tra CSV có hai FP và hai FN, kèm mã dòng nguồn, điểm, ngưỡng và đặc trưng. Ngày 7 dùng ca `FP highest score` để minh họa chặn nhầm. [CSV ca lỗi MLP](../results/day6_full_scope_mlp_error_examples.csv)

## Ngày 7 — Phát lại IDS/IPS

Dùng JSON khóa Ngày 5 và ba đầu vào Ngày 6 gồm tệp điểm test MLP, CSV chỉ số test và CSV ca lỗi. Chạy bốn ca kiểm thử, rồi phát lại cùng điểm MLP theo thứ tự cố định `(source_file, source_row)`. [Báo cáo Ngày 7](Ngay_07_full_scope.md)

```powershell
& $projectPython -B -X utf8 -u .\demo\replay_idps_full_scope.py --check-only
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra bốn ca IDS/IPS thất bại.' }

& $projectPython -B -X utf8 -u .\demo\replay_idps_full_scope.py
if ($LASTEXITCODE -ne 0) { throw 'Phát lại IDS/IPS thất bại.' }
```

Lượt kiểm thử phải in `OK: 4 replay cases verified`. Sau lượt phát lại, kiểm tra hai log `results/day7_full_scope_ids_log.parquet`, `results/day7_full_scope_ips_log.parquet` và [CSV tổng kết](../results/day7_full_scope_replay_summary.csv). Lượt tham chiếu có **50.175 cảnh báo IDS**, tất cả luồng được cho qua. IPS mô phỏng Drop **50.175** luồng, gồm **49.758 Attack** và **417 Benign**. Hai tỷ lệ Drop phải khớp recall và FPR của MLP ở Ngày 6. `p95_decision_us` đo thời gian áp dụng quy tắc trên điểm có sẵn, theo micro giây.

## Ngày 8 — Giữ riêng Friday, ablation và tổng hợp RQ1–RQ4

Hai lượt dùng chung cấu hình mô hình với Ngày 4. `friday` huấn luyện từ Monday–Thursday và chấm cả ba tệp Friday. `dos-ablation` dùng Benign và năm nhãn DoS/DDoS để fit mô hình. Script sắp xếp các luồng đã lọc theo `(source_file, source_row)` trước khi huấn luyện để cùng seed nhận cùng thứ tự đầu vào. Tiền xử lý, validation và test dùng phân vùng chia theo nhóm. Ngày 8 cần các bảng test Ngày 6 làm đối chứng, tệp điểm MLP Ngày 6 để xác minh định danh test của ablation và bảng mô phỏng Ngày 7 để tổng hợp RQ3. [Báo cáo Ngày 8](Ngay_08_full_scope.md)

### Chuẩn bị phân vùng và huấn luyện

```powershell
& $projectPython -B -X utf8 -u .\experiment\prepare_friday_holdout.py
if ($LASTEXITCODE -ne 0) { throw 'Chuẩn bị phân vùng Friday thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\train_mlp_full_scope.py --protocol friday |
    Tee-Object -FilePath .\results\day8_friday_mlp_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện MLP Friday thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\train_rf_full_scope.py --protocol friday |
    Tee-Object -FilePath .\results\day8_friday_rf_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện Random Forest Friday thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\train_mlp_full_scope.py --protocol dos-ablation |
    Tee-Object -FilePath .\results\day8_dos_ablation_mlp_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện MLP ablation thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\train_rf_full_scope.py --protocol dos-ablation |
    Tee-Object -FilePath .\results\day8_dos_ablation_rf_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện Random Forest ablation thất bại.' }
```

Phân vùng Friday tạo `data/cicids2017_friday_holdout_split.parquet`, `data/mlp_preprocessing_friday_holdout.joblib` và [audit JSON](../results/day8_friday_split_audit.json). Kiểm tra đủ **516.824 luồng Friday**, đã loại **72.091 luồng** ở Monday–Thursday và đầu vào RF/MLP đều có **0 vector trùng giữa các tập**. Hai lượt huấn luyện xuất checkpoint, điểm validation và log riêng. `summarize_day8.py` dùng cả bốn log huấn luyện.

| Giao thức | Train | Validation | Test | Tiền tố đầu ra |
| --- | ---: | ---: | ---: | --- |
| `friday` | 1.419.906 | 304.989 | 516.824 | `day8_friday_` |
| `dos-ablation` | 1.588.801 | 344.201 | 346.831 | `day8_dos_ablation_` |

### Khóa ngưỡng, chấm test và tổng hợp

```powershell
& $projectPython -B -X utf8 -u .\experiment\select_thresholds_full_scope.py --protocol friday
if ($LASTEXITCODE -ne 0) { throw 'Khóa ngưỡng Friday thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\select_thresholds_full_scope.py --protocol dos-ablation
if ($LASTEXITCODE -ne 0) { throw 'Khóa ngưỡng ablation thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\evaluate_day8.py --protocol friday
if ($LASTEXITCODE -ne 0) { throw 'Chấm test Friday thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\evaluate_day8.py --protocol dos-ablation
if ($LASTEXITCODE -ne 0) { throw 'Chấm test ablation thất bại.' }

& $projectPython -B -X utf8 -u .\experiment\summarize_day8.py
if ($LASTEXITCODE -ne 0) { throw 'Tổng hợp Ngày 8 thất bại.' }
```

| Đầu ra cần đối chiếu | Kết quả tham chiếu |
| --- | --- |
| Khóa ngưỡng riêng | Ngân sách validation là **2.687 FP** cho Friday và **2.935 FP** cho ablation. [Khóa Friday](../results/day8_friday_locked_config.json) · [Khóa ablation](../results/day8_dos_ablation_locked_config.json) |
| Test Friday | Có recall riêng cho DDoS, Bot, PortScan và FPR trên Benign. Recall chung tại Max F1 là **41,2505%** cho MLP và **62,0416%** cho RF. [Chỉ số](../results/day8_friday_test_metrics.csv) · [Đối chiếu với Ngày 6](../results/day8_friday_test_comparison.csv) |
| Test ablation | Dùng đúng định danh và nhãn của test Ngày 6. Tại Max F1, recall ngoài nhóm DoS/DDoS là **1,3921%** ở MLP và **29,2343%** ở RF. [Chỉ số](../results/day8_dos_ablation_test_metrics.csv) · [Đối chiếu với lượt đầy đủ](../results/day8_dos_ablation_test_comparison.csv) |
| Tổng hợp | Tạo [báo cáo Ngày 8](Ngay_08_full_scope.md) và cập nhật phần tổng hợp trong [ma trận sáu công trình](../survey/ma_tran_khao_sat.md). |

Số liệu ablation trong bảng lấy từ lượt huấn luyện có thứ tự dòng cố định. Khi tái lập ablation, dùng ngưỡng và số liệu test của cùng lượt chạy sau khi đã xác minh định danh và nhãn khớp tập test Ngày 6.

Ngân sách FPR áp dụng khi chọn ngưỡng trên validation. Khi chấm test, báo cáo FPR thực đo tại ngưỡng đã khóa. AP của RF trên Friday có thể dao động nhẹ ở các chữ số cuối do thứ tự cộng điểm song song. [Cách đọc kết quả Friday](Ngay_08_full_scope.md#4-rq4--đánh-giá-khi-giữ-riêng-friday)

## Tệp cần lưu để làm tiếp

- **Mã và tài liệu.** Giữ các script trong `experiment/` và `demo/`, báo cáo `Ngay_01_full_scope.md` đến `Ngay_08_full_scope.md`, ma trận khảo sát và các CSV, JSON, log, biểu đồ trong `results/`.
- **Dữ liệu và mô hình cục bộ.** Lưu tám Parquet nguồn, hai Parquet phân vùng, hai bộ tiền xử lý trong `data/` và checkpoint tương ứng trong `checkpoints/`. Lưu các tệp Parquet validation và test trong `results/`, gồm điểm MLP Ngày 6 và hai log IDS/IPS Ngày 7. Các tệp này thuộc phạm vi bỏ qua của Git.
- **Chạy lại từ một mốc giữa quy trình.** Chuẩn bị đúng đầu ra của bước trước. Khi chấm theo một khóa đã lưu, ghép JSON, checkpoint và dữ liệu của cùng giao thức và cùng lượt chạy. Khi huấn luyện lại, tạo khóa mới từ validation trước khi chấm test.
