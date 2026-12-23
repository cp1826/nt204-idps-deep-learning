# Ngày 5 · So sánh trên validation và chốt ngưỡng

**Đồ án NT204 · Mốc Ngày 5 trong kế hoạch sau giữa kỳ**

Đã so sánh MLP và Random Forest trên **189.845 luồng validation**, tìm hai ngưỡng cho mỗi mô hình và lưu cấu hình dùng để chấm test. Cả hai mô hình dùng **Max F1** làm ngưỡng chính. Demo IDS/IPS dùng MLP với ngưỡng **`0.658966064453125`**. [Kế hoạch Ngày 5](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-5--1612--so-sánh-trên-validation-và-chốt-ngưỡng) · [Báo cáo Ngày 4](Ngay_04.md)

## 1. So sánh hai mô hình ở ngưỡng 0,50

Đọc cột `p_attack` trong hai tệp điểm validation từ Ngày 4. Hai tệp chứa cùng **141.816 luồng Benign** và **48.029 luồng Attack**. Quy tắc dự đoán Attack là `p_attack >= threshold`. F1 được tính cho lớp Attack. FPR là tỷ lệ luồng Benign bị dự đoán thành Attack. AP (Average Precision) được tính trực tiếp từ điểm `p_attack`. [Điểm MLP](../results/day4_mlp_validation.parquet) · [Điểm Random Forest](../results/day4_rf_validation.parquet)

| Chỉ số ở ngưỡng 0,50 | MLP | Random Forest |
| --- | ---: | ---: |
| F1 | 0,99102 | 0,99830 |
| FPR | 0,36385% | 0,03103% |
| AP | 0,99966 | 0,99996 |
| Luồng Benign bị gắn nhầm Attack | 516 | 44 |
| Recall DDoS | 99,89% | 99,94% |
| Recall DoS GoldenEye | 98,77% | 99,74% |
| Recall DoS Hulk | 98,86% | 99,62% |
| Recall DoS Slowhttptest | 99,10% | 99,74% |
| Recall DoS slowloris | 99,26% | 99,63% |

Ở mốc 0,50, Random Forest có F1, AP và recall của cả năm nhóm cao hơn, đồng thời có ít hơn **472** luồng Benign bị gắn nhầm Attack. [Bảng validation ở ngưỡng 0,50](../results/day5_validation_at_050.csv)

## 2. Tìm ngưỡng trên validation

Duyệt các ngưỡng từ điểm dự đoán bằng `roc_curve(..., drop_intermediate=False)`. **Max F1** chọn F1 cao nhất. **Max recall với FPR ≤ 1%** chọn số luồng Attack phát hiện được lớn nhất trong giới hạn **1.418 luồng Benign bị gắn nhầm** trên 141.816 luồng Benign. Nếu nhiều ngưỡng đạt cùng giá trị tối ưu, chọn ngưỡng cao nhất.

| Mô hình | Tiêu chí | Ngưỡng lưu | F1 | Recall Attack | FPR | Gắn nhầm Benign | Bỏ sót Attack |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Max F1 | `0.658966064453125` | 0,992036 | 99,0714% | 0,2242% | 318 | 446 |
| MLP | Max recall với FPR ≤ 1% | `0.09329672902822495` | 0,984613 | 99,7918% | 0,9858% | 1.398 | 100 |
| Random Forest | Max F1 | `0.4747254476566554` | 0,998312 | 99,7626% | 0,0338% | 48 | 114 |
| Random Forest | Max recall với FPR ≤ 1% | `0.04001220574564439` | 0,989217 | 99,9917% | 0,7355% | 1.043 | 4 |

Khi chuyển từ Max F1 sang Max recall, MLP phát hiện thêm **346** luồng Attack và gắn nhầm thêm **1.080** luồng Benign. Với Random Forest, hai con số tương ứng là **110** và **995**. [Bảng ngưỡng validation](../results/day5_validation_thresholds.csv)

## 3. Khóa mô hình, ngưỡng và quy tắc demo

Lưu đường dẫn và mã SHA-256 của hai checkpoint Ngày 4, giá trị đầy đủ của bốn ngưỡng và quy tắc dự đoán vào JSON. Trước khi ghi tệp, áp dụng lại từng ngưỡng lên điểm validation và đối chiếu số luồng Benign bị gắn nhầm cùng số luồng Attack bị bỏ sót. Cả bốn ngưỡng đều qua kiểm tra. [Cấu hình đã khóa](../results/day5_locked_config.json)

| Chế độ demo dùng MLP | Điểm đạt hoặc vượt ngưỡng Max F1 | Điểm dưới ngưỡng |
| --- | --- | --- |
| IDS | Cảnh báo và cho qua | Cho qua |
| IPS | Mô phỏng chặn | Cho qua |

Lần ghi cấu hình đầu tiên dùng `float_precision="round_trip"` trong `pd.read_csv` và nhận `Pandas4Warning` vì tham số đã bị đánh dấu lỗi thời. Lần chạy lại đọc cột ngưỡng dưới dạng chuỗi bằng `dtype={"threshold": str}`, chuyển từng giá trị bằng `float()` và xác nhận lại cả bốn ngưỡng trước khi lưu. PowerShell ghi dòng `OK: 4 thresholds verified and configuration saved to results\day5_locked_config.json`.

## 4. Lệnh PowerShell đã chạy

Chạy lần lượt ba khối từ thư mục gốc `AI`. Khối 3 là bản đã chạy lại sau khi sửa cảnh báo pandas.

<details>
<summary>1. Tính chỉ số ở ngưỡng 0,50</summary>

