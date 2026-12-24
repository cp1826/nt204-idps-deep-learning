# Ngày 8 · Giữ riêng Friday, kiểm tra phạm vi nhãn và tổng hợp RQ1–RQ4

**Đồ án NT204 · CIC-IDS2017 Cleaned V3**

Đã đánh giá MLP và Random Forest 30 cây trên toàn bộ ba tệp Friday và thực hiện phép thử thu hẹp nhãn huấn luyện về DoS/DDoS. Tại Max F1, recall trên Friday đạt **41,2505%** với MLP và **62,0416%** với Random Forest. Trong phép thử ablation trên cùng test chia theo nhóm, phần suy giảm lớn nhất tập trung ở các nhãn ngoài DoS/DDoS. [Kế hoạch Ngày 8](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-8--rq4-giữ-riêng-friday-và-hoàn-thiện-ma-trận-khảo-sát)

## Các bước đã hoàn thành trong Ngày 8

| Bước | Việc thực hiện | Kết quả ghi nhận |
| --- | --- | --- |
| 1. Chuẩn bị RQ4 | Giữ riêng ba tệp Friday, chia Monday–Thursday theo nhóm, lọc trùng và fit lại tiền xử lý từ train. | Parquet phân vùng, scaler và [JSON kiểm tra phân vùng](../results/day8_friday_split_audit.json). |
| 2. Huấn luyện | Chạy MLP trước Random Forest cho từng giao thức. Lượt ablation giới hạn nhãn Attack khi fit mô hình. | Bốn checkpoint, bốn tệp điểm validation và nhật ký từng lượt. |
| 3. Khóa ngưỡng | Chọn Max F1 và ngưỡng tối đa hóa recall với FPR ≤ 1% trên validation của từng giao thức. | [JSON khóa Friday](../results/day8_friday_locked_config.json) và [JSON khóa ablation](../results/day8_dos_ablation_locked_config.json), mỗi tệp chứa ngưỡng và SHA-256 của hai checkpoint. |
| 4. Chấm test | Đối chiếu SHA-256, áp dụng ngưỡng đã khóa rồi so sánh cùng nhãn hoặc nhóm nhãn với Ngày 6. | [Kết quả Friday](../results/day8_friday_test_comparison.csv) và [kết quả ablation](../results/day8_dos_ablation_test_comparison.csv). |
| 5. Tổng hợp | Cập nhật phần tổng hợp trong ma trận sáu công trình, trả lời RQ1–RQ4, đối chiếu với Dique và ghi hướng phát triển. | [Ma trận khảo sát cập nhật](../survey/ma_tran_khao_sat.md) và báo cáo Ngày 8. |

### Chuẩn bị phân vùng Friday

Giữ tất cả bản ghi từ `DDoS-Friday`, `Botnet-Friday` và `Portscan-Friday` làm test. Trên phần Monday–Thursday, nhóm theo vector đặc trưng, dùng seed **42** và tỷ lệ train/validation mục tiêu khoảng **82,35%/17,65%**. Loại các bản ghi Monday–Thursday trùng với Friday và các trường hợp mâu thuẫn hoặc giao nhau còn lại giữa các tập. [JSON kiểm tra phân vùng](../results/day8_friday_split_audit.json)

| Lý do loại | Train | Validation | Tổng |
| --- | ---: | ---: | ---: |
| Trùng vector gốc với Friday | 41.864 | 8.995 | 50.859 |
| Nhóm vector gốc mâu thuẫn nhãn trong Monday–Thursday | 192 | 47 | 239 |
| Lọc ở đầu vào RF/MLP sau clip và chuẩn hóa | 18.336 | 2.657 | 20.993 |
| **Tổng** | 60.392 | 11.699 | 72.091 |

| Tập cuối | Tổng luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
| train | 1.419.906 | 1.251.216 | 168.690 |
| validation | 304.989 | 268.789 | 36.200 |
| test | 516.824 | 385.417 | 131.407 |

