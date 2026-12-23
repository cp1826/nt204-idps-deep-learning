# Ngày 8 · Kiểm tra bổ sung và thảo luận kết quả IDPS

**Đồ án NT204 · Mốc Ngày 8 trong kế hoạch sau giữa kỳ**

Đã quét ROC-AUC của 77 đặc trưng trên validation, huấn luyện lại Random Forest (RF) sau khi bỏ 14 cột IAT và kiểm thử RF trên toàn bộ ngày Friday. Bỏ IAT hầu như không làm thay đổi F1 trên validation. Khi chuyển sang ngày Friday với họ tấn công DDoS chưa xuất hiện trong train, RF đạt **F1 0,776798**, phát hiện **63,5251%** luồng DDoS và báo nhầm **0,0429%** luồng Benign. [Kế hoạch Ngày 8](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-8--1912--hoàn-thiện-ma-trận-khảo-sát-và-thảo-luận) · [Báo cáo Ngày 6](Ngay_06.md)

Phần khảo sát trả lời **RQ1** bằng ma trận sáu công trình, phân tích ưu điểm và hạn chế theo giao thức đánh giá, cùng một nguồn bổ sung mô tả cách xây dựng chuỗi NetFlow cho LSTM. [Ma trận khảo sát và tổng hợp RQ1](../survey/ma_tran_khao_sat.md#tổng-hợp-cho-rq1) · [Nguồn bổ sung về LSTM](../survey/ma_tran_khao_sat.md#nguồn-bổ-sung-về-lstm)

## 1. Quét ROC-AUC của từng đặc trưng

1. Đọc các hàng `split = 'validation'` trong `data/cicids2017_scope_split.parquet` và lấy danh sách đầu vào từ khóa `features` của `data/mlp_preprocessing.joblib`. Tập này có **189.845 luồng**, gồm **141.816 Benign** và **48.029 Attack**.
2. Chuyển từng cột sang `float32` như đầu vào RF và tính `roc_auc_score(target, values)`. Xếp hạng theo `max(AUC, 1 − AUC)` để tính cả trường hợp giá trị thấp của đặc trưng gắn với Attack. Phép quét dùng trực tiếp giá trị của từng cột. [Tiền xử lý và danh sách đặc trưng](archive/Ngay_03.md#3-chuẩn-hóa-đặc-trưng-cho-mlp) · [Mã huấn luyện RF](../experiment/train_rf.py)

| Đặc trưng | ROC-AUC gốc | ROC-AUC sau khi xét hai chiều |
| --- | ---: | ---: |
| `Fwd IAT Std` | 0,854775 | 0,854775 |
| `Flow IAT Std` | 0,848717 | 0,848717 |
| `Fwd IAT Max` | 0,847640 | 0,847640 |
| `Bwd Packet Length Std` | 0,846958 | 0,846958 |
| `Flow Packets/s` | 0,174499 | 0,825501 |
| `Flow Duration` | 0,803450 | 0,803450 |

**Kết quả.** Có **0/77 cột vượt 0,97** theo cả hai chiều. `Destination Port` vắng mặt trong danh sách đầu vào. Ba cột đứng đầu đều thuộc nhóm IAT (*inter-arrival time*, khoảng cách thời gian giữa các gói), nên chọn nhóm này cho phép thử loại bỏ đặc trưng. AUC từng cột đo khả năng xếp hạng bằng một giá trị, vì vậy vẫn có thể bỏ sót quan hệ phi tuyến hoặc tương tác giữa nhiều đặc trưng.

## 2. Huấn luyện lại RF sau khi bỏ nhóm IAT

1. Loại **14 cột** có từ `IAT` trong tên, gồm 4 cột `Flow IAT`, 5 cột `Fwd IAT` và 5 cột `Bwd IAT`. Còn **63/77 đặc trưng**.
2. Dùng lại **884.990 luồng train** và **189.845 luồng validation**. Giữ cấu hình RF Ngày 4 với `n_estimators=30`, `max_depth=18`, `min_samples_leaf=2`, `random_state=42` và `n_jobs=4`. Lượt huấn luyện mất **9,6 giây**.
3. Từ điểm validation của RF sau khi bỏ IAT, chọn ngưỡng theo hai quy tắc Ngày 5. Đối chiếu với kết quả validation của RF gốc theo từng quy tắc. [Cấu hình RF](../experiment/train_rf.py) · [Bảng validation Ngày 5](../results/day5_validation_thresholds.csv)

| Quy tắc chọn ngưỡng | Đầu vào RF | Ngưỡng | F1 | Recall | FPR |
| --- | --- | ---: | ---: | ---: | ---: |
| Max F1 | 77 đặc trưng | 0,47472545 | 0,998312 | 99,7626% | 0,0338% |
| Max F1 | 63 đặc trưng | 0,32480424 | 0,998397 | 99,8772% | 0,0670% |
| Recall tối đa với FPR ≤ 1% | 77 đặc trưng | 0,04001221 | 0,989217 | 99,9917% | 0,7355% |
| Recall tối đa với FPR ≤ 1% | 63 đặc trưng | 0,07228416 | 0,990819 | 99,9896% | 0,6240% |

Ở điểm Max F1, F1 gần như giữ nguyên. Recall tăng khoảng **0,11 điểm phần trăm** và FPR gần gấp đôi. Dưới cùng ngân sách FPR ≤ 1%, recall gần như giữ nguyên và FPR thực đo giảm. Các kết quả trên cho thấy RF vẫn đạt hiệu năng tương đương trên validation khi thiếu IAT. Tín hiệu tương tự có thể nằm trong các cột còn lại.

## 3. Kiểm thử theo thứ tự ngày thu thập

1. Giữ toàn bộ `DDoS-Friday` trong tập dữ liệu đã làm sạch làm test. Lấy train và validation từ các hàng đã gán tương ứng của `Benign-Monday` và `DoS-Wednesday`. Tập làm việc thiếu `Timestamp`, nên thứ tự thời gian được xác định ở cấp ngày thu thập.
2. Loại khỏi train và validation mọi hàng có `group_id` xuất hiện trong test. Điều kiện này loại **3.695 luồng train** và **757 luồng validation**. `group_id` được tạo từ vector 77 đặc trưng ở Ngày 3. [Cách tạo nhóm](archive/Ngay_03.md#2-chia-tập-theo-nhóm-đặc-trưng)
3. Huấn luyện RF với **đủ 77 đặc trưng** và cấu hình ở mục 2. Chọn ngưỡng từ validation theo Max F1, đạt **F1 0,997220** tại ngưỡng **`0.51062271`** (làm tròn). Áp dụng ngưỡng này để chấm Friday.

| Tập | Ngày thu thập | Tổng số luồng | Benign | Attack |
| --- | --- | ---: | ---: | ---: |
| Train | Monday và Wednesday | 726.320 | 590.900 | 135.420 |
| Validation | Monday và Wednesday | 156.181 | 127.184 | 28.997 |
| Test | Friday | 221.260 | 93.246 | 128.014 |

| Chỉ số | RF Ngày 6, test chia theo nhóm | RF giữ riêng Friday |
| --- | ---: | ---: |
| F1 | 0,998417 | 0,776798 |
| Recall | 99,7822% | 63,5251% |
| FPR | 0,0339% | 0,0429% |
| ROC-AUC | 0,999985 | 0,901261 |
| AP | 0,999967 | 0,937202 |

Trên Friday, RF phát hiện **81.321/128.014** luồng DDoS và bỏ sót **46.693** luồng. Trong **93.246** luồng Benign, **40** luồng bị báo nhầm và **93.206** luồng được phân loại đúng. Tổng bốn ô ma trận nhầm lẫn khớp **221.260** luồng test. So với Ngày 6, recall giảm **36,26 điểm phần trăm**, còn FPR tăng từ **0,0339%** lên **0,0429%**. ROC-AUC giảm cho thấy khả năng xếp hạng luồng Attack so với Benign cũng suy giảm khi xét các ngưỡng khác nhau. [Bảng kết quả test Ngày 6](../results/day6_test_metrics.csv)

## 4. RQ2 · Đánh đổi giữa khả năng phát hiện, báo nhầm và độ trễ

Trên cùng **190.130 luồng test** của Ngày 6, Random Forest đạt recall và F1 cao hơn, đồng thời báo nhầm ít hơn MLP ở cả hai quy tắc chọn ngưỡng. MLP có độ trễ suy luận thấp hơn trong phép đo từng luồng. Hai mô hình dùng cùng 77 đặc trưng và phân vùng. Ngưỡng của từng mô hình được chọn trên validation và khóa ở Ngày 5. [Giao thức và kết quả Ngày 6](Ngay_06.md) · [Cấu hình ngưỡng đã khóa](../results/day5_locked_config.json)

| Quy tắc chọn ngưỡng trên validation | Mô hình | Recall test | F1 test | FPR test | Báo nhầm (FP) | Bỏ sót (FN) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Max F1 | MLP | 99,0570% | 0,991732 | 0,2439% | 345 | 459 |
| Max F1 | Random Forest | 99,7822% | 0,998417 | 0,0339% | 48 | 106 |
| Recall tối đa với FPR ≤ 1% | MLP | 99,7925% | 0,984735 | 0,9933% | 1.405 | 101 |
| Recall tối đa với FPR ≤ 1% | Random Forest | 99,9856% | 0,989147 | 0,7501% | 1.061 | 7 |

Ở điểm Max F1, RF giảm **353 ca bỏ sót** và **297 ca báo nhầm** so với MLP. Khi chuyển sang điểm vận hành ưu tiên recall, MLP phát hiện thêm **358** luồng Attack và phát sinh thêm **1.060** báo nhầm. RF phát hiện thêm **99** luồng Attack và phát sinh thêm **1.013** báo nhầm. Mức FPR **1%** là ngân sách dùng khi chọn ngưỡng trên validation. Các FPR trong bảng là tỷ lệ thực đo trên test. [Chỉ số test theo từng ngưỡng](../results/day6_test_metrics.csv)

Khi đo `predict_proba()` sau bước chuẩn bị đặc trưng, p95 của MLP là **0,0915 ms/luồng**, còn RF là **1,2011 ms/luồng**. P95 của RF cao khoảng **13,1 lần** trong phép đo trên cùng máy, với batch size 1, một luồng CPU, 100 lượt làm nóng và 1.000 lượt đo mỗi mô hình. Do đó, trên giao thức Ngày 6, RF có lợi thế khi ưu tiên phát hiện và giảm báo nhầm, còn MLP có lợi thế khi ưu tiên thời gian suy luận từng luồng. [Bảng độ trễ suy luận](../results/day6_inference_latency.csv) · [Điều kiện đo](Ngay_06.md#2-đo-độ-trễ-suy-luận)

## 5. RQ3 · Tỷ lệ chặn và chặn nhầm khi dùng chính sách Drop

Ngày 7 phát lại cùng **190.130 luồng** với điểm MLP đã lưu và ngưỡng Max F1 **`0.658966064453125`**. Khi `p_attack >= threshold`, IDS cảnh báo và cho qua luồng, còn IPS ghi quyết định Drop mô phỏng. Vì dùng cùng điểm và ngưỡng, **48.563 cảnh báo IDS** tương ứng với **48.563 lượt Drop IPS**. IDS cho qua toàn bộ luồng. Trong chế độ IPS, **141.567 luồng** được cho qua, gồm **459 luồng Attack** dưới ngưỡng. [Quy tắc và kết quả phát lại](Ngay_07.md) · [Bảng tổng hợp Ngày 7](../results/day7_replay_summary.csv)

| Chỉ số | IDS | IPS mô phỏng |
| --- | ---: | ---: |
| Tỷ lệ Attack bị chặn | 0 / 48.677 (0%) | 48.218 / 48.677 (99,0570%) |
| Tỷ lệ Benign bị chặn nhầm | 0 / 141.453 (0%) | 345 / 141.453 (0,2439%) |

Hai tỷ lệ khớp với recall và FPR của MLP ở cùng ngưỡng vì IPS biến mọi dự đoán Attack thành một quyết định Drop. Sai số của bộ phát hiện vì thế chuyển trực tiếp thành hậu quả của chính sách. Luồng Benign dòng `363055` của `DoS-Wednesday` là ví dụ cụ thể. IDS cảnh báo nhưng vẫn cho qua, còn IPS mô phỏng chặn luồng đó. P95 **0,200 µs** của cả hai chế độ đo riêng hàm `decide()` từ điểm có sẵn. Phép đo **0,0915 ms** của Ngày 6 đo bước suy luận MLP từ đặc trưng đã chuẩn bị. [Ca chặn nhầm và phạm vi đo Ngày 7](Ngay_07.md) · [Chỉ số test Ngày 6](../results/day6_test_metrics.csv)

Dique là tham chiếu cho việc nối dự đoán với hành động phản ứng. Dique đánh giá bộ phân loại trên **CICDDoS2019**. Khi vận hành, hệ thống phân loại **gói tin** và dùng tường lửa để chặn **IP nguồn**. Đồ án dùng **CIC-IDS2017 Cleaned** và ghi Drop mô phỏng trên **từng flow** đã thu thập. F1 **0,9993** của Dique thuộc phép đánh giá bộ phân loại trên benchmark. Tỷ lệ **99,0570%** của đồ án là tỷ lệ luồng Attack nhận quyết định Drop khi phát lại. Mỗi số liệu có mẫu số và phạm vi đánh giá riêng. [Ma trận khảo sát, dòng Dique](../survey/ma_tran_khao_sat.md) · [Bài báo Dique](https://doi.org/10.1109/ACCESS.2022.3196642)

## 6. Giới hạn của kết quả trên tập test và mô phỏng

Phép chia theo nhóm ở Ngày 6 kiểm soát trùng vector đặc trưng giữa các tập, đồng thời cho phép train và test chứa luồng từ cùng ngày thu thập. Khi giữ riêng toàn bộ Friday, RF được huấn luyện lại trên Monday và Wednesday. Recall giảm **36,26 điểm phần trăm**, từ **99,7822%** trên test Ngày 6 xuống **63,5251%** trên Friday, trong khi FPR trên Friday vẫn ở mức **0,0429%**. Trên phần DDoS có trong test Ngày 6, RF phát hiện **19.391/19.404** luồng. Mức giảm khi giữ riêng Friday cho thấy đánh giá trên các phân vùng lấy từ cùng ngày thu thập có thể cho kết quả thuận lợi hơn khi mô hình được áp dụng sang ngày mới. [Recall theo nhãn Ngày 6](../results/day6_test_recall_by_label.csv) · [Giao thức và kết quả giữ riêng Friday](#3-kiểm-thử-theo-thứ-tự-ngày-thu-thập)

Trong phép thử Friday, ngày thu thập, họ tấn công, thành phần lớp và số luồng train cùng thay đổi. Tập hiện tại chỉ cho phép sắp xếp theo ngày thu thập vì thiếu `Timestamp`. Kết quả Friday vì thế định lượng mức suy giảm dưới các thay đổi kết hợp này. Phạm vi phép thử là RF. Tỷ lệ Drop mô phỏng của MLP trong RQ3 vẫn được ước lượng từ các điểm trên tập test Ngày 6. Để đánh giá mức độ tổng quát hóa của chính sách Drop, cần chấm MLP và phát lại trên một ngày hoặc mạng giữ riêng, với ngưỡng được chọn từ validation trước khi chấm. Một phép đo độ trễ đầu cuối cần tính thêm thu thập luồng, trích xuất đặc trưng và thực thi hành động. [Đo suy luận Ngày 6](Ngay_06.md) · [Phạm vi mô phỏng Ngày 7](Ngay_07.md)

## 7. Hướng phát triển

### 7.1. Đánh giá riêng ảnh hưởng của thời gian và họ tấn công chưa thấy

Khi giữ riêng Friday, recall của RF giảm xuống **63,5251%** trong điều kiện ngày thu thập và họ tấn công cùng thay đổi. Để ước lượng riêng từng ảnh hưởng, thực hiện hai phép thử với cả RF và MLP. Phép thử theo thời gian huấn luyện trên giai đoạn sớm và chấm giai đoạn muộn với các họ tấn công xuất hiện ở cả hai giai đoạn. Phép thử theo họ giữ một họ ngoài train và validation, rồi chấm họ đó trên các phiên giữ riêng trong cùng môi trường và thời đoạn tương đương. Chọn ngưỡng từ validation cho mỗi phép thử. [Giới hạn của phép thử Friday](#6-giới-hạn-của-kết-quả-trên-tập-test-và-mô-phỏng)

- **Dữ liệu cần có** — Bản ghi flow có `Timestamp`, mã phiên thu thập, nhãn Benign/Attack và nhãn họ tấn công. Cần nhiều phiên thu thập, có Benign ở mỗi giai đoạn và có họ tấn công lặp lại qua các giai đoạn.
- **Chỉ số cần đo** — Recall theo từng họ và số luồng dùng làm mẫu số, FPR trên Benign, AP và chênh lệch recall giữa các điều kiện. Ghi tỷ lệ Attack của từng tập để diễn giải AP.

### 7.2. Đánh giá độ ổn định của các nhóm đặc trưng

Quét AUC đơn biến và bỏ nhóm IAT mới phản ánh một phần tín hiệu mà RF sử dụng. Có thể thử bỏ từng nhóm đặc trưng còn lại, chẳng hạn độ dài gói, số gói và tốc độ luồng. So sánh mô hình đủ đặc trưng với từng biến thể trên cùng phân vùng, rồi lặp lại trên một ngày giữ riêng. Với mỗi biến thể, học lại tiền xử lý từ train và chọn ngưỡng theo cùng quy tắc trên validation. [Kết quả bỏ nhóm IAT](#2-huấn-luyện-lại-rf-sau-khi-bỏ-nhóm-iat)

- **Dữ liệu cần có** — Tập 77 đặc trưng hiện tại kèm nhãn gốc và mã nhóm, cùng một tập giữ riêng có cùng cách trích xuất đặc trưng.
- **Chỉ số cần đo** — Chênh lệch AP, recall theo họ và FPR trên test. Khi so sánh ở điểm vận hành ưu tiên recall, dùng chung ngân sách FPR trên validation và ghi FPR thực đo của từng biến thể trên test.

### 7.3. Chọn chính sách phản ứng theo chi phí chặn nhầm

Với một ngưỡng dùng chung trong demo, **345 luồng Benign** bị mô phỏng chặn. Phát lại cùng một tập điểm MLP cho hai chính sách. Chính sách hiện tại áp dụng Drop ở ngưỡng Max F1. Chính sách thử nghiệm cảnh báo ở ngưỡng thấp hơn và chỉ Drop khi điểm đạt ngưỡng cao hơn. Chọn cặp ngưỡng trên validation theo ngân sách chặn nhầm đã định trước, rồi giữ nguyên khi chấm test. [Kết quả mô phỏng RQ3](#5-rq3--tỷ-lệ-chặn-và-chặn-nhầm-khi-dùng-chính-sách-drop)

- **Dữ liệu cần có** — Điểm MLP và nhãn thật trên validation và test giữ riêng, gồm các luồng Benign từ nhiều ngày hoặc nhóm dịch vụ và các luồng Attack có nhãn theo họ.
- **Chỉ số cần đo** — Tỷ lệ Attack bị Drop theo từng họ, tỷ lệ Benign bị Drop, số cảnh báo trên 10.000 luồng và số luồng Attack được cảnh báo nhưng vẫn cho qua.

### 7.4. Đo hiệu năng đầu cuối của cơ chế phản ứng

Ngày 6 đo riêng suy luận từ đặc trưng đã chuẩn bị. Ngày 7 đo quyết định từ điểm đã lưu. Để đo đầu cuối, đưa bộ thu thập flow, trích xuất đặc trưng, MLP và cơ chế thực thi phản ứng vào cùng một môi trường kiểm thử, rồi phát lại lưu lượng đã gán nhãn. Ghi thời điểm quan sát gói đầu tiên, tạo đặc trưng, sinh điểm, phát cảnh báo hoặc xác nhận thực thi hành động. [Điều kiện đo suy luận](Ngay_06.md#2-đo-độ-trễ-suy-luận) · [Điều kiện đo quyết định](Ngay_07.md#3-đo-thời-gian-ra-quyết-định)

- **Dữ liệu cần có** — Bản ghi lưu lượng có dấu thời gian và nhãn đối chiếu, lưu lượng hợp lệ đại diện cho dịch vụ thử nghiệm, nhật ký từng công đoạn và nhật ký xác nhận thực thi trên cùng trục thời gian.
- **Chỉ số cần đo** — p50/p95 độ trễ từ khi quan sát luồng đến khi cảnh báo hoặc thực thi phản ứng, thông lượng theo luồng/giây, tỷ lệ hành động thực thi thành công trên số hành động được yêu cầu và tỷ lệ yêu cầu hợp lệ hoàn tất.
