# Ngày 6 · Chấm test và đo độ trễ suy luận

**Đồ án NT204 · Mốc Ngày 6 trong kế hoạch sau giữa kỳ**

Đã chấm MLP và Random Forest trên **190.130 luồng test** với các ngưỡng khóa ở Ngày 5, đo độ trễ suy luận và rà các ca lỗi MLP tại ngưỡng demo. Ở ngưỡng Max F1, Random Forest đạt F1 **0,998417** và MLP đạt **0,991732**. Trong phép đo batch size 1, p95 của MLP là **0,0915 ms**, của Random Forest là **1,2011 ms**. [Kế hoạch Ngày 6](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-6--1712--chấm-test-và-đo-độ-trễ-phát-hiện) · [Báo cáo Ngày 5](Ngay_05.md)

## 1. Chấm hai mô hình trên cùng tập test

Script kiểm tra SHA-256 của hai checkpoint theo cấu hình đã khóa, đọc phân vùng `test` và sắp xếp theo `(source_file, source_row)`. Tập test có **141.453 luồng Benign** và **48.677 luồng Attack** (25,60%). MLP áp dụng bộ chuẩn hóa trong checkpoint, còn Random Forest nhận giá trị gốc của cùng 77 đặc trưng. Mỗi luồng được dự đoán là Attack khi `p_attack >= threshold`. [Cấu hình đã khóa](../results/day5_locked_config.json) · [Script chấm test](../experiment/evaluate_test.py)

### Ma trận nhầm lẫn và ngưỡng

| Mô hình | Tiêu chí chọn ngưỡng trên validation | Ngưỡng | TN | FP | FN | TP |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| MLP | Max F1 | `0.658966064453125` | 141.108 | 345 | 459 | 48.218 |
| MLP | Max recall với FPR ≤ 1% | `0.09329672902822495` | 140.048 | 1.405 | 101 | 48.576 |
| Random Forest | Max F1 | `0.4747254476566554` | 141.405 | 48 | 106 | 48.571 |
| Random Forest | Max recall với FPR ≤ 1% | `0.04001220574564439` | 140.392 | 1.061 | 7 | 48.670 |

Tổng TN, FP, FN và TP của mỗi dòng bằng **190.130**. FP là luồng Benign bị gắn nhầm Attack và FN là luồng Attack bị bỏ sót.

### Chỉ số thực đo trên test

| Mô hình | Tiêu chí | Precision | Recall | F1 | FPR | ROC-AUC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Max F1 | 0,992896 | 0,990570 | 0,991732 | 0,2439% | 0,999879 | 0,999665 |
| MLP | Max recall với FPR ≤ 1% | 0,971889 | 0,997925 | 0,984735 | 0,9933% | 0,999879 | 0,999665 |
| Random Forest | Max F1 | 0,999013 | 0,997822 | 0,998417 | 0,0339% | 0,999985 | 0,999967 |
| Random Forest | Max recall với FPR ≤ 1% | 0,978665 | 0,999856 | 0,989147 | 0,7501% | 0,999985 | 0,999967 |

Ở ngưỡng Max F1, Random Forest có ít hơn **297 FP** và **353 FN** so với MLP. Khi dùng ngưỡng Max recall của từng mô hình, MLP phát hiện thêm **358** luồng Attack và có thêm **1.060 FP**. Random Forest phát hiện thêm **99** luồng Attack và có thêm **1.013 FP**. ROC-AUC, AP và đường Precision–Recall được tính từ điểm trên toàn tập test. [Bảng chỉ số test](../results/day6_test_metrics.csv)

![Đường Precision–Recall của MLP và Random Forest trên tập test](../results/day6_test_pr_curve.png)

### Recall theo nhãn gốc

Bảng dưới đây dùng ngưỡng chính Max F1. Tệp CSV lưu thêm kết quả theo nhãn tại ngưỡng Max recall. [Recall theo nhãn](../results/day6_test_recall_by_label.csv)

