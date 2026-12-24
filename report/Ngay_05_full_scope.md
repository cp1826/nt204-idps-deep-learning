# Ngày 5 · So sánh trên validation và khóa ngưỡng cho đợt 8 tệp

**Đồ án NT204 · CIC-IDS2017 Cleaned V3**

Đã so sánh **MLP tại epoch 7** và **Random Forest 30 cây** trên cùng **344.201 luồng validation**. Mỗi mô hình có hai ngưỡng đã khóa để chấm test ở Ngày 6. Chính sách mô phỏng IDS/IPS dùng ngưỡng Max F1 của MLP, **`0.5190425515174866`**, theo giá trị trong JSON. [Kế hoạch Ngày 5](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-5--so-sánh-trên-validation-và-chốt-ngưỡng) · [Báo cáo Ngày 4](Ngay_04_full_scope.md)

## 1. Đầu vào và cách chọn ngưỡng

1. Đọc điểm `p_attack` của hai mô hình từ Ngày 4. Sắp theo `(source_file, source_row)` và kiểm tra định danh, nhãn gốc và nhãn nhị phân khớp với phân vùng validation của Ngày 3. Tập này có **293.500 Benign**, **50.701 Attack**, đủ **14 nhãn Attack** và có bản ghi từ cả tám tệp. [Điểm MLP](../results/day4_mlp_full_scope_validation.parquet) · [Điểm Random Forest](../results/day4_rf_full_scope_validation.parquet)
2. Dùng quy tắc `p_attack >= threshold` để gán nhãn Attack. Tính F1 và recall cho lớp Attack, FPR trên lớp Benign và Average Precision (AP) trực tiếp từ điểm của từng mô hình. Ngưỡng **0,50** là mốc so sánh.
3. Quét toàn bộ ngưỡng phân biệt bằng `roc_curve(..., drop_intermediate=False)`. **Max F1** chọn F1 cao nhất. **Max recall với FPR ≤ 1%** chọn số luồng Attack phát hiện được lớn nhất trong ngân sách **2.935 ca báo nhầm**, tính từ `floor(293500 × 0,01)`. Khi nhiều ngưỡng cùng đạt giá trị tối ưu, chọn ngưỡng cao nhất.
4. Xuất bảng chỉ số chung và recall theo nhãn. Ghi hai ngưỡng vận hành, đường dẫn và SHA-256 của từng checkpoint, cùng quy tắc IDS/IPS vào JSON trước khi chấm test.

## 2. Kết quả validation

| Mô hình | Quy tắc | Ngưỡng hiển thị | F1 | Recall Attack | FPR | AP | TP | FP | FN | TN |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Ngưỡng 0,50 | 0,5000000000 | 0,985653 | 98,1046% | 0,1659% | 0,998766 | 49.740 | 487 | 961 | 293.013 |
| MLP | Max F1 | 0,5190425515 | 0,986095 | 98,0513% | 0,1411% | 0,998766 | 49.713 | 414 | 988 | 293.086 |
| MLP | Max recall với FPR ≤ 1% | 0,0703035742 | 0,969977 | 99,5030% | 0,9782% | 0,998766 | 50.449 | 2.871 | 252 | 290.629 |
| Random Forest 30 cây | Ngưỡng 0,50 | 0,5000000000 | 0,996075 | 99,3531% | 0,0235% | 0,999792 | 50.373 | 69 | 328 | 293.431 |
| Random Forest 30 cây | Max F1 | 0,4132370778 | 0,996315 | 99,4655% | 0,0348% | 0,999792 | 50.430 | 102 | 271 | 293.398 |
| Random Forest 30 cây | Max recall với FPR ≤ 1% | 0,0306147625 | 0,971814 | 99,9329% | 0,9898% | 0,999792 | 50.667 | 2.905 | 34 | 290.595 |

FP là luồng Benign bị báo nhầm. FN là luồng Attack bị bỏ sót. Các ngưỡng trong bảng được làm tròn để trình bày. Ngày 6 đọc trực tiếp giá trị đầy đủ trong JSON. [Bảng chỉ số validation](../results/day5_full_scope_validation_metrics.csv)

