"""Summarize the saved Day 8 experiments and refresh the survey synthesis."""

import json
import re

import pandas as pd

from training_protocol import ROOT


RESULTS = ROOT / "results"
REPORT = ROOT / "report" / "Ngay_08_full_scope.md"
SURVEY = ROOT / "survey" / "ma_tran_khao_sat.md"
MAX_F1 = "Max F1"
PRIORITY_RECALL = "Max recall @ FPR <= 1%"


def number(value):
    return f"{int(value):,}".replace(",", ".")


def decimal(value, digits):
    return f"{value:.{digits}f}".replace(".", ",")


def percent(value, digits=4):
    return f"{decimal(100 * value, digits)}%"


def count_rate(hits, total, rate):
    return f"{percent(rate)} ({number(hits)}/{number(total)})"


def metric_table(frame, split="test"):
    has_auc = "ROC_AUC" in frame.columns
    ranking_name = "ROC-AUC | AP" if has_auc else "AP"
    lines = [
        f"| Mô hình | Ngưỡng | F1 | Recall Attack | FPR {split} | {ranking_name} | FP | FN |",
        "| --- | --- | " + " | ".join(["---:"] * (7 if has_auc else 6)) + " |",
    ]
    for row in frame.reset_index().itertuples(index=False):
        rule = {MAX_F1: "Max F1", PRIORITY_RECALL: "Ưu tiên recall", "Threshold 0.50": "0,50"}[row.rule]
        ranking = f"{decimal(row.ROC_AUC, 6)} | {decimal(row.AP, 4)}" if has_auc else decimal(row.AP, 6)
        lines.append(
            f"| {row.model} | {rule} | {decimal(row.F1, 6)} | {percent(row.recall)} | "
            f"{percent(row.FPR)} | {ranking} | {number(row.FP)} | {number(row.FN)} |"
        )
    return "\n".join(lines)


