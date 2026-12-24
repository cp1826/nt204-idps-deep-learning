# Ngày 6 · Chấm test và đo độ trễ suy luận trên 8 tệp

**Đồ án NT204 · CIC-IDS2017 Cleaned V3**

Đã chấm **MLP epoch 7** và **Random Forest 30 cây** trên cùng **346.831 luồng test**, đo độ trễ suy luận và phân tích bốn ca lỗi của MLP tại ngưỡng dùng cho mô phỏng. Tại Max F1, Random Forest đạt **F1 0,996105** và MLP đạt **0,986655**. MLP có p95 suy luận **0,1165 ms/luồng**, so với **1,6728 ms/luồng** của Random Forest trong phép đo batch size 1. [Kế hoạch Ngày 6](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-6--chấm-test-đo-độ-trễ-recall-theo-nhãn-có-cảnh-báo-cỡ-mẫu) · [Báo cáo Ngày 5](Ngay_05_full_scope.md)

## 1. Phân vùng và các bước thực hiện

1. Đọc [JSON khóa Ngày 5](../results/day5_full_scope_locked_config.json) và kiểm tra SHA-256 của hai checkpoint. Lấy đúng phân vùng `split = 'test'` từ Parquet 8 tệp, sắp theo `(source_file, source_row)` và kiểm tra định danh duy nhất. Test có **296.144 Benign** và **50.687 Attack** (**14,61%**). [Báo cáo Ngày 3](Ngay_03_full_scope.md)
2. Cả hai mô hình dùng 77 đặc trưng đã clip và ép sang `float32`. MLP áp dụng thêm `StandardScaler` của train đã lưu trong checkpoint. Tính `p_attack`, áp dụng quy tắc `p_attack >= threshold` và đọc nguyên hai ngưỡng của mỗi mô hình từ JSON. Xuất ma trận nhầm lẫn, chỉ số, đường Precision–Recall, recall theo nhãn và điểm MLP.
3. Đo độ trễ `predict_proba` ở batch size 1 trên cùng mẫu test và cùng thiết lập CPU. Ghi p50 và p95 theo mili giây mỗi luồng.
4. Đọc điểm MLP đã lưu, áp dụng ngưỡng Max F1, đối chiếu số FP/FN với bảng chỉ số và nối bốn ca lỗi với đặc trưng của đúng bản ghi trong Parquet test.

## 2. Kết quả trên test

Trong các bảng dưới đây, **Ưu tiên recall** là ngưỡng tối đa hóa recall với FPR ≤ 1% **trên validation**. Trên test, FPR là tỷ lệ báo nhầm đo được tại ngưỡng đã khóa.

| Mô hình | Ngưỡng | TN | FP | FN | TP |
| --- | --- | ---: | ---: | ---: | ---: |
| MLP | Max F1 | 295.727 | 417 | 929 | 49.758 |
| MLP | Ưu tiên recall | 293.335 | 2.809 | 243 | 50.444 |
| Random Forest 30 cây | Max F1 | 296.055 | 89 | 305 | 50.382 |
| Random Forest 30 cây | Ưu tiên recall | 293.049 | 3.095 | 22 | 50.665 |

| Mô hình | Ngưỡng | Precision | Recall | F1 | FPR test | ROC-AUC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Max F1 | 99,1689% | 98,1672% | 0,986655 | 0,1408% | 0,999774 | 0,998940 |
| MLP | Ưu tiên recall | 94,7252% | 99,5206% | 0,970637 | 0,9485% | 0,999774 | 0,998940 |
| Random Forest 30 cây | Max F1 | 99,8237% | 99,3983% | 0,996105 | 0,0301% | 0,999956 | 0,999841 |
| Random Forest 30 cây | Ưu tiên recall | 94,2429% | 99,9566% | 0,970157 | 1,0451% | 0,999956 | 0,999841 |