| Nhãn Attack | Số luồng test | MLP recall | MLP bỏ sót | Random Forest recall | Random Forest bỏ sót |
| --- | ---: | ---: | ---: | ---: | ---: |
| DDoS | 19.404 | 99,82% | 35 | 99,93% | 13 |
| DoS GoldenEye | 1.582 | 98,42% | 25 | 99,62% | 6 |
| DoS Hulk | 26.115 | 98,62% | 361 | 99,69% | 81 |
| DoS Slowhttptest | 807 | 98,76% | 10 | 99,75% | 2 |
| DoS slowloris | 769 | 96,36% | 28 | 99,48% | 4 |

## 2. Đo độ trễ suy luận

Hai mô hình chạy trên cùng máy, cùng mẫu test và cùng thứ tự. Mẫu gồm 1.100 luồng được chọn theo giá trị băm của mã bản ghi với seed **42**. Mỗi mô hình chạy **100 lượt làm nóng**, sau đó **1.000 lượt đo** với **batch size 1** và cấu hình **một luồng CPU**. Đồng hồ `perf_counter_ns` đo riêng lời gọi `predict_proba()` sau khi đọc đặc trưng và chuẩn hóa đầu vào MLP. Nhật ký ghi CPU `Intel64 Family 6 Model 183 Stepping 1, GenuineIntel` và scikit-learn **1.9.1**. [Script đo độ trễ](../experiment/benchmark_inference.py) · [Bảng độ trễ](../results/day6_inference_latency.csv)

| Mô hình | Lượt đo | p50 (ms/luồng) | p95 (ms/luồng) |
| --- | ---: | ---: | ---: |
| MLP | 1.000 | 0,0751 | 0,0915 |
| Random Forest | 1.000 | 1,1175 | 1,2011 |

## 3. Rà bốn ca lỗi MLP tại ngưỡng demo

Áp dụng lại ngưỡng **`0.658966064453125`** lên tệp điểm MLP và đối chiếu với bảng chỉ số. Kết quả khớp **190.130 luồng**, **345 FP** và **459 FN**. DoS Hulk chiếm **361/459** ca bỏ sót. DoS slowloris có recall thấp nhất (**96,36%**) trong năm nhóm Attack ở ngưỡng này. [Điểm MLP trên test](../results/day6_mlp_test.parquet) · [Bốn ca lỗi](../results/day6_mlp_error_examples.csv)

| Ca | Tệp nguồn và dòng | Nhãn thật | Điểm Attack | Điểm trừ ngưỡng | Flow Duration (giá trị gốc) | Gói đi/về |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| FN gần ngưỡng | `DoS-Wednesday`, `253970` | DoS Hulk | 0,657786 | −0,001180 | 11.986 | 4/1 |
| FN gần ngưỡng | `DoS-Wednesday`, `51388` | DoS slowloris | 0,653714 | −0,005252 | 76 | 1/1 |
| FP gần ngưỡng | `Benign-Monday`, `49377` | Benign | 0,659091 | +0,000125 | 48.500 | 3/2 |
| FP có điểm cao nhất | `DoS-Wednesday`, `363055` | Benign | 0,999879 | +0,340913 | 9.250.729 | 11/0 |

Hai ca FN nằm ngay dưới ngưỡng dù khác nhau về thời lượng và số gói. Luồng Benign dòng `49377` chỉ vượt ngưỡng khoảng **0,000125**, còn luồng Benign dòng `363055` vượt ngưỡng khoảng **0,340913** và có **11 gói đi, 0 gói về**. Luồng `363055` là ca minh họa IPS mô phỏng chặn nhầm trong Ngày 7.

## 4. Lệnh PowerShell đã chạy

Các lệnh chạy từ thư mục gốc `AI`. Lệnh đầu chấm test và ghi nhật ký, lệnh sau đo độ trễ.

```powershell
python -u .\experiment\evaluate_test.py | Tee-Object .\results\day6_test_run.txt
python -u .\experiment\benchmark_inference.py
```

<details>
<summary>Lệnh đối chiếu FP/FN và trích bốn ca lỗi</summary>