def comparison_table(frame, new_name, rule=MAX_F1):
    display_groups = {"All Attack": "Toàn bộ Attack", "Other Attack": "Attack ngoài DoS/DDoS"}
    lines = [
        f"| Mô hình | Nhóm | Chỉ số | Đầy đủ (Ngày 6) | {new_name} | Chênh lệch (điểm %) |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for row in frame.xs(rule, level="rule").reset_index().itertuples(index=False):
        group = display_groups.get(row.group, row.group)
        before = count_rate(row.day6_numerator, row.day6_denominator, row.day6_rate)
        after = count_rate(row.day8_numerator, row.day8_denominator, row.day8_rate)
        delta = f"{row.delta_percentage_points:+.4f}".replace(".", ",")
        lines.append(f"| {row.model} | {group} | {row.metric} | {before} | {after} | {delta} |")
    return "\n".join(lines)


def training_log_value(filename, pattern):
    data = (RESULTS / filename).read_bytes()
    codec = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    match = re.search(pattern, data.decode(codec))
    if match is None:
        raise ValueError(f"Could not find {pattern!r} in {filename}")
    return match.group(1)


def update_survey(text, friday_comparison):
    ddos = friday_comparison.loc["Random Forest", MAX_F1, "DDoS"]
    finding_pattern = (
        r"Trong đợt tám tệp, recall DDoS của RF tại Max F1 giảm từ \*\*\d+,\d+%\*\* "
        r"trên test chia theo nhóm xuống \*\*\d+,\d+%\*\* khi giữ riêng ba tệp Friday\."
    )
    finding = (
        f"Trong đợt tám tệp, recall DDoS của RF tại Max F1 giảm từ **{percent(ddos.day6_rate)}** "
        f"trên test chia theo nhóm xuống **{percent(ddos.day8_rate)}** khi giữ riêng ba tệp Friday."
    )
    survey, matches = re.subn(finding_pattern, finding, text)
    if matches != 1:
        raise ValueError("The Friday paragraph in the survey has changed; review it before updating")
    return survey


def make_report():
    baseline = pd.read_csv(RESULTS / "day6_full_scope_test_metrics.csv").set_index(["model", "rule"])
    latency = pd.read_csv(RESULTS / "day6_full_scope_inference_latency.csv").set_index("model")
    replay = pd.read_csv(RESULTS / "day7_full_scope_replay_summary.csv").set_index("mode")
    audit = json.loads((RESULTS / "day8_friday_split_audit.json").read_text(encoding="utf-8"))
    friday = pd.read_csv(RESULTS / "day8_friday_test_metrics.csv").set_index(["model", "rule"])
    ablation = pd.read_csv(RESULTS / "day8_dos_ablation_test_metrics.csv").set_index(["model", "rule"])
    compare_friday = pd.read_csv(RESULTS / "day8_friday_test_comparison.csv").set_index(["model", "rule", "group"])
    compare_ablation = pd.read_csv(RESULTS / "day8_dos_ablation_test_comparison.csv").set_index(["model", "rule", "group"])
    friday_validation = pd.read_csv(RESULTS / "day8_friday_validation_metrics.csv").set_index(["model", "rule"])
    ablation_validation = pd.read_csv(RESULTS / "day8_dos_ablation_validation_metrics.csv").set_index(["model", "rule"])
    assert len(baseline) == len(friday) == len(ablation) == 4
    assert len(compare_friday) == len(compare_ablation) == 16
    assert compare_ablation["day6_denominator"].eq(compare_ablation["day8_denominator"]).all()

    base_mlp, base_rf = baseline.loc["MLP", MAX_F1], baseline.loc["Random Forest", MAX_F1]
    ids, ips = replay.loc["IDS"], replay.loc["IPS"]
    assert ids.alerts == ips.drops and ips.attack_drops == base_mlp.TP and ips.benign_drops == base_mlp.FP
    assert abs(ips.attack_drop_rate - base_mlp.recall) < 1e-12
    assert abs(ips.benign_drop_rate - base_mlp.FPR) < 1e-12
    friday_mlp, friday_rf = friday.loc["MLP", MAX_F1], friday.loc["Random Forest", MAX_F1]
    friday_rf_recall = friday.loc["Random Forest", PRIORITY_RECALL]
    other_mlp = compare_ablation.loc["MLP", MAX_F1, "Other Attack"]
    other_rf = compare_ablation.loc["Random Forest", MAX_F1, "Other Attack"]
    dos_mlp = compare_ablation.loc["MLP", MAX_F1, "DoS/DDoS"]
    dos_rf = compare_ablation.loc["Random Forest", MAX_F1, "DoS/DDoS"]
    counts = {split: rows for split, rows, _, _ in audit["split_rows"]}
    raw = {(reason, split): count for reason, split, count in audit["raw_removals"]}
    splits = ("train", "validation")
    raw_overlap = [raw.get(("raw_friday_overlap", split), 0) for split in splits]
    raw_mixed = [raw.get(("raw_mixed_development_labels", split), 0) for split in splits]
    input_removed = [sum(row["removed"][split] for row in audit["input_vector_audit"]) for split in splits]
    removal_rows = [
        ("Trùng vector gốc với Friday", raw_overlap),
        ("Nhóm vector gốc mâu thuẫn nhãn trong Monday–Thursday", raw_mixed),
        ("Lọc ở đầu vào RF/MLP sau clip và chuẩn hóa", input_removed),
    ]
    removed_by_split = [sum(values) for values in zip(raw_overlap, raw_mixed, input_removed, strict=True)]
    assert sum(removed_by_split) == audit["excluded_rows"]
    removal_rows.append(("**Tổng**", removed_by_split))
    removal_table = "\n".join(
        f"| {reason} | {number(removed[0])} | {number(removed[1])} | {number(sum(removed))} |"
        for reason, removed in removal_rows
    )
    splits_table = "\n".join(
        f"| {split} | {number(total)} | {number(benign)} | {number(attack)} |"
        for split, total, benign, attack in sorted(
            audit["split_rows"], key=lambda row: ("train", "validation", "test").index(row[0])
        )
    )
    final_inputs = audit["input_vector_audit"][-2:]
    assert len(final_inputs) == 2 and all(not row["shared_vectors"] for row in final_inputs)
    assert audit["shared_raw_groups"] == 0 and counts["test"] == sum(audit["friday_source_rows"].values())
    friday_epoch = training_log_value("day8_friday_mlp_training.txt", r"Best epoch=(\d+)")
    ablation_epoch = training_log_value("day8_dos_ablation_mlp_training.txt", r"Best epoch=(\d+)")
    friday_rf_time = float(training_log_value("day8_friday_rf_training.txt", r"Training time=([\d.]+)s"))
    ablation_rf_time = float(training_log_value("day8_dos_ablation_rf_training.txt", r"Training time=([\d.]+)s"))
    training_rows = []
    lock_rows = []
    for title, stem, best_epoch, rf_time, val, benign in (
        ("Friday", "day8_friday", friday_epoch, friday_rf_time, friday_validation, 268_789),
        ("Ablation", "day8_dos_ablation", ablation_epoch, ablation_rf_time, ablation_validation, 293_500),
    ):
        actual_train = int(training_log_value(f"{stem}_mlp_training.txt", r"train: X=\((\d+), 77\)"))
        actual_val = int(training_log_value(f"{stem}_mlp_training.txt", r"validation: X=\((\d+), 77\)"))
        mlp_stopped = training_log_value(f"{stem}_mlp_training.txt", r"(?m)^Epoch (\d+)[^\n]*\nBest epoch=")
        mlp_loss = float(training_log_value(f"{stem}_mlp_training.txt", r"validation log loss=([\d.]+)"))
        mlp_time = float(training_log_value(f"{stem}_mlp_training.txt", r"elapsed=([\d.]+)s"))
        training_rows.extend([
            f"| {title} | MLP | {number(actual_train)} | {number(actual_val)} | Epoch {int(best_epoch)} "
            f"(dừng ở {int(mlp_stopped)}), log loss {decimal(mlp_loss, 5)} | {decimal(mlp_time, 1)} giây |",
            f"| {title} | Random Forest | {number(actual_train)} | {number(actual_val)} | 30 cây | {decimal(rf_time, 1)} giây |",
        ])
        config = json.loads((RESULTS / f"{stem}_locked_config.json").read_text(encoding="utf-8"))
        assert config["validation_rows"] == actual_val and config["threshold_selection_split"] == "validation"
        for model, key in [("MLP", "mlp"), ("Random Forest", "rf")]:
            model_settings = config["models"][model]
            thresholds = model_settings["thresholds"]
            assert model_settings["checkpoint"] == f"checkpoints/{stem}_{key}.joblib"
            assert val.loc[model, PRIORITY_RECALL]["FP"] <= benign // 100
            for rule in (MAX_F1, PRIORITY_RECALL):
                assert abs(val.loc[model, rule]["threshold"] - thresholds[rule]) < 1e-14
            lock_rows.append(
                f"| {title} | {model} | `{thresholds[MAX_F1]!r}` | `{thresholds[PRIORITY_RECALL]!r}` | "
                f"[{stem}_{key}.joblib](../{model_settings['checkpoint']}) | `{model_settings['sha256']}` |"
            )
    training_table = "\n".join(training_rows)
    locked_table = "\n".join(lock_rows)

    report = f"""# Ngày 8 · Giữ riêng Friday, kiểm tra phạm vi nhãn và tổng hợp RQ1–RQ4

**Đồ án NT204 · CIC-IDS2017 Cleaned V3**

Đã đánh giá MLP và Random Forest 30 cây trên toàn bộ ba tệp Friday và thực hiện phép thử thu hẹp nhãn huấn luyện về DoS/DDoS. Tại Max F1, recall trên Friday đạt **{percent(friday_mlp.recall)}** với MLP và **{percent(friday_rf.recall)}** với Random Forest. Trong phép thử ablation trên cùng test chia theo nhóm, phần suy giảm lớn nhất tập trung ở các nhãn ngoài DoS/DDoS. [Kế hoạch Ngày 8](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-8--rq4-giữ-riêng-friday-và-hoàn-thiện-ma-trận-khảo-sát)

## Các bước đã hoàn thành trong Ngày 8

| Bước | Việc thực hiện | Kết quả ghi nhận |
| --- | --- | --- |
| 1. Chuẩn bị RQ4 | Giữ riêng ba tệp Friday, chia Monday–Thursday theo nhóm, lọc trùng và fit lại tiền xử lý từ train. | Parquet phân vùng, scaler và [JSON kiểm tra phân vùng](../results/day8_friday_split_audit.json). |
| 2. Huấn luyện | Chạy MLP trước Random Forest cho từng giao thức. Lượt ablation giới hạn nhãn Attack khi fit mô hình. | Bốn checkpoint, bốn tệp điểm validation và nhật ký từng lượt. |
| 3. Khóa ngưỡng | Chọn Max F1 và ngưỡng tối đa hóa recall với FPR ≤ 1% trên validation của từng giao thức. | [JSON khóa Friday](../results/day8_friday_locked_config.json) và [JSON khóa ablation](../results/day8_dos_ablation_locked_config.json), mỗi tệp chứa ngưỡng và SHA-256 của hai checkpoint. |
| 4. Chấm test | Đối chiếu SHA-256, áp dụng ngưỡng đã khóa rồi so sánh cùng nhãn hoặc nhóm nhãn với Ngày 6. | [Kết quả Friday](../results/day8_friday_test_comparison.csv) và [kết quả ablation](../results/day8_dos_ablation_test_comparison.csv). |
| 5. Tổng hợp | Cập nhật phần tổng hợp trong ma trận sáu công trình, trả lời RQ1–RQ4, đối chiếu với Dique và ghi hướng phát triển. | [Ma trận khảo sát cập nhật](../survey/ma_tran_khao_sat.md) và báo cáo Ngày 8. |

### Chuẩn bị phân vùng Friday

Giữ tất cả bản ghi từ `DDoS-Friday`, `Botnet-Friday` và `Portscan-Friday` làm test. Trên phần Monday–Thursday, nhóm theo vector đặc trưng, dùng seed **{audit['split_seed']}** và tỷ lệ train/validation mục tiêu khoảng **{percent(audit['train_fraction_of_development'], 2)}/{percent(1 - audit['train_fraction_of_development'], 2)}**. Loại các bản ghi Monday–Thursday trùng với Friday và các trường hợp mâu thuẫn hoặc giao nhau còn lại giữa các tập. [JSON kiểm tra phân vùng](../results/day8_friday_split_audit.json)

| Lý do loại | Train | Validation | Tổng |
| --- | ---: | ---: | ---: |
{removal_table}

| Tập cuối | Tổng luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
{splits_table}

Trong **{number(sum(input_removed))}** luồng bị loại lúc kiểm tra đầu vào mô hình, **{number(sum(sum(row['removed_for_test_overlap'].values()) for row in audit['input_vector_audit']))}** luồng trùng với Friday ở biểu diễn đầu vào sau clip, ép float32 hoặc chuẩn hóa. Lượt kiểm tra cuối cho **0 nhóm vector gốc giao nhau** và **0 vector trùng giữa các tập** ở cả hai biểu diễn đầu vào. Cận trên cuối cùng học từ train là **{number(audit['clip_bounds']['Fwd Header Length']['upper'])}** cho `Fwd Header Length`, **{number(audit['clip_bounds']['Bwd Header Length']['upper'])}** cho `Bwd Header Length` và **{number(audit['clip_bounds']['Fwd Seg Size Min']['upper'])}** cho `Fwd Seg Size Min`. `StandardScaler` được fit lại trên đúng **{number(counts['train'])} luồng train**. [Mã chuẩn bị Friday](../experiment/prepare_friday_holdout.py) · [JSON kiểm tra phân vùng](../results/day8_friday_split_audit.json)

### Huấn luyện và kiểm tra checkpoint

Các lượt dùng 77 đặc trưng, seed 42 và scikit-learn 1.9.1. MLP dùng ba tầng ẩn 128–64–32, giới hạn 20 epoch và dừng sớm sau ba epoch liên tiếp khi validation log loss không cải thiện. Random Forest có 30 cây, `max_depth=18` và `min_samples_leaf=2`. [Mã MLP](../experiment/train_mlp_full_scope.py) · [Mã Random Forest](../experiment/train_rf_full_scope.py)

| Giao thức | Mô hình | Train | Validation | Kết quả giữ lại | Thời gian ghi log |
| --- | --- | ---: | ---: | --- | ---: |
{training_table}

Thời gian MLP tính đến sau khi lưu và kiểm tra đầu ra, còn thời gian Random Forest đo riêng `fit()`. Hai script RF đều xác nhận bản ghi validation khớp với MLP trong cùng giao thức. Khi kiểm tra lại bốn checkpoint, điểm MLP tái lập khớp từng dòng; sai khác tuyệt đối lớn nhất của điểm RF dưới **4 × 10⁻¹⁶**. [Log MLP Friday](../results/day8_friday_mlp_training.txt) · [Log RF Friday](../results/day8_friday_rf_training.txt) · [Log MLP ablation](../results/day8_dos_ablation_mlp_training.txt) · [Log RF ablation](../results/day8_dos_ablation_rf_training.txt)

### Validation và cấu hình ngưỡng đã khóa

Ngưỡng 0,50 là mốc đối chiếu. Chọn hai ngưỡng chính thức bằng Max F1 và recall tối đa với FPR ≤ 1%, với quy tắc `p_attack >= threshold`. Giới hạn tương ứng là **2.687 FP** trên validation Friday (**268.789 Benign**) và **2.935 FP** trên validation ablation (**293.500 Benign**). Trong validation Friday, `DDoS`, `Bot` và `PortScan` được ghi `N/A (0 mẫu)` vì ba nhãn này nằm trong tập giữ riêng. [Recall theo nhãn validation Friday](../results/day8_friday_validation_recall_by_label.csv) · [Recall theo nhãn validation ablation](../results/day8_dos_ablation_validation_recall_by_label.csv)

**Validation Friday (304.989 luồng)**

{metric_table(friday_validation, 'validation')}

**Validation ablation DoS/DDoS (344.201 luồng)**

{metric_table(ablation_validation, 'validation')}

| Giao thức | Mô hình | Ngưỡng Max F1 | Ngưỡng ưu tiên recall | Checkpoint | SHA-256 đã khóa |
| --- | --- | ---: | ---: | --- | --- |
{locked_table}

Đã đối chiếu lại ngưỡng, số đếm validation và SHA-256 của bốn checkpoint. Các lệnh chấm test dùng giá trị đầy đủ trong JSON. [Chỉ số validation Friday](../results/day8_friday_validation_metrics.csv) · [Chỉ số validation ablation](../results/day8_dos_ablation_validation_metrics.csv) · [Khóa Friday](../results/day8_friday_locked_config.json) · [Khóa ablation](../results/day8_dos_ablation_locked_config.json)

## 1. RQ1 — Dữ liệu, chức năng và bằng chứng trong khảo sát

Ma trận sáu công trình đối chiếu dữ liệu và đơn vị dự đoán, vai trò IDS/IPS, giao thức đánh giá, kết quả, ưu điểm và giới hạn. Các bài nền tảng tổng hợp cách phát hiện và phản ứng hoặc đặt vấn đề tấn công chưa thấy. Trong nhóm IDS, E-GraphSAGE khai thác cấu trúc liên hệ giữa các đầu cuối, còn FlowTransformer khai thác chuỗi flow. Trong nhóm IPS, Dique nối dự đoán với hành động tường lửa, còn nghiên cứu SDN dùng DRL đánh giá chính sách giảm thiểu theo kịch bản. Bằng chứng của mỗi công trình gắn với bộ dữ liệu, đơn vị và điều kiện đánh giá được ghi trong ma trận. [Ma trận khảo sát](../survey/ma_tran_khao_sat.md)

## 2. RQ2 — So sánh hai mô hình trên test chia theo nhóm

Ở Max F1, Random Forest đạt **F1 {decimal(base_rf.F1, 6)}**, với **{number(base_rf.FP)} FP** và **{number(base_rf.FN)} FN**. MLP đạt **F1 {decimal(base_mlp.F1, 6)}**, với **{number(base_mlp.FP)} FP** và **{number(base_mlp.FN)} FN**. Trong phép đo `predict_proba` với batch size 1 trên cùng CPU, p95 của MLP là **{decimal(latency.loc['MLP', 'p95_ms'], 4)} ms/luồng**, so với **{decimal(latency.loc['Random Forest', 'p95_ms'], 4)} ms/luồng** của Random Forest. Kết quả mô tả sự đánh đổi giữa khả năng phát hiện, báo nhầm và độ trễ trên phân vùng chia theo nhóm. [Báo cáo Ngày 6](Ngay_06_full_scope.md) · [Chỉ số test](../results/day6_full_scope_test_metrics.csv)

## 3. RQ3 — Tỷ lệ chặn và chặn nhầm khi phát lại

Tại ngưỡng Max F1 của MLP, IDS ghi **{number(ids.alerts)} cảnh báo** và cho qua toàn bộ luồng. IPS mô phỏng Drop **{count_rate(ips.attack_drops, base_mlp.TP + base_mlp.FN, ips.attack_drop_rate)}** luồng Attack và **{count_rate(ips.benign_drops, base_mlp.TN + base_mlp.FP, ips.benign_drop_rate)}** luồng Benign. Các tỷ lệ khớp recall và FPR của MLP ở cùng ngưỡng. [Báo cáo Ngày 7](Ngay_07_full_scope.md)

Điểm chung với Dique là luồng xử lý từ **phát hiện đến phản ứng**. Dique dùng benchmark **CICDDoS2019** và nguyên mẫu áp dụng quy tắc chặn **IP nguồn** từ quyết định trên gói tin. Đồ án đánh giá trên **CIC-IDS2017 Cleaned V3** và ghi quyết định Drop mô phỏng đối với **từng flow**. F1 của Dique thuộc giao thức phân loại benchmark của công trình đó. Tỷ lệ chặn và chặn nhầm của đồ án dùng mẫu số flow Attack và Benign trong lượt phát lại. [Ma trận khảo sát, dòng Dique](../survey/ma_tran_khao_sat.md) · [Bài báo Dique](https://doi.org/10.1109/ACCESS.2022.3196642)

## 4. RQ4 — Đánh giá khi giữ riêng Friday

Chấm cùng **{number(counts['test'])} luồng Friday** bằng MLP và Random Forest đã huấn luyện từ Monday–Thursday, tại cả hai ngưỡng khóa từ validation của giao thức này. [Kiểm tra phân vùng](../results/day8_friday_split_audit.json) · [Khóa ngưỡng Friday](../results/day8_friday_locked_config.json)

{metric_table(friday)}

Ngưỡng **Ưu tiên recall** được chọn với ngân sách FPR ≤ 1% trên validation. Tại ngưỡng này, Random Forest có FPR test Friday **{percent(friday_rf_recall.FPR)}**, gồm **{number(friday_rf_recall.FP)} FP**. Giá trị AP được trình bày đến bốn chữ số thập phân. Khi kiểm tra tái lập, AP của Random Forest Friday dao động nhẹ quanh 0,8460 do sai khác số thực khi cộng điểm dự đoán song song. Các quyết định tại ngưỡng và số đếm đã lưu khớp khi đối chiếu. [Chỉ số test Friday](../results/day8_friday_test_metrics.csv)

### Đối chiếu ba nhãn Friday ở Max F1

{comparison_table(compare_friday, 'Giữ riêng Friday')}

<details>
<summary>Đối chiếu Friday ở ngưỡng ưu tiên recall</summary>

{comparison_table(compare_friday, 'Giữ riêng Friday', PRIORITY_RECALL)}

</details>

Ở Max F1, cả hai mô hình phát hiện **0/1.437 Bot** trên Friday. Recall PortScan trên Friday giảm xuống **7,1063%** với MLP và **8,5890%** với Random Forest. Phép đối chiếu giữ cùng tên nhãn, đồng thời thay đổi **ngày thu thập**, **các họ tấn công có mặt trong train** và **thành phần test**. `DDoS`, `Bot` và `PortScan` đều vắng mặt trong train Monday–Thursday. Trong tập Friday, DDoS chiếm **128.014/131.407** luồng Attack, cao hơn tỷ trọng của nhãn này ở tập chia theo nhóm (**19.537/50.687**). Vì vậy kết quả đo tác động kết hợp của các thay đổi trên. [Recall Friday](../results/day8_friday_test_recall_by_label.csv) · [Đối chiếu với Ngày 6](../results/day8_friday_test_comparison.csv)

## 5. Ablation — Thu hẹp nhãn Attack khi huấn luyện

Lượt ablation giữ toàn bộ luồng Benign trong train chia theo nhóm và chỉ giữ năm nhãn Attack `DDoS`, `DoS GoldenEye`, `DoS Hulk`, `DoS Slowhttptest`, `DoS slowloris`. Train giảm từ **1.598.963** xuống **1.588.801 luồng**, tức loại **10.162 luồng Attack** ngoài nhóm DoS/DDoS. Cả hai lượt dùng cùng tiền xử lý Ngày 3, cấu hình mô hình, seed, validation **344.201 luồng** và đúng cùng **346.831 bản ghi test**. MLP ablation giữ epoch **{ablation_epoch}**, Random Forest giữ 30 cây và fit trong **{decimal(ablation_rf_time, 1)} giây**. Mỗi mô hình ablation có ngưỡng riêng được chọn theo cùng quy tắc trên validation chung. Thiết kế này kiểm tra phạm vi nhãn dùng để fit mô hình, với tiền xử lý và validation giữ phạm vi đầy đủ. [Nhật ký MLP](../results/day8_dos_ablation_mlp_training.txt) · [Nhật ký RF](../results/day8_dos_ablation_rf_training.txt) · [Khóa ngưỡng ablation](../results/day8_dos_ablation_locked_config.json)

{metric_table(ablation)}

### Đối chiếu trên cùng test tại Max F1

{comparison_table(compare_ablation, 'Ablation DoS/DDoS')}

<details>
<summary>Đối chiếu ablation ở ngưỡng ưu tiên recall</summary>

{comparison_table(compare_ablation, 'Ablation DoS/DDoS', PRIORITY_RECALL)}

</details>

Ở nhóm DoS/DDoS, recall MLP đổi **{decimal(dos_mlp.delta_percentage_points, 2)} điểm phần trăm** và recall Random Forest đổi **+{decimal(dos_rf.delta_percentage_points, 2)} điểm phần trăm**. Ở nhóm Attack còn lại, recall MLP giảm từ **{count_rate(other_mlp.day6_numerator, other_mlp.day6_denominator, other_mlp.day6_rate)}** xuống **{count_rate(other_mlp.day8_numerator, other_mlp.day8_denominator, other_mlp.day8_rate)}**. Recall Random Forest giảm từ **{count_rate(other_rf.day6_numerator, other_rf.day6_denominator, other_rf.day6_rate)}** xuống **{count_rate(other_rf.day8_numerator, other_rf.day8_denominator, other_rf.day8_rate)}**. Một kết luận dựa chủ yếu trên nhóm DoS/DDoS sẽ bỏ qua mức giảm lớn ở các nhãn còn lại. [Chỉ số ablation](../results/day8_dos_ablation_test_metrics.csv) · [Recall theo nhãn](../results/day8_dos_ablation_test_recall_by_label.csv) · [Bảng đối chiếu](../results/day8_dos_ablation_test_comparison.csv)

## 6. Hướng phát triển từ kết quả

### Kiểm tra thăm dò các nhóm đặc trưng

Trong lượt thăm dò Benign/DoS/DDoS trên ba tệp, phép quét đơn biến lấy giá trị lớn hơn giữa ROC-AUC và 1 − ROC-AUC của mỗi đặc trưng trên validation. Cả 77 đặc trưng đều dưới 0,97 theo thước đo này và ba đặc trưng đứng đầu thuộc nhóm IAT (khoảng thời gian giữa các gói). Chỉ số đơn biến cho biết khả năng phân biệt của từng cột và có thể bỏ sót tương tác giữa các cột.

Khi huấn luyện lại Random Forest sau khi bỏ 14 cột IAT và chọn lại ngưỡng Max F1, F1 trên validation thay đổi từ **0,998312** lên **0,998397**, còn FPR tăng từ **0,0338%** lên **0,0670%**. Hai kết quả thăm dò này gợi ý lặp lại phép loại nhóm đặc trưng trên phân vùng 8 tệp và Friday, với cùng quy tắc chọn ngưỡng từ validation. Đối chiếu AP, recall theo nhãn và FPR trên test để thấy sự đánh đổi.

### Phép thử tiếp theo

- **Đo riêng ảnh hưởng của ngày thu thập và họ tấn công.** Khi có tập bổ sung với cùng họ Attack thu ở nhiều ngày, tạo một phép thử theo ngày với các họ xuất hiện ở cả train và test. Thực hiện thêm một phép thử giữ riêng họ Attack trong điều kiện thu thập tương đương. Báo cáo recall theo họ và FPR bên cạnh chỉ số tổng hợp.
- **Đánh giá chính sách phản ứng theo chi phí chặn nhầm.** Bổ sung mẫu Bot, PortScan và Web Attack qua các phiên thu thập độc lập. So sánh chính sách Drop tại Max F1 với chính sách cảnh báo ở ngưỡng thấp và Drop ở ngưỡng cao. Chọn ngưỡng trên validation rồi dùng cùng các điểm MLP trên một tập giữ riêng để đo tỷ lệ Drop theo nhãn, tỷ lệ Benign bị Drop và số cảnh báo.
- **Đo thời gian phản ứng đầu cuối.** Ghi thời điểm quan sát luồng, hoàn tất trích đặc trưng, sinh điểm và xác nhận thực hiện hành động. Báo cáo p50/p95 từ lúc quan sát đến lúc phản ứng và thông lượng theo luồng mỗi giây. [Đo suy luận Ngày 6](Ngay_06_full_scope.md#4-độ-trễ-suy-luận-p50p95) · [Đo quyết định Ngày 7](Ngay_07_full_scope.md#4-thời-gian-ra-quyết-định)

## 7. Lệnh PowerShell đã thực thi

Các lệnh chạy từ thư mục gốc `AI`. Mỗi giao thức huấn luyện MLP trước Random Forest để RF đối chiếu đúng bản ghi validation của MLP. Lưu khóa ngưỡng trước khi chạy lệnh chấm test.

```powershell
# Bước 1. Chuẩn bị phân vùng Friday
Set-Location -LiteralPath 'D:\\DAIHOC\\2026_2027\\NT240_Hethongtimkiem\\AI'
python -B -X utf8 -u .\\experiment\\prepare_friday_holdout.py
if ($LASTEXITCODE -ne 0) {{ throw 'Chuẩn bị phân vùng Friday thất bại.' }}

# Bước 2. Huấn luyện và lưu nhật ký
python -B -X utf8 -u .\\experiment\\train_mlp_full_scope.py --protocol friday |
    Tee-Object -FilePath .\\results\\day8_friday_mlp_training.txt
if ($LASTEXITCODE -ne 0) {{ throw 'MLP Friday thất bại.' }}

python -B -X utf8 -u .\\experiment\\train_rf_full_scope.py --protocol friday |
    Tee-Object -FilePath .\\results\\day8_friday_rf_training.txt
if ($LASTEXITCODE -ne 0) {{ throw 'Random Forest Friday thất bại.' }}

python -B -X utf8 -u .\\experiment\\train_mlp_full_scope.py --protocol dos-ablation |
    Tee-Object -FilePath .\\results\\day8_dos_ablation_mlp_training.txt
if ($LASTEXITCODE -ne 0) {{ throw 'MLP ablation thất bại.' }}

python -B -X utf8 -u .\\experiment\\train_rf_full_scope.py --protocol dos-ablation |
    Tee-Object -FilePath .\\results\\day8_dos_ablation_rf_training.txt
if ($LASTEXITCODE -ne 0) {{ throw 'Random Forest ablation thất bại.' }}

# Bước 3. Khóa ngưỡng từ validation
python -B -X utf8 .\\experiment\\select_thresholds_full_scope.py --protocol friday
if ($LASTEXITCODE -ne 0) {{ throw 'Khóa ngưỡng Friday thất bại.' }}

python -B -X utf8 .\\experiment\\select_thresholds_full_scope.py --protocol dos-ablation
if ($LASTEXITCODE -ne 0) {{ throw 'Khóa ngưỡng ablation thất bại.' }}

# Bước 4. Chấm test và tạo bảng đối chiếu
python -B -X utf8 .\\experiment\\evaluate_day8.py --protocol friday
if ($LASTEXITCODE -ne 0) {{ throw 'Chấm test Friday thất bại.' }}

python -B -X utf8 .\\experiment\\evaluate_day8.py --protocol dos-ablation
if ($LASTEXITCODE -ne 0) {{ throw 'Chấm test ablation DoS/DDoS thất bại.' }}

# Bước 5. Tổng hợp báo cáo và cập nhật dẫn chiếu khảo sát
python -B -X utf8 -u .\\experiment\\summarize_day8.py
if ($LASTEXITCODE -ne 0) {{ throw 'Tổng hợp Ngày 8 thất bại.' }}
```

## 8. Kiểm tra đầu ra và bàn giao Ngày 9

- Parquet Friday giữ đúng **{number(counts['test'])} định danh nguồn**. Tập ablation dùng đúng các định danh và nhãn của test chia theo nhóm ở Ngày 6.
- Hai bảng test có tổng cộng **8 dòng chỉ số**, **68 dòng recall theo nhãn** và **32 dòng đối chiếu với Ngày 6**. Đã xác nhận các số đếm ở cả hai ngưỡng và kiểm tra bốn hash checkpoint trong hai cấu hình khóa.
- Ma trận đã cập nhật kết quả RQ4 trên đủ ba tệp Friday và dẫn chiếu sang báo cáo Ngày 3 và Ngày 7 của đợt 8 tệp. Báo cáo Ngày 8 cung cấp phần tổng hợp RQ1–RQ4, điều kiện đọc kết quả và hướng phát triển cho [báo cáo cuối kỳ Ngày 9](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-9--viết-báo-cáo-cuối-kỳ-và-kiểm-tra-khả-năng-tái-lập).
"""
    return report, compare_friday


def main():
    report, friday_comparison = make_report()
    previous_survey = SURVEY.read_text(encoding="utf-8")
    survey = update_survey(previous_survey, friday_comparison)
    REPORT.write_text(report, encoding="utf-8")
    if survey != previous_survey:
        SURVEY.write_text(survey, encoding="utf-8")
    print(f"Report: {REPORT.relative_to(ROOT)}")
    print(f"Survey: {SURVEY.relative_to(ROOT)}")
    print("OK: Day 8 discussion saved and survey references aligned with the eight-file experiment.")


if __name__ == "__main__":
    main()