```powershell
@'
import pandas as pd
from sklearn.metrics import average_precision_score, f1_score

threshold = 0.50
paths = {
    "MLP": "results/day4_mlp_validation.parquet",
    "Random Forest": "results/day4_rf_validation.parquet",
}
results = []

for model, path in paths.items():
    data = pd.read_parquet(path)
    assert len(data) == 189_845
    y = data["target"]
    scores = data["p_attack"]
    assert scores.between(0, 1).all()

    predicted_attack = scores >= threshold
    benign = y.eq(0)
    row = {
        "model": model,
        "threshold": threshold,
        "F1": f1_score(y, predicted_attack),
        "FPR": predicted_attack[benign].mean(),
        "AP": average_precision_score(y, scores),
        "false_positives": int((predicted_attack & benign).sum()),
    }

    for label in sorted(data.loc[y.eq(1), "Label"].unique()):
        row[f"recall_{label}"] = predicted_attack[data["Label"].eq(label)].mean()

    results.append(row)

table = pd.DataFrame(results).set_index("model")
table.to_csv("results/day5_validation_at_050.csv")
print(table.T.to_string(float_format=lambda x: f"{x:.5f}"))
'@ | python -
```

</details>

<details>
<summary>2. Tìm các ngưỡng Max F1 và Max recall với FPR ≤ 1%</summary>

```powershell
@'
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve

paths = {
    "MLP": "results/day4_mlp_validation.parquet",
    "Random Forest": "results/day4_rf_validation.parquet",
}
results = []

for model, path in paths.items():
    data = pd.read_parquet(path, columns=["target", "p_attack"])
    y = data["target"].to_numpy()
    scores = data["p_attack"].to_numpy()

    n_benign = int((y == 0).sum())
    n_attack = int((y == 1).sum())
    max_fp = n_benign // 100

    fpr, recall, thresholds = roc_curve(y, scores, drop_intermediate=False)
    fp = np.rint(fpr * n_benign).astype(int)
    tp = np.rint(recall * n_attack).astype(int)
    fn = n_attack - tp
    f1 = 2 * tp / (2 * tp + fp + fn)

    eligible = np.flatnonzero(fp <= max_fp)
    selections = {
        "Max F1": int(np.argmax(f1)),
        "Max recall @ FPR <= 1%": eligible[np.argmax(tp[eligible])],
    }

    for rule, i in selections.items():
        results.append({
            "model": model,
            "rule": rule,
            "threshold": thresholds[i],
            "F1": f1[i],
            "recall": recall[i],
            "FPR": fpr[i],
            "false_positives": fp[i],
            "false_negatives": fn[i],
        })

table = pd.DataFrame(results)
table.to_csv("results/day5_validation_thresholds.csv", index=False)
print(table.to_string(index=False, formatters={
    "threshold": lambda x: f"{x:.17g}",
    "F1": lambda x: f"{x:.6f}",
    "recall": lambda x: f"{x:.6f}",
    "FPR": lambda x: f"{x:.6f}",
}))
'@ | python -
```

</details>

<details>
<summary>3. Kiểm tra bốn ngưỡng và ghi cấu hình JSON</summary>

```powershell
@'
import hashlib
import json
from pathlib import Path

import pandas as pd

main_rule = "Max F1"
table = pd.read_csv("results/day5_validation_thresholds.csv", dtype={"threshold": str})
config = {
    "threshold_selection_split": "validation",
    "decision_rule": "p_attack >= threshold",
    "primary_threshold_rule": main_rule,
    "models": {},
    "demo": {
        "model": "MLP",
        "threshold_rule": main_rule,
        "IDS": {"above_or_at_threshold": "Alert and Allow", "below_threshold": "Allow"},
        "IPS": {"above_or_at_threshold": "Drop", "below_threshold": "Allow"},
    },
}

for name, tag in {"MLP": "mlp", "Random Forest": "rf"}.items():
    checkpoint = Path(f"checkpoints/day4_{tag}.joblib")
    data = pd.read_parquet(
        f"results/day4_{tag}_validation.parquet", columns=["target", "p_attack"]
    )
    attack = data["target"].to_numpy() == 1
    scores = data["p_attack"].to_numpy(dtype=float)
    thresholds = {}

    for row in table.loc[table["model"] == name].itertuples(index=False):
        threshold = float(row.threshold)
        flagged = scores >= threshold
        assert int((flagged & ~attack).sum()) == row.false_positives, (name, row.rule)
        assert int((~flagged & attack).sum()) == row.false_negatives, (name, row.rule)
        thresholds[row.rule] = threshold

    assert set(thresholds) == {main_rule, "Max recall @ FPR <= 1%"}
    config["models"][name] = {
        "checkpoint": checkpoint.as_posix(),
        "sha256": hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
        "thresholds": thresholds,
    }

output = Path("results/day5_locked_config.json")
output.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
print(f"OK: 4 thresholds verified and configuration saved to {output}")
'@ | python -
```

</details>

## 5. Tệp tạo trong Ngày 5

| Tệp | Nội dung |
| --- | --- |
| [results/day5_validation_at_050.csv](../results/day5_validation_at_050.csv) | Bảng so sánh hai mô hình ở ngưỡng 0,50, gồm F1, FPR, AP, số luồng Benign bị gắn nhầm và recall từng nhóm Attack. |
| [results/day5_validation_thresholds.csv](../results/day5_validation_thresholds.csv) | Bốn ngưỡng đã chọn, F1, recall, FPR và số luồng dự đoán sai theo từng loại. |
| [results/day5_locked_config.json](../results/day5_locked_config.json) | Checkpoint kèm mã SHA-256, các ngưỡng đã khóa và quy tắc demo IDS/IPS. |

Ngày 6 dùng cấu hình JSON này để đối chiếu checkpoint và chấm trên phân vùng test.
