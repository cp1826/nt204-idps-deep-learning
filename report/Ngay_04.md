# Ngày 4 · Huấn luyện MLP và Random Forest

**Đồ án NT204 · Mốc Ngày 4 trong kế hoạch sau giữa kỳ**

Đã hoàn thành các đầu ra Ngày 4. MLP và Random Forest được huấn luyện trên cùng **884.990 luồng train**, dùng cùng danh sách **77 đặc trưng** và mỗi mô hình đã lưu **189.845 điểm dự đoán validation**. Hai mô hình đã được tải lại và đối chiếu dự đoán trên 256 luồng validation. [Kế hoạch Ngày 4](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-4--1512--huấn-luyện-dnn-và-dựng-đối-chứng-ml) · [Báo cáo Ngày 3](archive/Ngay_03.md)

## 1. Đầu vào và lượt chạy thử MLP

Hai script đọc `data/cicids2017_scope_split.parquet` theo cột `split` và dùng `target` làm nhãn nhị phân, với `0` là Benign và `1` là Attack. Tệp `data/mlp_preprocessing.joblib` cung cấp thứ tự 77 đặc trưng cho cả hai mô hình. MLP dùng `StandardScaler` đã học từ train ở Ngày 3. Random Forest dùng giá trị đặc trưng gốc, chuyển sang `float32`.

| Phân vùng đầy đủ | Số luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
| Train | 884.990 | 659.992 | 224.998 |
| Validation | 189.845 | 141.816 | 48.029 |

Lượt chạy thử dùng seed `42` để chọn 10.000 luồng train và 2.000 luồng validation theo mã bản ghi, sau đó huấn luyện MLP 3 epoch. Kết quả trên PowerShell cho thấy đầu vào có đúng 77 cột, train loss lần lượt là `0.2459`, `0.0967` và `0.0773`, và mô hình sinh đủ 2.000 điểm `p_attack` hợp lệ. Khoảng điểm hiển thị sau làm tròn là `[0.0000, 1.0000]`.

| Mẫu chạy thử | Kích thước `X` | Benign | Attack |
| --- | ---: | ---: | ---: |
| Train | 10.000 × 77 | 7.493 | 2.507 |
| Validation | 2.000 × 77 | 1.498 | 502 |

## 2. Huấn luyện trên phân vùng đầy đủ

| Hạng mục | MLP | Random Forest |
| --- | --- | --- |
| Cấu hình | `MLPClassifier`, 3 tầng ẩn `128–64–32` | `RandomForestClassifier`, 30 cây, `max_depth=18`, `min_samples_leaf=2`, `n_jobs=4` |
| Seed và thư viện | `42`, scikit-learn `1.9.1` | `42`, scikit-learn `1.9.1` |
| Quy tắc kết thúc | Tối đa 20 epoch. Dừng khi validation log loss không cải thiện trong 3 epoch liên tiếp. | Hoàn tất huấn luyện 30 cây. |
| Kết quả | Dừng ở epoch **14**, lưu mô hình ở epoch **11** với validation log loss **0,01185**. | Hoàn tất **30/30 cây** và sinh đủ điểm validation. |
| Thời gian ghi log | **112,0 giây** từ lúc bắt đầu huấn luyện đến sau khi lưu mô hình, kiểm tra tải lại và lưu điểm. | **13,3 giây** cho `model.fit()`. |

Sau epoch 11, validation log loss ở các epoch 12, 13 và 14 lần lượt là `0.01285`, `0.01202` và `0.01245`. Ba giá trị đều cao hơn `0.01185`, nên script dừng và lưu bản MLP từ epoch 11. Hai số thời gian trong bảng có phạm vi đo khác nhau. [Nhật ký MLP](../results/day4_mlp_training.txt) · [Nhật ký Random Forest](../results/day4_rf_training.txt)

Trước khi huấn luyện Random Forest, script đối chiếu định danh `(source_file, source_row)` và nhãn validation với đầu ra của MLP. Nhật ký ghi `OK: validation records match MLP`. Mục `NativeCommandError` trong log Random Forest xuất hiện khi PowerShell gộp dòng tiến độ `stderr` bằng `2>&1`. Các dòng cuối xác nhận hoàn tất 30 cây, tải lại mô hình và lưu đủ điểm.

## 3. Lệnh PowerShell

Chạy từ thư mục gốc `AI`. Lệnh MLP huấn luyện và ghi nhật ký trước để lệnh Random Forest có tệp điểm MLP phục vụ đối chiếu.