Tại Max F1, Random Forest giảm **312 ca báo nhầm** và **717 ca bỏ sót** so với MLP trên cùng tập validation. Khi đổi từ Max F1 sang ngưỡng ưu tiên recall, MLP phát hiện thêm **736 luồng Attack** với **2.457 ca báo nhầm** tăng thêm. Các số tương ứng của Random Forest là **237** và **2.803**. Cả hai ngưỡng ưu tiên recall đều đáp ứng ngân sách FPR trên validation.

### Recall theo nhãn Attack

Mỗi ô ghi **số luồng phát hiện / tổng số luồng validation của nhãn**. Cột « Ưu tiên recall » dùng ngưỡng Max recall với FPR ≤ 1%. Dấu **†** đánh dấu nhãn có cỡ mẫu rất nhỏ. Với nhãn vắng mặt trong tập đang chấm, quy ước hiển thị là `N/A (0 mẫu)`. [Bảng recall theo nhãn](../results/day5_full_scope_validation_recall_by_label.csv)

| Nhãn | MLP 0,50 | MLP Max F1 | MLP ưu tiên recall | RF 0,50 | RF Max F1 | RF ưu tiên recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bot | 96/205 | 96/205 | 172/205 | 101/205 | 125/205 | 182/205 |
| DDoS | 19.233/19.267 | 19.233/19.267 | 19.248/19.267 | 19.252/19.267 | 19.254/19.267 | 19.263/19.267 |
| DoS GoldenEye | 1.570/1.593 | 1.570/1.593 | 1.593/1.593 | 1.588/1.593 | 1.590/1.593 | 1.593/1.593 |
| DoS Hulk | 25.619/26.007 | 25.595/26.007 | 25.883/26.007 | 25.888/26.007 | 25.912/26.007 | 26.007/26.007 |
| DoS Slowhttptest | 737/745 | 734/745 | 739/745 | 738/745 | 738/745 | 745/745 |
| DoS slowloris | 816/820 | 816/820 | 818/820 | 818/820 | 819/820 | 820/820 |
| FTP-Patator | 911/919 | 911/919 | 915/919 | 915/919 | 915/919 | 918/919 |
| Heartbleed † | 1/2 | 1/2 | 1/2 | 1/2 | 2/2 | 2/2 |
| Infiltration † | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| PortScan | 279/286 | 279/286 | 283/286 | 283/286 | 283/286 | 286/286 |
| SSH-Patator | 456/493 | 456/493 | 459/493 | 455/493 | 457/493 | 492/493 |
| Web Attack - Brute Force | 19/251 | 19/251 | 236/251 | 235/251 | 235/251 | 250/251 |
| Web Attack - Sql Injection † | 0/3 | 0/3 | 2/3 | 0/3 | 0/3 | 2/3 |
| Web Attack - XSS | 3/107 | 3/107 | 100/107 | 99/107 | 100/107 | 104/107 |

**†** Kết quả của Heartbleed, Infiltration và Web Attack - Sql Injection chỉ mang tính minh họa vì validation có lần lượt **2**, **3** và **3** mẫu. Ở Max F1, MLP có recall chung **98,0513%**, trong khi riêng Web Attack - Brute Force và XSS phát hiện lần lượt **19/251** và **3/107** luồng. Ở ngưỡng ưu tiên recall, các số này tăng lên **236/251** và **100/107**, đi kèm mức báo nhầm cao hơn trong bảng chung.

## 3. Cấu hình đã khóa

| Mô hình | Ngưỡng chính Max F1 | Ngưỡng Max recall với FPR ≤ 1% |
| --- | ---: | ---: |
| MLP epoch 7 | `0.5190425515174866` | `0.07030357420444489` |
| Random Forest 30 cây | `0.413237077798277` | `0.030614762522506014` |

| Checkpoint | SHA-256 |
| --- | --- |
| [MLP epoch 7](../checkpoints/day4_mlp_full_scope.joblib) | `c12fe030ff045938c958325a7e5557ef5c9f6ea5bd93201d6647adcf6cf84edc` |
| [Random Forest 30 cây](../checkpoints/day4_rf_full_scope.joblib) | `5ab63d72c5d5fdd796c240d8a3ae1ea59404fe8098607f5c6075f63fe8e2ad9a` |