Trong **20.993** luồng bị loại lúc kiểm tra đầu vào mô hình, **14.718** luồng trùng với Friday ở biểu diễn đầu vào sau clip, ép float32 hoặc chuẩn hóa. Lượt kiểm tra cuối cho **0 nhóm vector gốc giao nhau** và **0 vector trùng giữa các tập** ở cả hai biểu diễn đầu vào. Cận trên cuối cùng học từ train là **9.332** cho `Fwd Header Length`, **13.672** cho `Bwd Header Length` và **44** cho `Fwd Seg Size Min`. `StandardScaler` được fit lại trên đúng **1.419.906 luồng train**. [Mã chuẩn bị Friday](../experiment/prepare_friday_holdout.py) · [JSON kiểm tra phân vùng](../results/day8_friday_split_audit.json)

### Huấn luyện và kiểm tra checkpoint

Các lượt dùng 77 đặc trưng, seed 42 và scikit-learn 1.9.1. MLP dùng ba tầng ẩn 128–64–32, giới hạn 20 epoch và dừng sớm sau ba epoch liên tiếp khi validation log loss không cải thiện. Random Forest có 30 cây, `max_depth=18` và `min_samples_leaf=2`. [Mã MLP](../experiment/train_mlp_full_scope.py) · [Mã Random Forest](../experiment/train_rf_full_scope.py)

| Giao thức | Mô hình | Train | Validation | Kết quả giữ lại | Thời gian ghi log |
| --- | --- | ---: | ---: | --- | ---: |
| Friday | MLP | 1.419.906 | 304.989 | Epoch 9 (dừng ở 12), log loss 0,01098 | 321,2 giây |
| Friday | Random Forest | 1.419.906 | 304.989 | 30 cây | 34,0 giây |
| Ablation | MLP | 1.588.801 | 344.201 | Epoch 3 (dừng ở 6), log loss 0,08981 | 128,3 giây |
| Ablation | Random Forest | 1.588.801 | 344.201 | 30 cây | 41,8 giây |

Thời gian MLP tính đến sau khi lưu và kiểm tra đầu ra, còn thời gian Random Forest đo riêng `fit()`. Hai script RF đều xác nhận bản ghi validation khớp với MLP trong cùng giao thức. Khi kiểm tra lại bốn checkpoint, điểm MLP tái lập khớp từng dòng; sai khác tuyệt đối lớn nhất của điểm RF dưới **4 × 10⁻¹⁶**. [Log MLP Friday](../results/day8_friday_mlp_training.txt) · [Log RF Friday](../results/day8_friday_rf_training.txt) · [Log MLP ablation](../results/day8_dos_ablation_mlp_training.txt) · [Log RF ablation](../results/day8_dos_ablation_rf_training.txt)

### Validation và cấu hình ngưỡng đã khóa

Ngưỡng 0,50 là mốc đối chiếu. Chọn hai ngưỡng chính thức bằng Max F1 và recall tối đa với FPR ≤ 1%, với quy tắc `p_attack >= threshold`. Giới hạn tương ứng là **2.687 FP** trên validation Friday (**268.789 Benign**) và **2.935 FP** trên validation ablation (**293.500 Benign**). Trong validation Friday, `DDoS`, `Bot` và `PortScan` được ghi `N/A (0 mẫu)` vì ba nhãn này nằm trong tập giữ riêng. [Recall theo nhãn validation Friday](../results/day8_friday_validation_recall_by_label.csv) · [Recall theo nhãn validation ablation](../results/day8_dos_ablation_validation_recall_by_label.csv)

**Validation Friday (304.989 luồng)**

| Mô hình | Ngưỡng | F1 | Recall Attack | FPR validation | AP | FP | FN |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | 0,50 | 0,983868 | 97,8867% | 0,1477% | 0,998636 | 397 | 765 |
| MLP | Max F1 | 0,984747 | 98,0884% | 0,1518% | 0,998636 | 408 | 692 |
| MLP | Ưu tiên recall | 0,962058 | 99,5691% | 0,9997% | 0,998636 | 2.687 | 156 |
| Random Forest | 0,50 | 0,995400 | 99,2376% | 0,0208% | 0,999883 | 56 | 276 |
| Random Forest | Max F1 | 0,995758 | 99,5414% | 0,0525% | 0,999883 | 141 | 166 |
| Random Forest | Ưu tiên recall | 0,965741 | 99,9862% | 0,9535% | 0,999883 | 2.563 | 5 |

**Validation ablation DoS/DDoS (344.201 luồng)**