Mỗi dòng có **TN + FP = 296.144** và **TP + FN = 50.687**. Ở Max F1, Random Forest giảm **328 ca báo nhầm** và **624 ca bỏ sót** so với MLP. Khi chuyển từ Max F1 sang ngưỡng ưu tiên recall, MLP phát hiện thêm **686** luồng Attack và báo nhầm thêm **2.392** luồng Benign. Random Forest phát hiện thêm **283** luồng Attack và báo nhầm thêm **3.006** luồng Benign. [CSV chỉ số test](../results/day6_full_scope_test_metrics.csv)

FPR của Random Forest ở ngưỡng ưu tiên recall là **0,9898% trên validation** và **1,0451% trên test**, tương ứng **3.095/296.144 Benign** bị báo nhầm ở test. Đây là kết quả đo của cùng ngưỡng đã khóa trên hai phân vùng. [Bảng validation Ngày 5](../results/day5_full_scope_validation_metrics.csv) · [Chỉ số test](../results/day6_full_scope_test_metrics.csv)

![Đường Precision–Recall của MLP và Random Forest trên test 8 tệp](../results/day6_full_scope_test_pr_curve.png)

ROC-AUC và AP tính từ toàn bộ điểm dự đoán của từng mô hình trên test. AP lần lượt đạt **0,998940** cho MLP và **0,999841** cho Random Forest. [Biểu đồ Precision–Recall](../results/day6_full_scope_test_pr_curve.png)

## 3. Recall theo 14 nhãn Attack

Mỗi ô ghi **recall (số phát hiện / số mẫu test của nhãn)**. Dấu **†** đánh dấu Heartbleed, Infiltration và Web Attack - Sql Injection. Kết quả của ba nhãn này chỉ mang tính minh họa vì test có lần lượt **2, 2 và 3 mẫu**. Quy ước với nhãn vắng mặt là `N/A (0 mẫu)`. [CSV recall theo nhãn](../results/day6_full_scope_test_recall_by_label.csv)

| Nhãn | MLP Max F1 | MLP ưu tiên recall | RF Max F1 | RF ưu tiên recall |
| --- | ---: | ---: | ---: | ---: |
| Bot | 50,70% (109/215) | 89,77% (193/215) | 60,47% (130/215) | 93,02% (200/215) |
| DDoS | 99,85% (19.507/19.537) | 99,93% (19.524/19.537) | 99,94% (19.526/19.537) | 99,99% (19.535/19.537) |
| DoS GoldenEye | 98,70% (1.516/1.536) | 99,87% (1.534/1.536) | 99,93% (1.535/1.536) | 100,00% (1.536/1.536) |
| DoS Hulk | 98,48% (25.492/25.886) | 99,51% (25.760/25.886) | 99,54% (25.767/25.886) | 100,00% (25.886/25.886) |
| DoS Slowhttptest | 98,72% (773/783) | 99,11% (776/783) | 99,23% (777/783) | 99,87% (782/783) |
| DoS slowloris | 99,49% (786/790) | 99,87% (789/790) | 99,62% (787/790) | 100,00% (790/790) |
| FTP-Patator | 99,41% (836/841) | 99,88% (840/841) | 99,64% (838/841) | 100,00% (841/841) |
| Heartbleed † | 100,00% (2/2) | 100,00% (2/2) | 100,00% (2/2) | 100,00% (2/2) |
| Infiltration † | 0,00% (0/2) | 0,00% (0/2) | 50,00% (1/2) | 100,00% (2/2) |
| PortScan | 96,14% (274/285) | 97,54% (278/285) | 98,25% (280/285) | 99,30% (283/285) |
| SSH-Patator | 91,35% (433/474) | 92,41% (438/474) | 91,35% (433/474) | 99,79% (473/474) |
| Web Attack - Brute Force | 12,12% (28/231) | 90,91% (210/231) | 90,48% (209/231) | 100,00% (231/231) |
| Web Attack - Sql Injection † | 0,00% (0/3) | 33,33% (1/3) | 33,33% (1/3) | 100,00% (3/3) |
| Web Attack - XSS | 1,96% (2/102) | 97,06% (99/102) | 94,12% (96/102) | 99,02% (101/102) |