| Chế độ mô phỏng | `p_attack >= 0.5190425515174866` | `p_attack < 0.5190425515174866` |
| --- | --- | --- |
| IDS | Cảnh báo và cho qua | Cho qua |
| IPS | Drop mô phỏng | Cho qua |

Đã tính lại bốn ngưỡng bằng cách sắp điểm giảm dần và xét các nhóm điểm bằng nhau. Bốn ngưỡng, sáu dòng chỉ số và **84 dòng kiểm đếm theo nhãn** đều khớp với đầu ra đã lưu. SHA-256 tính lại của hai checkpoint khớp với JSON. [Cấu hình khóa](../results/day5_full_scope_locked_config.json)

## 4. Lệnh PowerShell đã chạy

Lệnh đọc phân vùng validation và hai tệp điểm Ngày 4, rồi ghi ba đầu ra Ngày 5 cho đợt 8 tệp. Chạy từ thư mục gốc `AI`. Lệnh tái lập bên dưới bổ sung `$OutputEncoding` để PowerShell truyền nguyên dấu tiếng Việt sang Python.

<details>
<summary>Lệnh so sánh validation và lưu cấu hình khóa</summary>

```powershell
Set-Location -LiteralPath 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

@'
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_curve

results = Path("results")
dataset = "data/cicids2017_full_scope_split.parquet"
ids = ["source_file", "source_row"]
metadata = [*ids, "Label", "target"]

attack_labels = [
    "Bot", "DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest",
    "DoS slowloris", "FTP-Patator", "Heartbleed", "Infiltration",
    "PortScan", "SSH-Patator", "Web Attack - Brute Force",
    "Web Attack - Sql Injection", "Web Attack - XSS",
]
rare = {"Heartbleed", "Infiltration", "Web Attack - Sql Injection"}

with duckdb.connect(":memory:") as db:
    validation = db.execute("""
        SELECT source_file, source_row, Label, target
        FROM read_parquet(?)
        WHERE split = 'validation'
        ORDER BY source_file, source_row
    """, [dataset]).fetchdf()

assert len(validation) == 344_201
assert validation["source_file"].nunique() == 8
assert not validation.duplicated(ids).any()

y = validation["target"].to_numpy()
attack, benign = y == 1, y == 0
n_attack, n_benign = int(attack.sum()), int(benign.sum())
assert (n_attack, n_benign) == (50_701, 293_500)
assert set(validation.loc[attack, "Label"]).issubset(attack_labels)
max_fp = n_benign // 100

primary = "Max F1"
recall_rule = "Max recall @ FPR <= 1%"
config = {
    "dataset": dataset,
    "threshold_selection_split": "validation",
    "validation_rows": len(validation),
    "decision_rule": "p_attack >= threshold",
    "primary_threshold_rule": primary,
    "models": {},
    "demo": {
        "model": "MLP",
        "threshold_rule": primary,
        "IDS": {"above_or_at_threshold": "Alert and Allow", "below_threshold": "Allow"},
        "IPS": {"above_or_at_threshold": "Drop", "below_threshold": "Allow"},
    },
}

metrics, by_label = [], []
for name, stem in {
    "MLP": "day4_mlp_full_scope",
    "Random Forest": "day4_rf_full_scope",
}.items():
    scores_path = results / f"{stem}_validation.parquet"
    checkpoint = Path("checkpoints") / f"{stem}.joblib"
    scores = pd.read_parquet(scores_path).sort_values(ids).reset_index(drop=True)
    pd.testing.assert_frame_equal(scores[metadata], validation)

    p = scores["p_attack"].to_numpy(dtype=float)
    assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()
    ap = average_precision_score(y, p)

    fpr, recall, thresholds = roc_curve(y, p, drop_intermediate=False)
    fp_count = np.rint(fpr * n_benign).astype(int)
    tp_count = np.rint(recall * n_attack).astype(int)
    f1 = 2 * tp_count / (n_attack + tp_count + fp_count)
    eligible = np.flatnonzero(fp_count <= max_fp)

    # ROC thresholds are in descending order, so argmax keeps the highest tie.
    selected = {
        primary: float(thresholds[np.argmax(f1)]),
        recall_rule: float(thresholds[eligible[np.argmax(tp_count[eligible])]]),
    }
    assert all(np.isfinite(threshold) for threshold in selected.values())

    with checkpoint.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    config["models"][name] = {
        "checkpoint": checkpoint.as_posix(),
        "sha256": digest,
        "validation_scores": scores_path.as_posix(),
        "thresholds": selected,
    }

    for rule, threshold in {"Threshold 0.50": 0.5, **selected}.items():
        flagged = p >= threshold
        tp = int((flagged & attack).sum())
        fp = int((flagged & benign).sum())
        if rule == recall_rule:
            assert fp <= max_fp

        metrics.append({
            "model": name, "rule": rule, "threshold": threshold,
            "F1": 2 * tp / (n_attack + tp + fp),
            "recall": tp / n_attack, "FPR": fp / n_benign, "AP": ap,
            "TP": tp, "FP": fp, "FN": n_attack - tp, "TN": n_benign - fp,
        })

        for label in attack_labels:
            mask = attack & validation["Label"].eq(label).to_numpy()
            count = int(mask.sum())
            detected = int((flagged & mask).sum())
            by_label.append({
                "model": name, "rule": rule, "label": label,
                "detected": detected, "flows": count,
                "recall": detected / count if count else "N/A (0 mẫu)",
                "note": "Chỉ mang tính minh họa vì cỡ mẫu nhỏ" if label in rare else "",
            })

table = pd.DataFrame(metrics)
table.to_csv(results / "day5_full_scope_validation_metrics.csv", index=False)
pd.DataFrame(by_label).to_csv(
    results / "day5_full_scope_validation_recall_by_label.csv",
    index=False, encoding="utf-8-sig",
)
lock_path = results / "day5_full_scope_locked_config.json"
lock_path.write_text(
    json.dumps(config, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
    encoding="utf-8",
)

print(f"Validation: {len(validation)} flows | Benign={n_benign} | Attack={n_attack}")
print(f"FPR budget: {max_fp} false positives")
columns = ["model", "rule", "threshold", "F1", "recall", "FPR", "AP", "FP", "FN"]
print(table[columns].to_string(index=False, formatters={
    "threshold": "{:.10f}".format, "F1": "{:.6f}".format,
    "recall": "{:.4%}".format, "FPR": "{:.4%}".format, "AP": "{:.6f}".format,
}))
print(f"OK: locked validation thresholds and checkpoint hashes in {lock_path}")
'@ | python -B -X utf8 -

if ($LASTEXITCODE -ne 0) { throw 'Ngày 5 thất bại. Xem lỗi ở trên.' }
```

