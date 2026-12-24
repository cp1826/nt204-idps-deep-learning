# Ngày 4 · Huấn luyện MLP và Random Forest trên 8 tệp

**Đồ án NT204 · CIC-IDS2017 Cleaned V3**

Đã hoàn thành Ngày 4. MLP và Random Forest 30 cây được huấn luyện trên cùng **1.598.963 luồng train** với **77 đặc trưng**. Mỗi mô hình đã lưu **344.201 điểm validation** và được kiểm tra lại sau khi tải checkpoint. Random Forest 60 cây được chạy thêm để kiểm tra độ nhạy với số cây. Hai cấu hình chuyển sang Ngày 5 là **MLP tại epoch 7** và **Random Forest 30 cây**. [Kế hoạch Ngày 4](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-4--huấn-luyện-dnn-và-dựng-đối-chứng-ml-trên-dữ-liệu-đầy-đủ)

## 1. Phân vùng và lượt chạy thử

Các script đọc phân vùng từ `data/cicids2017_full_scope_split.parquet` và lấy thứ tự đặc trưng cùng số dòng kỳ vọng từ `data/mlp_preprocessing_full_scope.joblib`. Nhãn đích là `target = 0` cho Benign và `target = 1` cho Attack. Cả hai mô hình nhận 77 đặc trưng đã clip và ép sang `float32`. MLP áp dụng thêm `StandardScaler` đã học từ train ở Ngày 3. Cặp `(source_file, source_row)` dùng để đối chiếu định danh và nhãn giữa các tệp điểm. [Báo cáo Ngày 3](Ngay_03_full_scope.md)

| Tập dùng ở Ngày 4 | Tổng luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
| Train | 1.598.963 | 1.364.215 | 234.748 |
| Validation | 344.201 | 293.500 | 50.701 |

Lượt chạy thử lấy 10.000 luồng train và 2.000 luồng validation theo thứ tự xác định từ định danh nguồn và seed `42`. Tập train mẫu có 8.521 Benign và 1.479 Attack. Tập validation mẫu có 1.721 Benign và 279 Attack. MLP chạy ba epoch, train loss lần lượt là **0,22654**, **0,08901** và **0,06920**. Cả MLP và Random Forest 30 cây đều sinh đủ 2.000 điểm hữu hạn trong khoảng `[0, 1]` và điểm có biến thiên.

<details>
<summary>Lệnh PowerShell chạy thử trên mẫu nhỏ</summary>

```powershell
@'
import duckdb
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier

prep = joblib.load("data/mlp_preprocessing_full_scope.joblib")

def load_sample(db, split, size):
    frame = db.execute("""
        SELECT * FROM read_parquet('data/cicids2017_full_scope_split.parquet')
        WHERE split = ?
        ORDER BY hash(source_file, source_row, 42), source_file, source_row
        LIMIT ?
    """, [split, size]).fetchdf()
    x = np.ascontiguousarray(frame[prep["features"]].to_numpy(dtype=np.float32))
    y = frame["target"].to_numpy()
    assert x.shape == (size, 77) and np.isfinite(x).all()
    assert set(y) == {0, 1}
    print(split, x.shape, "Benign", int((y == 0).sum()), "Attack", int((y == 1).sum()))
    return x, y

with duckdb.connect(config={"threads": 4, "temp_directory": ""}) as db:
    x_train, y_train = load_sample(db, "train", 10_000)
    x_val, _ = load_sample(db, "validation", 2_000)

mlp = MLPClassifier(hidden_layer_sizes=(128, 64, 32), random_state=np.random.RandomState(42))
mlp_train = prep["scaler"].transform(x_train)
for epoch in range(3):
    mlp.partial_fit(mlp_train, y_train, classes=[0, 1])
    assert np.isfinite(mlp.loss_)
    print("MLP epoch", epoch + 1, "loss", f"{mlp.loss_:.5f}")

rf = RandomForestClassifier(
    n_estimators=30, max_depth=18, min_samples_leaf=2, random_state=42, n_jobs=4
)
rf.fit(x_train, y_train)
for name, scores in [
    ("MLP", mlp.predict_proba(prep["scaler"].transform(x_val))[:, 1]),
    ("Random Forest", rf.predict_proba(x_val)[:, 1]),
]:
    assert scores.shape == (2_000,) and np.isfinite(scores).all()
    assert ((0 <= scores) & (scores <= 1)).all() and np.ptp(scores) > 0
    print(name, "OK", len(scores), "validation scores")
'@ | python -B -X utf8 -
```

</details>

## 2. Huấn luyện trên phân vùng đầy đủ

Môi trường trên máy chạy dùng Python **3.14.8**, DuckDB **2.0.1**, NumPy **2.5.4**, pandas **3.1.2**, PyArrow **26.0.1**, Joblib **1.6.0** và scikit-learn **1.9.1**. Seed mô hình là **42** cho cả ba lượt.