Tại ngưỡng Max F1, MLP có recall tổng **98,1672%**, trong khi Web Attack - Brute Force đạt **28/231** và XSS đạt **2/102**. Ở ngưỡng ưu tiên recall, hai nhãn này lần lượt tăng lên **210/231** và **99/102**, cùng với mức tăng FP đã ghi ở bảng chung. Các kết quả theo nhãn cho thấy cần đọc recall tổng cùng phân bố lỗi theo họ tấn công. [CSV recall theo nhãn](../results/day6_full_scope_test_recall_by_label.csv)

## 4. Độ trễ suy luận p50/p95

Lấy 1.100 luồng test theo thứ tự xác định từ mã bản ghi và seed `42`, dùng **100 lượt làm nóng** và **1.000 lượt đo** trên mỗi mô hình. Hai lượt sử dụng cùng CPU Intel được ghi trong CSV, scikit-learn **1.9.1**, batch size **1** và **một luồng CPU**. Bộ đếm thời gian bao quanh lời gọi `predict_proba` trên đầu vào đã được chuẩn bị. [Mã đo độ trễ](../experiment/benchmark_inference_full_scope.py) · [CSV độ trễ](../results/day6_full_scope_inference_latency.csv)

| Mô hình | Lượt đo | p50 (ms/luồng) | p95 (ms/luồng) |
| --- | ---: | ---: | ---: |
| MLP | 1.000 | 0,09075 | 0,116515 |
| Random Forest 30 cây | 1.000 | 1,34735 | 1,672800 |

Trong phép đo này, độ trễ Random Forest gấp khoảng **14,85 lần ở p50** và **14,36 lần ở p95** so với MLP. Phạm vi đo là suy luận mô hình. Ngày 7 đo riêng thời gian áp dụng quy tắc cảnh báo hoặc Drop lên điểm đã có.

## 5. Phân tích bốn ca FP/FN của MLP

Tại ngưỡng Max F1 **`0.5190425515174866`**, MLP có **417 FP** và **929 FN**. Năm nhãn có nhiều FN nhất chiếm **844/929** lượt bỏ sót. Bảng dưới ghi cả số lỗi và tỷ lệ bỏ sót trong từng nhãn. [CSV chỉ số test](../results/day6_full_scope_test_metrics.csv) · [CSV recall theo nhãn](../results/day6_full_scope_test_recall_by_label.csv)

| Nhãn | FN / tổng mẫu test | Tỷ lệ bỏ sót |
| --- | ---: | ---: |
| DoS Hulk | 394/25.886 | 1,52% |
| Web Attack - Brute Force | 203/231 | 87,88% |
| Bot | 106/215 | 49,30% |
| Web Attack - XSS | 100/102 | 98,04% |
| SSH-Patator | 41/474 | 8,65% |

Chọn hai FP theo khoảng cách đến ngưỡng và điểm cao nhất. Với FN, chọn ca sát ngưỡng nhất của DoS Hulk, nhãn đóng góp nhiều FN nhất, và ca có điểm thấp nhất toàn bộ tập FN. Tên tệp dưới đây lược hậu tố `-no-metadata.parquet`. Cột thời lượng ghi giá trị `Flow Duration` lấy từ Parquet. [CSV bốn ca lỗi](../results/day6_full_scope_mlp_error_examples.csv)

| Ca | Tệp · dòng nguồn | Nhãn thật | Điểm Attack | Điểm trừ ngưỡng | Flow Duration | Gói đi/về |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| FP sát ngưỡng | Benign-Monday · 332079 | Benign | 0,520322025 | +0,001279473 | 6.458 | 3/1 |
| FP điểm cao nhất | DoS-Wednesday · 24772 | Benign | 0,999998331 | +0,480955780 | 3 | 2/0 |
| FN DoS Hulk sát ngưỡng | DoS-Wednesday · 252838 | DoS Hulk | 0,519031882 | −0,000010669 | 8.018 | 3/1 |
| FN điểm thấp nhất | Portscan-Friday · 101919 | PortScan | ≈ 3,62 × 10⁻¹⁵ | −0,519042552 | 161 | 1/1 |