```powershell
@'
import json
from pathlib import Path

import duckdb
import pandas as pd

results = Path("results")
config = json.loads(
    (results / "day5_locked_config.json").read_text(encoding="utf-8")
)
name = config["demo"]["model"]
rule = config["demo"]["threshold_rule"]
threshold = config["models"][name]["thresholds"][rule]

scores = pd.read_parquet(results / "day6_mlp_test.parquet")
flagged = scores["p_attack"] >= threshold
fp = scores.loc[scores["target"].eq(0) & flagged]
fn = scores.loc[scores["target"].eq(1) & ~flagged]

metrics = pd.read_csv(results / "day6_test_metrics.csv")
row = metrics.loc[metrics["model"].eq(name) & metrics["rule"].eq(rule)].iloc[0]
assert len(fp) == row["FP"] and len(fn) == row["FN"]
assert len(scores) == row[["TN", "FP", "FN", "TP"]].sum()
print(f"OK: {len(scores)} flows | FP={len(fp)} | FN={len(fn)}")
print(fn.groupby("Label").size().sort_values(ascending=False).to_string())

examples = pd.concat([
    fp.nsmallest(1, "p_attack").assign(example="FP closest to threshold"),
    fp.nlargest(1, "p_attack").assign(example="FP highest score"),
    fn.loc[fn["Label"].eq("DoS Hulk")].nlargest(1, "p_attack")
        .assign(example="FN DoS Hulk closest to threshold"),
    fn.loc[fn["Label"].eq("DoS slowloris")].nlargest(1, "p_attack")
        .assign(example="FN DoS slowloris closest to threshold"),
], ignore_index=True)
examples["threshold"] = threshold
examples["score_minus_threshold"] = examples["p_attack"] - threshold

db = duckdb.connect()
db.register("error_examples", examples)
review = db.sql("""
    SELECT e.*, f."Flow Duration", f."Total Fwd Packets",
           f."Total Backward Packets", f."Flow Bytes/s", f."Flow Packets/s"
    FROM error_examples AS e
    JOIN read_parquet('data/cicids2017_scope_split.parquet') AS f
      ON e.source_file = f.source_file AND e.source_row = f.source_row
    WHERE f.split = 'test'
    ORDER BY e.example
""").fetchdf()

assert len(review) == 4
output = results / "day6_mlp_error_examples.csv"
review.to_csv(output, index=False)
print(review.to_string(index=False))
print(f"OK: four error examples saved to {output}")
'@ | python -
```

</details>

## 5. Tệp tạo trong Ngày 6

| Tệp | Nội dung |
| --- | --- |
| [experiment/evaluate_test.py](../experiment/evaluate_test.py) | Kiểm tra checkpoint, chấm tập test bằng các ngưỡng đã khóa và xuất điểm, chỉ số, biểu đồ. |
| [experiment/benchmark_inference.py](../experiment/benchmark_inference.py) | Đo p50/p95 cho `predict_proba()` ở batch size 1. |
| [results/day6_test_run.txt](../results/day6_test_run.txt) | Nhật ký số luồng, bốn dòng kết quả chấm và xác nhận lưu đầu ra. |
| [results/day6_test_metrics.csv](../results/day6_test_metrics.csv) | Ngưỡng, ma trận nhầm lẫn, precision, recall, F1, FPR, ROC-AUC và AP. |
| [results/day6_test_recall_by_label.csv](../results/day6_test_recall_by_label.csv) | Số luồng, số phát hiện, số bỏ sót và recall của từng nhóm Attack cho cả bốn ngưỡng. |
| [results/day6_test_pr_curve.png](../results/day6_test_pr_curve.png) | Đường Precision–Recall của hai mô hình trên test. |
| [results/day6_inference_latency.csv](../results/day6_inference_latency.csv) | Điều kiện đo, cấu hình máy, p50 và p95. |
| [results/day6_mlp_error_examples.csv](../results/day6_mlp_error_examples.csv) | Định danh, nhãn thật, điểm, độ lệch ngưỡng và đặc trưng gốc của bốn ca lỗi MLP. |
| [results/day6_mlp_test.parquet](../results/day6_mlp_test.parquet) | 190.130 luồng gồm mã bản ghi `(source_file, source_row)`, nhãn gốc `Label`, nhãn nhị phân `target` và điểm `p_attack`. |

Đầu vào Ngày 7 là tệp điểm MLP theo thứ tự mã bản ghi và ngưỡng demo trong [cấu hình Ngày 5](../results/day5_locked_config.json).