| Mô hình | Cấu hình | Kết quả | Thời gian ghi log |
| --- | --- | --- | ---: |
| MLP | Ba tầng ẩn **128–64–32**. Tối đa 20 epoch, dừng khi validation log loss không cải thiện trong 3 epoch liên tiếp. | Dừng ở epoch **10**, lưu epoch **7** với validation log loss **0,01216**. | **222,1 giây** |
| Random Forest 30 cây | 30 cây, `max_depth=18`, `min_samples_leaf=2`, `n_jobs=4`. | Hoàn tất **30/30 cây** và lưu đủ điểm validation. | **47,0 giây** |
| Random Forest 60 cây | 60 cây, cùng các tham số còn lại của bản 30 cây. | Hoàn tất **60/60 cây** và lưu đủ điểm validation. | **100,8 giây** |

Thời gian MLP tính từ lúc bắt đầu vòng huấn luyện đến sau khi lưu checkpoint, kiểm tra tải lại và ghi điểm validation. Thời gian Random Forest đo riêng lời gọi `fit()`. [Nhật ký MLP](../results/day4_mlp_full_scope_training.txt) · [Nhật ký RF 30 cây](../results/day4_rf_full_scope_training.txt) · [Nhật ký RF 60 cây](../results/day4_rf_full_scope_60trees_training.txt)

| Epoch | Train loss | Validation log loss |
| ---: | ---: | ---: |
| 1 | 0,02801 | 0,01984 |
| 2 | 0,01846 | 0,01676 |
| 3 | 0,01639 | 0,01471 |
| 4 | 0,01498 | 0,01422 |
| 5 | 0,01423 | 0,01381 |
| 6 | 0,01372 | 0,01526 |
| **7** | **0,01312** | **0,01216** |
| 8 | 0,01286 | 0,01466 |
| 9 | 0,01262 | 0,01233 |
| 10 | 0,01235 | 0,01465 |

Epoch 8–10 đều có validation log loss cao hơn epoch 7, nên quy tắc dừng sớm giữ checkpoint epoch 7. Cả hai lượt Random Forest ghi `OK: validation records match MLP` trước khi huấn luyện. Trong log RF, PowerShell hiển thị dòng tiến độ của Joblib trên `stderr` dưới nhãn `NativeCommandError` khi dùng `2>&1`. Hai lượt chạy đều đi đến bước tải lại checkpoint và ghi đủ 344.201 điểm. [Nhật ký RF 30 cây](../results/day4_rf_full_scope_training.txt) · [Nhật ký RF 60 cây](../results/day4_rf_full_scope_60trees_training.txt)

## 3. Lệnh PowerShell đã dùng

Chạy từ thư mục gốc `AI` sau khi có hai đầu ra Ngày 3. Chạy MLP trước vì hai script Random Forest dùng tệp điểm MLP để kiểm tra định danh và nhãn validation. Mỗi lệnh ghi checkpoint, điểm validation và nhật ký ở đường dẫn tương ứng trong bảng đầu ra.

```powershell
Set-Location -LiteralPath 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'

python -B -X utf8 -u .\experiment\train_mlp_full_scope.py 2>&1 |
    Tee-Object -FilePath .\results\day4_mlp_full_scope_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện MLP thất bại.' }

python -B -X utf8 -u .\experiment\train_rf_full_scope.py 2>&1 |
    Tee-Object -FilePath .\results\day4_rf_full_scope_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện Random Forest 30 cây thất bại.' }

python -B -X utf8 -u .\experiment\train_rf_full_scope_60trees.py 2>&1 |
    Tee-Object -FilePath .\results\day4_rf_full_scope_60trees_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Huấn luyện Random Forest 60 cây thất bại.' }
```

## 4. Ghi chú kiểm tra độ nhạy với số cây

Hai checkpoint Random Forest chỉ khác `n_estimators`. Phép so sánh dùng đúng cùng **344.201 luồng validation**. F1 tính cho lớp Attack. FPR có mẫu số là **293.500 luồng Benign**, nên ngân sách FPR 1% tương ứng tối đa **2.935 luồng báo nhầm**. Ở mỗi cấu hình, quét điểm validation để tìm ngưỡng Max F1 và ngưỡng đạt recall tối đa trong ngân sách FPR. Khi đồng hạng, dùng ngưỡng cao nhất.

| Chỉ số trên validation | Random Forest 30 cây | Random Forest 60 cây |
| --- | ---: | ---: |
| F1 tại Max F1 | 0,996315 | 0,996354 |
| Recall tại Max F1 | 99,4655% | 99,4537% |
| FPR tại Max F1 | 0,03475% | 0,03135% |
| Báo nhầm / bỏ sót tại Max F1 | 102 / 271 | 92 / 277 |
| Recall tối đa với FPR ≤ 1% | 99,9329% | 99,9448% |
| FPR tại điểm recall tối đa | 0,98978% | 0,94446% |
| Báo nhầm / bỏ sót tại điểm recall tối đa | 2.905 / 34 | 2.772 / 28 |
| Average Precision | 0,999792 | 0,999823 |
| Thời gian huấn luyện | 47,0 giây | 100,8 giây |
| Kích thước checkpoint | 4,43 MB | 8,79 MB |