| Mô hình | Ngưỡng | F1 | Recall Attack | FPR validation | AP | FP | FN |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | 0,50 | 0,961240 | 94,6983% | 0,4034% | 0,975264 | 1.184 | 2.688 |
| MLP | Max F1 | 0,966572 | 94,3847% | 0,1578% | 0,975264 | 463 | 2.847 |
| MLP | Ưu tiên recall | 0,948376 | 95,2762% | 0,9758% | 0,975264 | 2.864 | 2.395 |
| Random Forest | 0,50 | 0,974798 | 95,2092% | 0,0228% | 0,986351 | 67 | 2.429 |
| Random Forest | Max F1 | 0,976823 | 96,0967% | 0,1135% | 0,986351 | 333 | 1.979 |
| Random Forest | Ưu tiên recall | 0,957363 | 96,9665% | 0,9680% | 0,986351 | 2.841 | 1.538 |

| Giao thức | Mô hình | Ngưỡng Max F1 | Ngưỡng ưu tiên recall | Checkpoint | SHA-256 đã khóa |
| --- | --- | ---: | ---: | --- | --- |
| Friday | MLP | `0.4730038642883301` | `0.0791940987110138` | [day8_friday_mlp.joblib](../checkpoints/day8_friday_mlp.joblib) | `4f6754084cbf2bde4eb752af79225ae1bc726fc27240d89ab7671e95d2db42cf` |
| Friday | Random Forest | `0.28870297144842405` | `0.038210643425336095` | [day8_friday_rf.joblib](../checkpoints/day8_friday_rf.joblib) | `06f6836a06a64a0018ed09046c94cda5b784816d62c0742ac444924d435c0e6c` |
| Ablation | MLP | `0.7441005706787109` | `0.05218099430203438` | [day8_dos_ablation_mlp.joblib](../checkpoints/day8_dos_ablation_mlp.joblib) | `e42d4d19c42d85ed707869401f749a855d9d620fa28b996fc09c73108db589d2` |
| Ablation | Random Forest | `0.15164541333251338` | `0.020689655172413793` | [day8_dos_ablation_rf.joblib](../checkpoints/day8_dos_ablation_rf.joblib) | `6f4cf09677a3858e308b36ecd38e26ef2c98d16cc4caf82faf55457ea0fb56b8` |

Đã đối chiếu lại ngưỡng, số đếm validation và SHA-256 của bốn checkpoint. Các lệnh chấm test dùng giá trị đầy đủ trong JSON. [Chỉ số validation Friday](../results/day8_friday_validation_metrics.csv) · [Chỉ số validation ablation](../results/day8_dos_ablation_validation_metrics.csv) · [Khóa Friday](../results/day8_friday_locked_config.json) · [Khóa ablation](../results/day8_dos_ablation_locked_config.json)

## 1. RQ1 — Dữ liệu, chức năng và bằng chứng trong khảo sát

Ma trận sáu công trình đối chiếu dữ liệu và đơn vị dự đoán, vai trò IDS/IPS, giao thức đánh giá, kết quả, ưu điểm và giới hạn. Các bài nền tảng tổng hợp cách phát hiện và phản ứng hoặc đặt vấn đề tấn công chưa thấy. Trong nhóm IDS, E-GraphSAGE khai thác cấu trúc liên hệ giữa các đầu cuối, còn FlowTransformer khai thác chuỗi flow. Trong nhóm IPS, Dique nối dự đoán với hành động tường lửa, còn nghiên cứu SDN dùng DRL đánh giá chính sách giảm thiểu theo kịch bản. Bằng chứng của mỗi công trình gắn với bộ dữ liệu, đơn vị và điều kiện đánh giá được ghi trong ma trận. [Ma trận khảo sát](../survey/ma_tran_khao_sat.md)

## 2. RQ2 — So sánh hai mô hình trên test chia theo nhóm

Ở Max F1, Random Forest đạt **F1 0,996105**, với **89 FP** và **305 FN**. MLP đạt **F1 0,986655**, với **417 FP** và **929 FN**. Trong phép đo `predict_proba` với batch size 1 trên cùng CPU, p95 của MLP là **0,1165 ms/luồng**, so với **1,6728 ms/luồng** của Random Forest. Kết quả mô tả sự đánh đổi giữa khả năng phát hiện, báo nhầm và độ trễ trên phân vùng chia theo nhóm. [Báo cáo Ngày 6](Ngay_06_full_scope.md) · [Chỉ số test](../results/day6_full_scope_test_metrics.csv)