- **Hai ca sát ngưỡng** cùng có 3 gói đi và 1 gói về. Ca Benign ở phía cảnh báo với chênh lệch **+0,001279473**. Ca DoS Hulk ở phía cho qua với chênh lệch **−0,000010669**. Đây là các ví dụ về quyết định nhạy với vị trí ngưỡng.
- **FP điểm cao nhất** có 2 gói đi, 0 gói về và `Flow Bytes/s` ghi **930.000.000**. Điểm **0,999998331** là ví dụ báo nhầm cách xa biên quyết định. Có thể dùng đúng luồng Benign này để minh họa Drop nhầm ở Ngày 7.
- **FN điểm thấp nhất** là PortScan với 1 gói đi và 1 gói về. Điểm thực khoảng **3,62 × 10⁻¹⁵**, hiển thị thành `0.000000000` trong log do làm tròn. Ca này nằm dưới cả hai ngưỡng đã khóa của MLP.

Các đặc trưng trên mô tả từng bản ghi và hỗ trợ đối chiếu ca lỗi. Kết luận về đặc trưng nào chi phối dự đoán cần phép phân tích riêng. [CSV bốn ca lỗi](../results/day6_full_scope_mlp_error_examples.csv)

## 6. Lệnh PowerShell đã chạy

Hai script dành cho đợt 8 tệp đọc JSON `day5_full_scope_locked_config.json` và xuất tệp có tiền tố `day6_full_scope_`. Chạy từ thư mục gốc `AI`.

```powershell
Set-Location -LiteralPath 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

python -B -X utf8 -u .\experiment\evaluate_test_full_scope.py 2>&1 |
    Tee-Object -FilePath .\results\day6_full_scope_test_run.txt
if ($LASTEXITCODE -ne 0) { throw 'Chấm test Ngày 6 thất bại. Xem lỗi ở trên.' }

python -B -X utf8 -u .\experiment\benchmark_inference_full_scope.py
if ($LASTEXITCODE -ne 0) { throw 'Đo độ trễ thất bại.' }
```

<details>
<summary>Lệnh trích bốn ca FP/FN của MLP</summary>

```powershell
@'
import json
from pathlib import Path

import duckdb
import pandas as pd

results = Path("results")
lock = json.loads((results / "day5_full_scope_locked_config.json").read_text(encoding="utf-8"))
rule = lock["primary_threshold_rule"]
threshold = lock["models"]["MLP"]["thresholds"][rule]

ids = ["source_file", "source_row"]
scores = pd.read_parquet(results / "day6_full_scope_mlp_test.parquet")
assert len(scores) == 346_831 and not scores.duplicated(ids).any()

attack = scores["target"].eq(1)
flagged = scores["p_attack"].ge(threshold)
fp = scores.loc[~attack & flagged].copy()
fn = scores.loc[attack & ~flagged].copy()

metrics = pd.read_csv(results / "day6_full_scope_test_metrics.csv")
reference = metrics.loc[metrics["model"].eq("MLP") & metrics["rule"].eq(rule)]
assert len(reference) == 1
assert (len(fp), len(fn)) == (int(reference.iloc[0]["FP"]), int(reference.iloc[0]["FN"]))

misses_by_label = (
    scores.loc[attack].assign(missed=~flagged[attack])
    .groupby("Label", as_index=False)
    .agg(flows=("target", "size"), missed=("missed", "sum"))
    .sort_values(["missed", "Label"], ascending=[False, True])
)
top_label = misses_by_label.iloc[0]["Label"]

def pick(frame, example, highest):
    return (
        frame.sort_values(["p_attack", *ids], ascending=[not highest, True, True])
        .head(1).assign(example=example)
    )

cases = pd.concat([
    pick(fp, "FP closest to threshold", highest=False),
    pick(fp, "FP highest score", highest=True),
    pick(fn.loc[fn["Label"].eq(top_label)], "FN closest to threshold in top missed label", highest=True),
    pick(fn, "FN lowest score", highest=False),
], ignore_index=True)
cases["case_order"] = range(1, len(cases) + 1)
cases["threshold"] = threshold
cases["score_minus_threshold"] = cases["p_attack"].astype(float) - threshold

with duckdb.connect(":memory:") as db:
    db.register("selected_cases", cases)
    examples = db.execute("""
        SELECT c.*, t."Flow Duration", t."Total Fwd Packets",
               t."Total Backward Packets", t."Flow Bytes/s", t."Flow Packets/s"
        FROM selected_cases AS c
        JOIN read_parquet(?) AS t USING (source_file, source_row)
        WHERE t.split = 'test' AND c.Label = t.Label AND c.target = t.target
        ORDER BY c.case_order
    """, [lock["dataset"]]).fetchdf()

assert len(examples) == 4
output = results / "day6_full_scope_mlp_error_examples.csv"
examples.to_csv(output, index=False, encoding="utf-8-sig")

print(f"MLP {rule} | threshold={threshold:.17g} | FP={len(fp)} | FN={len(fn)}")
print("\nTop 5 attack labels by missed flows:")
print(misses_by_label.head(5).to_string(index=False))
print("\nSelected examples:")
columns = ["example", "source_file", "source_row", "Label", "p_attack", "score_minus_threshold"]
print(examples[columns].to_string(index=False, float_format=lambda x: f"{x:.9f}"))
print(f"OK: four MLP error examples saved to {output}")
'@ | python -B -X utf8 -

if ($LASTEXITCODE -ne 0) { throw 'Trích ca lỗi MLP thất bại.' }
```