Ở điểm Max F1, bản 60 cây tăng F1 khoảng **0,000039**, giảm **10 báo nhầm** và tăng **6 ca bỏ sót**. Với ngân sách FPR 1%, bản 60 cây giảm **133 báo nhầm** và phát hiện thêm **6 luồng Attack** ở ngưỡng được chọn. Thời gian fit tăng khoảng **2,14 lần** và checkpoint gần gấp đôi. **Giữ Random Forest 30 cây làm đối chứng cho Ngày 5** vì mức cải thiện Max F1 của bản 60 cây nhỏ so với chi phí huấn luyện và lưu trữ. Phép đo độ trễ suy luận thuộc Ngày 6. [Điểm RF 30 cây](../results/day4_rf_full_scope_validation.parquet) · [Điểm RF 60 cây](../results/day4_rf_full_scope_60trees_validation.parquet)

<details>
<summary>Lệnh tính lại bảng độ nhạy từ điểm validation</summary>

```powershell
@'
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_curve

ids = ["source_file", "source_row"]
metadata = [*ids, "Label", "target"]
paths = {
    30: "results/day4_rf_full_scope_validation.parquet",
    60: "results/day4_rf_full_scope_60trees_validation.parquet",
}
frames = {
    trees: pd.read_parquet(path).sort_values(ids).reset_index(drop=True)
    for trees, path in paths.items()
}
pd.testing.assert_frame_equal(frames[30][metadata], frames[60][metadata])
y = frames[30]["target"].to_numpy()
n_attack = int((y == 1).sum())
n_benign = int((y == 0).sum())

for trees, data in frames.items():
    p = data["p_attack"].to_numpy()
    fpr, recall, thresholds = roc_curve(y, p, drop_intermediate=False)
    fp = np.rint(fpr * n_benign).astype(int)
    tp = np.rint(recall * n_attack).astype(int)
    f1 = 2 * tp / (n_attack + tp + fp)
    eligible = np.flatnonzero(fp <= n_benign // 100)

    print(f"{trees} trees | AP={average_precision_score(y, p):.8f}")
    for rule, index in [
        ("Max F1", np.argmax(f1)),
        ("Max recall @ FPR <= 1%", eligible[np.argmax(tp[eligible])]),
    ]:
        print(f"{rule} | threshold={thresholds[index]:.12g} | F1={f1[index]:.8f} "
              f"| recall={recall[index]:.6%} | FPR={fpr[index]:.6%} "
              f"| FP={fp[index]} | FN={n_attack - tp[index]}")
'@ | python -B -X utf8 -
```

</details>

## 5. Kiểm tra đầu ra và bàn giao Ngày 5

Các script so sánh dự đoán trên 256 luồng validation trước và sau khi tải lại checkpoint. Khi lập báo cáo, cả ba checkpoint được mở lại, xác nhận đúng 77 đặc trưng và tính lại điểm trên một lô 256 luồng validation lấy theo định danh nguồn. Sai khác tuyệt đối lớn nhất so với điểm đã lưu khoảng **5,96 × 10⁻⁸** cho MLP và **2,22 × 10⁻¹⁶** cho hai Random Forest. Mỗi tệp điểm có đúng **344.201 định danh duy nhất**, khớp phân vùng Ngày 3 về định danh, nhãn gốc và nhãn nhị phân. Toàn bộ `p_attack` hữu hạn trong `[0, 1]`.

| Lượt chạy | Mã huấn luyện | Checkpoint | Điểm validation | Nhật ký |
| --- | --- | --- | --- | --- |
| MLP · epoch 7 | [train_mlp_full_scope.py](../experiment/train_mlp_full_scope.py) | [MLP Joblib](../checkpoints/day4_mlp_full_scope.joblib) | [MLP Parquet](../results/day4_mlp_full_scope_validation.parquet) | [MLP TXT](../results/day4_mlp_full_scope_training.txt) |
| Random Forest · 30 cây | [train_rf_full_scope.py](../experiment/train_rf_full_scope.py) | [RF 30 Joblib](../checkpoints/day4_rf_full_scope.joblib) | [RF 30 Parquet](../results/day4_rf_full_scope_validation.parquet) | [RF 30 TXT](../results/day4_rf_full_scope_training.txt) |
| Random Forest · 60 cây | [train_rf_full_scope_60trees.py](../experiment/train_rf_full_scope_60trees.py) | [RF 60 Joblib](../checkpoints/day4_rf_full_scope_60trees.joblib) | [RF 60 Parquet](../results/day4_rf_full_scope_60trees_validation.parquet) | [RF 60 TXT](../results/day4_rf_full_scope_60trees_training.txt) |

Ngày 5 dùng **hai dòng đầu** để so sánh trên validation, báo cáo recall theo nhãn và khóa checkpoint cùng ngưỡng vận hành trước khi đánh giá test. [Kế hoạch Ngày 5](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-5--so-sánh-trên-validation-và-chốt-ngưỡng)