</details>

Lượt chạy ghi `Validation: 344201 flows | Benign=293500 | Attack=50701`, `FPR budget: 2935 false positives` và xác nhận `OK: locked validation thresholds and checkpoint hashes`. CSV recall của lượt chạy gốc có dấu `?` thay một số ký tự tiếng Việt trong cột `note` ở 18 dòng nhãn hiếm. Các số đếm, recall và JSON khóa được đối chiếu nguyên vẹn. Bảng trong báo cáo ghi chú cỡ mẫu đầy đủ.

## 5. Đầu ra và bàn giao Ngày 6

| Tệp | Nội dung |
| --- | --- |
| [day5_full_scope_validation_metrics.csv](../results/day5_full_scope_validation_metrics.csv) | Sáu dòng chỉ số tại ngưỡng 0,50 và hai ngưỡng đã chọn cho từng mô hình. |
| [day5_full_scope_validation_recall_by_label.csv](../results/day5_full_scope_validation_recall_by_label.csv) | Số luồng phát hiện, mẫu số và recall của đủ 14 nhãn Attack theo từng mô hình và quy tắc. |
| [day5_full_scope_locked_config.json](../results/day5_full_scope_locked_config.json) | Đường dẫn dữ liệu, checkpoint, SHA-256, bốn ngưỡng đầy đủ và quy tắc mô phỏng IDS/IPS. |

Ngày 6 đối chiếu SHA-256 của hai checkpoint, chấm trên **346.831 luồng test** theo cấu hình đã khóa, đo độ trễ và xuất điểm MLP để phát lại ở Ngày 7. [Kế hoạch Ngày 6](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-6--chấm-test-đo-độ-trễ-recall-theo-nhãn-có-cảnh-báo-cỡ-mẫu)