## 3. RQ3 — Tỷ lệ chặn và chặn nhầm khi phát lại

Tại ngưỡng Max F1 của MLP, IDS ghi **50.175 cảnh báo** và cho qua toàn bộ luồng. IPS mô phỏng Drop **98,1672% (49.758/50.687)** luồng Attack và **0,1408% (417/296.144)** luồng Benign. Các tỷ lệ khớp recall và FPR của MLP ở cùng ngưỡng. [Báo cáo Ngày 7](Ngay_07_full_scope.md)

Điểm chung với Dique là luồng xử lý từ **phát hiện đến phản ứng**. Dique dùng benchmark **CICDDoS2019** và nguyên mẫu áp dụng quy tắc chặn **IP nguồn** từ quyết định trên gói tin. Đồ án đánh giá trên **CIC-IDS2017 Cleaned V3** và ghi quyết định Drop mô phỏng đối với **từng flow**. F1 của Dique thuộc giao thức phân loại benchmark của công trình đó. Tỷ lệ chặn và chặn nhầm của đồ án dùng mẫu số flow Attack và Benign trong lượt phát lại. [Ma trận khảo sát, dòng Dique](../survey/ma_tran_khao_sat.md) · [Bài báo Dique](https://doi.org/10.1109/ACCESS.2022.3196642)

## 4. RQ4 — Đánh giá khi giữ riêng Friday

Chấm cùng **516.824 luồng Friday** bằng MLP và Random Forest đã huấn luyện từ Monday–Thursday, tại cả hai ngưỡng khóa từ validation của giao thức này. [Kiểm tra phân vùng](../results/day8_friday_split_audit.json) · [Khóa ngưỡng Friday](../results/day8_friday_locked_config.json)

| Mô hình | Ngưỡng | F1 | Recall Attack | FPR test | ROC-AUC | AP | FP | FN |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Max F1 | 0,582647 | 41,2505% | 0,1181% | 0,942586 | 0,8447 | 455 | 77.201 |
| MLP | Ưu tiên recall | 0,613013 | 45,3195% | 0,8656% | 0,942586 | 0,8447 | 3.336 | 71.854 |
| Random Forest | Max F1 | 0,763959 | 62,0416% | 0,1295% | 0,886569 | 0,8460 | 499 | 49.880 |
| Random Forest | Ưu tiên recall | 0,726539 | 62,9274% | 3,5110% | 0,886569 | 0,8460 | 13.532 | 48.716 |

Ngưỡng **Ưu tiên recall** được chọn với ngân sách FPR ≤ 1% trên validation. Tại ngưỡng này, Random Forest có FPR test Friday **3,5110%**, gồm **13.532 FP**. Giá trị AP được trình bày đến bốn chữ số thập phân. Khi kiểm tra tái lập, AP của Random Forest Friday dao động nhẹ quanh 0,8460 do sai khác số thực khi cộng điểm dự đoán song song. Các quyết định tại ngưỡng và số đếm đã lưu khớp khi đối chiếu. [Chỉ số test Friday](../results/day8_friday_test_metrics.csv)

### Đối chiếu ba nhãn Friday ở Max F1

| Mô hình | Nhóm | Chỉ số | Đầy đủ (Ngày 6) | Giữ riêng Friday | Chênh lệch (điểm %) |
| --- | --- | --- | ---: | ---: | ---: |
| MLP | Benign | FPR | 0,1408% (417/296.144) | 0,1181% (455/385.417) | -0,0228 |
| MLP | DDoS | recall | 99,8464% (19.507/19.537) | 42,2352% (54.067/128.014) | -57,6112 |
| MLP | Bot | recall | 50,6977% (109/215) | 0,0000% (0/1.437) | -50,6977 |
| MLP | PortScan | recall | 96,1404% (274/285) | 7,1063% (139/1.956) | -89,0340 |
| Random Forest | Benign | FPR | 0,0301% (89/296.144) | 0,1295% (499/385.417) | +0,0994 |
| Random Forest | DDoS | recall | 99,9437% (19.526/19.537) | 63,5548% (81.359/128.014) | -36,3889 |
| Random Forest | Bot | recall | 60,4651% (130/215) | 0,0000% (0/1.437) | -60,4651 |
| Random Forest | PortScan | recall | 98,2456% (280/285) | 8,5890% (168/1.956) | -89,6567 |

<details>
<summary>Đối chiếu Friday ở ngưỡng ưu tiên recall</summary>

| Mô hình | Nhóm | Chỉ số | Đầy đủ (Ngày 6) | Giữ riêng Friday | Chênh lệch (điểm %) |
| --- | --- | --- | ---: | ---: | ---: |
| MLP | Benign | FPR | 0,9485% (2.809/296.144) | 0,8656% (3.336/385.417) | -0,0830 |
| MLP | DDoS | recall | 99,9335% (19.524/19.537) | 46,4027% (59.402/128.014) | -53,5307 |
| MLP | Bot | recall | 89,7674% (193/215) | 0,0000% (0/1.437) | -89,7674 |
| MLP | PortScan | recall | 97,5439% (278/285) | 7,7198% (151/1.956) | -89,8240 |
| Random Forest | Benign | FPR | 1,0451% (3.095/296.144) | 3,5110% (13.532/385.417) | +2,4659 |
| Random Forest | DDoS | recall | 99,9898% (19.535/19.537) | 63,8235% (81.703/128.014) | -36,1663 |
| Random Forest | Bot | recall | 93,0233% (200/215) | 0,0696% (1/1.437) | -92,9537 |
| Random Forest | PortScan | recall | 99,2982% (283/285) | 50,4601% (987/1.956) | -48,8381 |

</details>

Ở Max F1, cả hai mô hình phát hiện **0/1.437 Bot** trên Friday. Recall PortScan trên Friday giảm xuống **7,1063%** với MLP và **8,5890%** với Random Forest. Phép đối chiếu giữ cùng tên nhãn, đồng thời thay đổi **ngày thu thập**, **các họ tấn công có mặt trong train** và **thành phần test**. `DDoS`, `Bot` và `PortScan` đều vắng mặt trong train Monday–Thursday. Trong tập Friday, DDoS chiếm **128.014/131.407** luồng Attack, cao hơn tỷ trọng của nhãn này ở tập chia theo nhóm (**19.537/50.687**). Vì vậy kết quả đo tác động kết hợp của các thay đổi trên. [Recall Friday](../results/day8_friday_test_recall_by_label.csv) · [Đối chiếu với Ngày 6](../results/day8_friday_test_comparison.csv)

## 5. Ablation — Thu hẹp nhãn Attack khi huấn luyện

Lượt ablation giữ toàn bộ luồng Benign trong train chia theo nhóm và chỉ giữ năm nhãn Attack `DDoS`, `DoS GoldenEye`, `DoS Hulk`, `DoS Slowhttptest`, `DoS slowloris`. Train giảm từ **1.598.963** xuống **1.588.801 luồng**, tức loại **10.162 luồng Attack** ngoài nhóm DoS/DDoS. Cả hai lượt dùng cùng tiền xử lý Ngày 3, cấu hình mô hình, seed, validation **344.201 luồng** và đúng cùng **346.831 bản ghi test**. MLP ablation giữ epoch **3**, Random Forest giữ 30 cây và fit trong **41,8 giây**. Mỗi mô hình ablation có ngưỡng riêng được chọn theo cùng quy tắc trên validation chung. Thiết kế này kiểm tra phạm vi nhãn dùng để fit mô hình, với tiền xử lý và validation giữ phạm vi đầy đủ. [Nhật ký MLP](../results/day8_dos_ablation_mlp_training.txt) · [Nhật ký RF](../results/day8_dos_ablation_rf_training.txt) · [Khóa ngưỡng ablation](../results/day8_dos_ablation_locked_config.json)

| Mô hình | Ngưỡng | F1 | Recall Attack | FPR test | ROC-AUC | AP | FP | FN |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Max F1 | 0,968016 | 94,6120% | 0,1479% | 0,984115 | 0,9768 | 438 | 2.731 |
| MLP | Ưu tiên recall | 0,950808 | 95,4860% | 0,9185% | 0,984115 | 0,9768 | 2.720 | 2.288 |
| Random Forest | Max F1 | 0,977648 | 96,2594% | 0,1131% | 0,993928 | 0,9868 | 335 | 1.896 |
| Random Forest | Ưu tiên recall | 0,956931 | 97,0939% | 0,9985% | 0,993928 | 0,9868 | 2.957 | 1.473 |

### Đối chiếu trên cùng test tại Max F1

| Mô hình | Nhóm | Chỉ số | Đầy đủ (Ngày 6) | Ablation DoS/DDoS | Chênh lệch (điểm %) |
| --- | --- | --- | ---: | ---: | ---: |
| MLP | Benign | FPR | 0,1408% (417/296.144) | 0,1479% (438/296.144) | +0,0071 |
| MLP | Toàn bộ Attack | recall | 98,1672% (49.758/50.687) | 94,6120% (47.956/50.687) | -3,5552 |
| MLP | DoS/DDoS | recall | 99,0563% (48.074/48.532) | 98,7452% (47.923/48.532) | -0,3111 |
| MLP | Attack ngoài DoS/DDoS | recall | 78,1439% (1.684/2.155) | 1,5313% (33/2.155) | -76,6125 |
| Random Forest | Benign | FPR | 0,0301% (89/296.144) | 0,1131% (335/296.144) | +0,0831 |
| Random Forest | Toàn bộ Attack | recall | 99,3983% (50.382/50.687) | 96,2594% (48.791/50.687) | -3,1389 |
| Random Forest | DoS/DDoS | recall | 99,7115% (48.392/48.532) | 99,8537% (48.461/48.532) | +0,1422 |
| Random Forest | Attack ngoài DoS/DDoS | recall | 92,3434% (1.990/2.155) | 15,3132% (330/2.155) | -77,0302 |

<details>
<summary>Đối chiếu ablation ở ngưỡng ưu tiên recall</summary>

| Mô hình | Nhóm | Chỉ số | Đầy đủ (Ngày 6) | Ablation DoS/DDoS | Chênh lệch (điểm %) |
| --- | --- | --- | ---: | ---: | ---: |
| MLP | Benign | FPR | 0,9485% (2.809/296.144) | 0,9185% (2.720/296.144) | -0,0301 |
| MLP | Toàn bộ Attack | recall | 99,5206% (50.444/50.687) | 95,4860% (48.399/50.687) | -4,0346 |
| MLP | DoS/DDoS | recall | 99,6930% (48.383/48.532) | 99,5838% (48.330/48.532) | -0,1092 |
| MLP | Attack ngoài DoS/DDoS | recall | 95,6381% (2.061/2.155) | 3,2019% (69/2.155) | -92,4362 |
| Random Forest | Benign | FPR | 1,0451% (3.095/296.144) | 0,9985% (2.957/296.144) | -0,0466 |
| Random Forest | Toàn bộ Attack | recall | 99,9566% (50.665/50.687) | 97,0939% (49.214/50.687) | -2,8627 |
| Random Forest | DoS/DDoS | recall | 99,9938% (48.529/48.532) | 99,9938% (48.529/48.532) | +0,0000 |
| Random Forest | Attack ngoài DoS/DDoS | recall | 99,1183% (2.136/2.155) | 31,7865% (685/2.155) | -67,3318 |

</details>

Ở nhóm DoS/DDoS, recall MLP đổi **-0,31 điểm phần trăm** và recall Random Forest đổi **+0,14 điểm phần trăm**. Ở nhóm Attack còn lại, recall MLP giảm từ **78,1439% (1.684/2.155)** xuống **1,5313% (33/2.155)**. Recall Random Forest giảm từ **92,3434% (1.990/2.155)** xuống **15,3132% (330/2.155)**. Một kết luận dựa chủ yếu trên nhóm DoS/DDoS sẽ bỏ qua mức giảm lớn ở các nhãn còn lại. [Chỉ số ablation](../results/day8_dos_ablation_test_metrics.csv) · [Recall theo nhãn](../results/day8_dos_ablation_test_recall_by_label.csv) · [Bảng đối chiếu](../results/day8_dos_ablation_test_comparison.csv)

## 6. Hướng phát triển từ kết quả

- **Đo riêng ảnh hưởng của ngày thu thập và họ tấn công.** Khi có tập bổ sung với cùng họ Attack thu ở nhiều ngày, tạo một phép thử theo ngày với các họ xuất hiện ở cả train và test. Thực hiện thêm một phép thử giữ riêng họ Attack trong điều kiện thu thập tương đương. Báo cáo recall theo họ và FPR bên cạnh chỉ số tổng hợp.
- **Đánh giá độ bao phủ nhãn và chi phí chặn nhầm.** Bổ sung mẫu Bot, PortScan và Web Attack qua các phiên thu thập độc lập. Dùng validation để chọn điểm vận hành theo chi phí của từng loại lỗi, rồi đo lại tỷ lệ Attack bị Drop và Benign bị Drop trên một tập giữ riêng.

## 7. Lệnh PowerShell đã thực thi

Các lệnh chạy từ thư mục gốc `AI`. Mỗi giao thức huấn luyện MLP trước Random Forest để RF đối chiếu đúng bản ghi validation của MLP. Lưu khóa ngưỡng trước khi chạy lệnh chấm test.

```powershell
# Bước 1. Chuẩn bị phân vùng Friday
Set-Location -LiteralPath 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'
python -B -X utf8 -u .\experiment\prepare_friday_holdout.py
if ($LASTEXITCODE -ne 0) { throw 'Chuẩn bị phân vùng Friday thất bại.' }

# Bước 2. Huấn luyện và lưu nhật ký
python -B -X utf8 -u .\experiment\train_mlp_full_scope.py --protocol friday |
    Tee-Object -FilePath .\results\day8_friday_mlp_training.txt
if ($LASTEXITCODE -ne 0) { throw 'MLP Friday thất bại.' }

python -B -X utf8 -u .\experiment\train_rf_full_scope.py --protocol friday |
    Tee-Object -FilePath .\results\day8_friday_rf_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Random Forest Friday thất bại.' }

python -B -X utf8 -u .\experiment\train_mlp_full_scope.py --protocol dos-ablation |
    Tee-Object -FilePath .\results\day8_dos_ablation_mlp_training.txt
if ($LASTEXITCODE -ne 0) { throw 'MLP ablation thất bại.' }

python -B -X utf8 -u .\experiment\train_rf_full_scope.py --protocol dos-ablation |
    Tee-Object -FilePath .\results\day8_dos_ablation_rf_training.txt
if ($LASTEXITCODE -ne 0) { throw 'Random Forest ablation thất bại.' }

# Bước 3. Khóa ngưỡng từ validation
python -B -X utf8 .\experiment\select_thresholds_full_scope.py --protocol friday
if ($LASTEXITCODE -ne 0) { throw 'Khóa ngưỡng Friday thất bại.' }

python -B -X utf8 .\experiment\select_thresholds_full_scope.py --protocol dos-ablation
if ($LASTEXITCODE -ne 0) { throw 'Khóa ngưỡng ablation thất bại.' }

# Bước 4. Chấm test và tạo bảng đối chiếu
python -B -X utf8 .\experiment\evaluate_day8.py --protocol friday
if ($LASTEXITCODE -ne 0) { throw 'Chấm test Friday thất bại.' }

python -B -X utf8 .\experiment\evaluate_day8.py --protocol dos-ablation
if ($LASTEXITCODE -ne 0) { throw 'Chấm test ablation DoS/DDoS thất bại.' }

# Bước 5. Tổng hợp báo cáo và cập nhật dẫn chiếu khảo sát
python -B -X utf8 -u .\experiment\summarize_day8.py
if ($LASTEXITCODE -ne 0) { throw 'Tổng hợp Ngày 8 thất bại.' }
```

## 8. Kiểm tra đầu ra và bàn giao Ngày 9

- Parquet Friday giữ đúng **516.824 định danh nguồn**. Tập ablation dùng đúng các định danh và nhãn của test chia theo nhóm ở Ngày 6.
- Hai bảng test có tổng cộng **8 dòng chỉ số**, **68 dòng recall theo nhãn** và **32 dòng đối chiếu với Ngày 6**. Đã xác nhận các số đếm ở cả hai ngưỡng và kiểm tra bốn hash checkpoint trong hai cấu hình khóa.
- Ma trận đã cập nhật kết quả RQ4 trên đủ ba tệp Friday và dẫn chiếu sang báo cáo Ngày 3 và Ngày 7 của đợt 8 tệp. Báo cáo Ngày 8 cung cấp phần tổng hợp RQ1–RQ4, điều kiện đọc kết quả và hướng phát triển cho [báo cáo cuối kỳ Ngày 9](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-9--viết-báo-cáo-cuối-kỳ-và-kiểm-tra-khả-năng-tái-lập).