```powershell
python -u .\experiment\train_mlp.py | Tee-Object .\results\day4_mlp_training.txt
python -u .\experiment\train_rf.py 2>&1 | Tee-Object .\results\day4_rf_training.txt
```

<details>
<summary>Lệnh chạy thử MLP trên mẫu nhỏ</summary>

```powershell
@'
import duckdb
import joblib
import numpy as np
from sklearn.neural_network import MLPClassifier

prep = joblib.load("data/mlp_preprocessing.joblib")

def load_sample(split, size):
    rows = duckdb.execute("""
        SELECT *
        FROM read_parquet('data/cicids2017_scope_split.parquet')
        WHERE split = ?
        ORDER BY hash(source_file, source_row, 42)
        LIMIT ?
    """, [split, size]).fetchnumpy()

    X = np.column_stack([rows[name] for name in prep["features"]])
    X = prep["scaler"].transform(X).astype(np.float32)
    y = rows["target"]

    assert X.shape == (size, 77) and np.isfinite(X).all()
    assert set(np.unique(y)) == {0, 1}
    print(f"{split}: X={X.shape}, Benign={(y == 0).sum()}, Attack={(y == 1).sum()}")
    return X, y

X_train, y_train = load_sample("train", 10_000)
X_val, y_val = load_sample("validation", 2_000)

model = MLPClassifier(hidden_layer_sizes=(128, 64, 32), random_state=42)
for epoch in range(1, 4):
    model.partial_fit(X_train, y_train, classes=[0, 1])
    assert np.isfinite(model.loss_)
    print(f"Epoch {epoch}: loss={model.loss_:.4f}")

p_attack = model.predict_proba(X_val)[:, 1]
assert p_attack.shape == (2_000,)
assert np.isfinite(p_attack).all() and np.ptp(p_attack) > 0
assert ((0 <= p_attack) & (p_attack <= 1)).all()
print(f"OK: {len(p_attack)} validation scores, range=[{p_attack.min():.4f}, {p_attack.max():.4f}]")
'@ | python -
```

</details>

## 4. Tệp tạo trong Ngày 4

| Tệp | Nội dung |
| --- | --- |
| [experiment/train_mlp.py](../experiment/train_mlp.py) | Huấn luyện MLP, chọn epoch bằng validation log loss, tải lại mô hình và xuất điểm. |
| [experiment/train_rf.py](../experiment/train_rf.py) | Đối chiếu validation với MLP, huấn luyện Random Forest, tải lại mô hình và xuất điểm. |
| [checkpoints/day4_mlp.joblib](../checkpoints/day4_mlp.joblib) | Mô hình MLP tại epoch 11, bộ chuẩn hóa và danh sách đặc trưng. |
| [checkpoints/day4_rf.joblib](../checkpoints/day4_rf.joblib) | Mô hình Random Forest 30 cây và danh sách đặc trưng. |
| [results/day4_mlp_validation.parquet](../results/day4_mlp_validation.parquet) | 189.845 điểm `p_attack` của MLP. |
| [results/day4_rf_validation.parquet](../results/day4_rf_validation.parquet) | 189.845 điểm `p_attack` của Random Forest. |
| [results/day4_mlp_training.txt](../results/day4_mlp_training.txt) | Loss từng epoch, epoch được chọn, seed, phiên bản scikit-learn, thời gian và kết quả lưu. |
| [results/day4_rf_training.txt](../results/day4_rf_training.txt) | Tiến độ huấn luyện, thời gian, seed, phiên bản scikit-learn và kết quả lưu. |

Hai tệp điểm đều có các cột `source_file`, `source_row`, `Label`, `target` và `p_attack`. Khi lập báo cáo, cả hai tệp được kiểm tra lại và khớp với validation gốc về định danh và nhãn. Mỗi tệp có 189.845 định danh duy nhất và toàn bộ điểm hữu hạn trong `[0, 1]`. Cả hai tệp mô hình đều đọc được với đúng 77 đặc trưng.

Hai lượt huấn luyện sử dụng train và validation. Tệp điểm validation của hai mô hình là đầu vào Ngày 5 để so sánh F1, FPR, AP, recall theo nhóm tấn công và chốt ngưỡng. [Kế hoạch Ngày 5](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-5--1612--so-sánh-trên-validation-và-chốt-ngưỡng)