</details>

## 7. Kiểm tra đầu ra và bàn giao Ngày 7

Đã tính lại dự đoán từ hai checkpoint đã khóa và kiểm tra **bốn dòng chỉ số**, **56 dòng recall theo nhãn**, biểu đồ PR và **346.831 dòng điểm MLP**. Đã đối chiếu bảng độ trễ với thiết lập đo trong mã và xác nhận bốn ca FP/FN cùng đặc trưng khớp với các dòng test.

| Tệp | Nội dung |
| --- | --- |
| [evaluate_test_full_scope.py](../experiment/evaluate_test_full_scope.py) · [Nhật ký test](../results/day6_full_scope_test_run.txt) | Chấm tập test theo ngưỡng khóa và lưu kết quả. |
| [day6_full_scope_test_metrics.csv](../results/day6_full_scope_test_metrics.csv) | Ma trận nhầm lẫn và chỉ số của hai mô hình tại hai ngưỡng. |
| [day6_full_scope_test_recall_by_label.csv](../results/day6_full_scope_test_recall_by_label.csv) | Recall, số phát hiện, số bỏ sót và mẫu số cho 14 nhãn Attack. |
| [day6_full_scope_test_pr_curve.png](../results/day6_full_scope_test_pr_curve.png) | Đường Precision–Recall của hai mô hình. |
| [benchmark_inference_full_scope.py](../experiment/benchmark_inference_full_scope.py) · [CSV độ trễ](../results/day6_full_scope_inference_latency.csv) | Điều kiện đo và độ trễ p50/p95 của từng mô hình. |
| [day6_full_scope_mlp_error_examples.csv](../results/day6_full_scope_mlp_error_examples.csv) | Bốn ca FP/FN kèm định danh, điểm, ngưỡng và đặc trưng. |
| [day6_full_scope_mlp_test.parquet](../results/day6_full_scope_mlp_test.parquet) | Điểm MLP và nhãn thật của từng luồng dùng để phát lại ở Ngày 7. |

Ngày 7 dùng toàn bộ điểm trong Parquet MLP và ngưỡng **`0.5190425515174866`** từ [JSON khóa](../results/day5_full_scope_locked_config.json). Các số đối chiếu dự kiến từ ma trận nhầm lẫn MLP là **50.175** lượt cảnh báo IDS, hoặc **50.175** lượt Drop IPS gồm **49.758 Attack** và **417 Benign**. Tỷ lệ đối chiếu của IPS là **98,1672%** Attack bị Drop và **0,1408%** Benign bị Drop. [Kế hoạch Ngày 7](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-7--mô-phỏng-hai-chế-độ-ids-và-ips-trên-test-đầy-đủ)
