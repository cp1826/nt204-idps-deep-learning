# Kế hoạch 10 ngày hoàn thành đồ án NT204 — phạm vi đầy đủ 8 tệp

**Đề tài** — IDPS sử dụng Deep Learning. Phần thực nghiệm đánh giá DNN và mô phỏng hai chế độ IDS/IPS trên các bản ghi luồng mạng CIC-IDS2017 Cleaned, dùng **toàn bộ 8 tệp dữ liệu** (không giới hạn ở DoS/DDoS) để kết luận tổng quát hơn.

**Lịch đề xuất** — 10 ngày làm việc chủ động, khoảng 3–4 giờ/ngày, bắt đầu từ ngày bạn triển khai và dịch theo tiến độ thực tế (ví dụ Ngày 1 = 24/12, Ngày 10 = 2/1 — chỉ là mốc minh họa).

Đây là kế hoạch hiện hành cho đợt thực nghiệm trên 8 tệp. Có thể dùng lại khảo sát, thiết kế, mã huấn luyện và mã mô phỏng từ đợt DoS/DDoS. Tạo lại phân vùng, huấn luyện hai mô hình, chọn ngưỡng và đo các chỉ số cho từng giao thức mới. Lưu đầu ra theo từng đợt chạy để truy vết đúng tập dữ liệu, checkpoint và ngưỡng.

## Tiến độ khi bắt đầu (bối cảnh có sẵn, không phải việc cần làm lại)

| Nội dung | Bằng chứng hiện có |
| --- | --- |
| Khảo sát và phạm vi | Slide giữa kỳ đã trình bày bối cảnh, năm hướng DNN, LSTM, Transformer, GNN, DRL và sáu công trình theo nhóm nền tảng, IDS, IPS. |
| Thiết kế IDPS | Slide giữa kỳ chọn Dique làm tham chiếu và đề xuất chuỗi CIC-IDS2017 → tiền xử lý → DNN → quyết định Allow/Drop. |
| Dữ liệu | Đã kiểm đếm trực tiếp cả 8 tệp Parquet cục bộ của CIC-IDS2017 Cleaned V3. Bảng Ngày 1 ghi số dòng trước khi làm sạch và chia tập. |

## Phạm vi thực nghiệm và câu hỏi nghiên cứu

- **Dữ liệu và mô hình.** Dùng **toàn bộ 8 tệp**, bài toán nhị phân Benign/Attack. DNN dạng MLP là bộ phát hiện chính, Random Forest là đối chứng học máy. Cả hai dùng cùng bản ghi, cột đầu vào và phân vùng dữ liệu. Giữ nhãn gốc đầy đủ (14 loại Attack + Benign) để tính recall theo từng loại. Transformer, GNN, LSTM và DRL tiếp tục được phân tích trong phần khảo sát, không train thực nghiệm.
- **Cỡ mẫu của ba nhãn siêu hiếm.** Tính trên dữ liệu nguồn, `Infiltration` có 36 mẫu, `Web Attack - Sql Injection` có 21 mẫu và `Heartbleed` có 11 mẫu. Giữ cả ba trong phạm vi thực nghiệm. Trong mỗi bảng recall, ghi số mẫu phát hiện trên tổng số mẫu của nhãn ở tập đang chấm (ví dụ 80% (4/5 mẫu)) và chú thích rằng kết quả chỉ mang tính minh họa vì cỡ mẫu nhỏ. Nếu tập đang chấm có 0 mẫu của nhãn, ghi `N/A (0 mẫu)`.
- **Mô phỏng.** Dùng điểm do DNN sinh ra để chạy hai chế độ trên cùng bản ghi test. IDS cảnh báo khi đạt ngưỡng và cho qua mọi luồng. IPS mô phỏng Drop khi đạt ngưỡng. Dique là tham chiếu kiến trúc.
- **RQ1.** Các công trình đã khảo sát dùng dữ liệu gì, đảm nhiệm chức năng gì và chứng minh hiệu quả đến đâu?
- **RQ2.** DNN và Random Forest khác nhau thế nào về khả năng phát hiện, FPR và độ trễ, trên **toàn bộ các họ tấn công** chứ không chỉ DoS/DDoS?
- **RQ3.** Khi áp dụng chính sách Drop theo ngưỡng, tỷ lệ luồng tấn công bị chặn và tỷ lệ luồng hợp lệ bị chặn nhầm là bao nhiêu?
- **RQ4.** Khi giữ riêng toàn bộ `*-Friday` (gồm DDoS, Botnet, Portscan — ba họ tấn công khác nhau, cùng một ngày thu thập) làm test, mô hình tổng quát hóa ra sao so với chia ngẫu nhiên theo nhóm?

## Ngày 1 — Tổng quan, đề cương và kiểm kê đầy đủ 8 tệp

1. Rà thẻ **NT204-Hệ thống** và **Giữa kỳ**. Đưa ba yêu cầu của đề tài thành mục lục báo cáo gồm mở đầu, phương pháp khảo sát, tổng quan kỹ thuật, so sánh và hướng nghiên cứu, thực nghiệm và mô phỏng, kết luận. Gắn RQ1–RQ4 vào mục lục.
2. Viết phần bối cảnh: giới hạn phương pháp dựa trên chữ ký, động lực dùng DL, giải thích IDS phát hiện/cảnh báo và IPS ra quyết định phản ứng, mô tả ví dụ flow đi qua hai khâu. Mô tả mất cân bằng bằng số mẫu thật của mỗi lớp (không chỉ nói chung chung). [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final)
3. Tạo thư mục làm việc `survey`, `experiment`, `results`, `report`, `demo`. Lập bảng theo dõi `yêu cầu | đầu ra | ngày chốt | trạng thái`. Kiểm tra truy cập sáu bài trong thẻ **Tài liệu**.
4. Dùng bảng kiểm kê đã đối chiếu với cả 8 tệp Parquet để chốt số dòng và phân bố nhãn gốc. Đối chiếu lại khi đổi nguồn dữ liệu.

   | Tệp | Nhãn gốc | Số lượng |
   | --- | --- | ---: |
   | `Benign-Monday` | Benign | 458.831 |
   | `Botnet-Friday` | Benign | 174.601 |
   | | Bot | 1.437 |
   | `Bruteforce-Tuesday` | Benign | 380.564 |
   | | FTP-Patator | 5.931 |
   | | SSH-Patator | 3.219 |
   | `DDoS-Friday` | Benign | 93.250 |
   | | DDoS | 128.014 |
   | `DoS-Wednesday` | Benign | 391.235 |
   | | DoS Hulk | 172.846 |
   | | DoS GoldenEye | 10.286 |
   | | DoS slowloris | 5.385 |
   | | DoS Slowhttptest | 5.228 |
   | | Heartbleed | **11** |
   | `Infiltration-Thursday` | Benign | 207.594 |
   | | Infiltration | **36** |
   | `Portscan-Friday` | Benign | 117.566 |
   | | PortScan | 1.956 |
   | `WebAttacks-Thursday` | Benign | 153.677 |
   | | Web Attack – Brute Force | 1.470 |
   | | Web Attack – XSS | 652 |
   | | Web Attack – Sql Injection | **21** |
   | **Tổng** | | **2.313.810** (Benign 1.977.318, Attack 336.492, tỷ lệ Attack 14,54%) |

5. **Ghi nhận lỗi encoding ở ba nhãn WebAttacks.** DuckDB và PyArrow đều đọc được ký tự thay thế `U+FFFD` trong giá trị `Label` của tệp cục bộ. Log kiểm kê trước đây hiển thị ký tự này thành `・ｽ`. Dùng tiền tố và hậu tố ổn định để chuẩn hóa nhãn ở Ngày 2.

**Tổng kết cuối ngày.** Có mục lục gắn bốn RQ, bản nháp tổng quan, danh sách sáu bài kèm tình trạng truy cập, và bảng nhãn đầy đủ 8 tệp (kể cả ba nhãn siêu hiếm và lỗi encoding đã phát hiện).

## Ngày 2 — Chốt phạm vi toàn bộ 8 tệp và giao thức thực nghiệm

1. Chốt dùng **cả 8 tệp**, không loại tệp hay nhãn nào — kể cả Infiltration, Heartbleed và Web Attack – Sql Injection (áp dụng cảnh báo cỡ mẫu khi báo cáo, như đã nêu ở phần Phạm vi). Giữ nhãn gốc để tính recall theo từng nhóm.
2. **Chuẩn hóa ba nhãn WebAttacks.** Nhận diện nhãn theo tiền tố `Web Attack` và ba hậu tố `Brute Force`, `XSS`, `Sql Injection`. Ghi `ascii()` của các giá trị `Label` để đối chiếu ký tự, kiểm tra số dòng lần lượt là 1.470, 652 và 21, rồi chuẩn hóa thành `Web Attack - Brute Force`, `Web Attack - XSS` và `Web Attack - Sql Injection`. Xác nhận cả 2.143 luồng Attack của `WebAttacks-Thursday` đều được ánh xạ và giữ nguyên tổng số dòng.
3. Kiểm tra tên và kiểu cột trên **cả 8 tệp**, báo cáo tỷ lệ thiếu/vô hạn, giá trị bất thường. Ghi phiên bản CIC-IDS2017 Cleaned và xác định các cột dùng làm đầu vào (các tệp khác nhau từng có lệch kiểu số nguyên ở một vài cột — cần rà đủ cho 8 tệp, không chỉ 3 tệp như lần đọc thử Ngày 1).
4. Chốt DNN dạng MLP, Random Forest, tiêu chí chọn ngưỡng trên validation (Max F1 và Max recall với FPR ≤ 1%) và hai chế độ mô phỏng IDS/IPS.

**Tổng kết cuối ngày.** Có bảng rà cột đầy đủ 8 tệp, quyết định chính thức giữ toàn bộ nhãn (kèm cảnh báo ba nhãn siêu hiếm), tên nhãn WebAttacks đã sửa encoding và xác nhận khớp số dòng, và bản mô tả giao thức đối chứng.

## Ngày 3 — Làm sạch, chia tập và xây dựng pipeline tiền xử lý

1. Ghép 2.313.810 luồng từ 8 tệp theo kiểu cột thống nhất đã chốt ở Ngày 2. Nhóm bản ghi theo 77 đặc trưng. Loại các nhóm có cùng vector đặc trưng nhưng chứa cả Benign và Attack. Ghi số luồng bị loại theo tệp và nhãn gốc.
2. Chia khoảng 70% train, 15% validation và 15% test theo `group_id`. Giữ toàn bộ bản ghi trong mỗi nhóm ở cùng một tập. Lưu seed, định danh bản ghi và phân bố nhãn từng tập. Kiểm tra số mẫu của `Infiltration`, `Heartbleed` và `Web Attack - Sql Injection` trong cả ba tập rồi ghi nhận các ô có 0 mẫu.
3. Dùng chung 77 đặc trưng và quy tắc tiền xử lý cho hai mô hình. Kiểm tra giá trị thiếu/vô hạn. Chặn dưới ở `0` cho `Flow Duration`. Winsorize `Fwd Header Length`, `Bwd Header Length` và `Fwd Seg Size Min` với cận dưới `0` và cận trên là phân vị **99,9%** (`quantile_disc`) của các giá trị không âm trên train. Áp dụng cùng cận cho cả ba tập. MLP chuẩn hóa thêm bằng `StandardScaler` học từ ma trận `float32` của train sau clip.
4. Kiểm tra trùng theo đúng 77 giá trị đầu vào của Random Forest (sau clip và ép `float32`) và MLP (sau `StandardScaler`). Với từng biểu diễn, loại toàn bộ nhóm chứa cả Benign và Attack. Với các nhóm còn lại xuất hiện ở nhiều tập, giữ các luồng ở tập có ưu tiên cao nhất theo thứ tự **test → validation → train**. Giữ các bản ghi của mỗi nhóm nguồn trong phân vùng đã gán. Sau mỗi lượt lọc, học lại cận clip và scaler từ train còn lại rồi kiểm tra lại cả hai biểu diễn cho đến khi có **0 vector trùng giữa các tập** và **0 nhóm mâu thuẫn nhãn**.
5. Lưu Parquet, bộ tiền xử lý và kết quả từng lượt lọc. Tải lại và kiểm tra một lô mỗi tập, đối chiếu số luồng bị loại, tỷ lệ chia thực tế, định danh nguồn và phân bố nhãn. Dùng cùng tập bản ghi cuối cùng cho MLP và Random Forest ở Ngày 4.

**Tổng kết cuối ngày.** Có `data/cicids2017_full_scope_split.parquet`, `data/mlp_preprocessing_full_scope.joblib`, bảng đếm nhãn từng tập kèm cảnh báo cỡ mẫu và kết quả xác nhận không có vector trùng giữa các tập ở đầu vào của cả hai mô hình.

**Kết quả đã chốt.** Train **1.598.963**, validation **344.201**, test **346.831**. Cận cuối của `Fwd Header Length` là **0–8.544**. Cả hai đầu vào có **0 vector trùng giữa các tập**. [Báo cáo Ngày 3](report/Ngay_03_full_scope.md)

## Ngày 4 — Huấn luyện DNN và dựng đối chứng ML trên dữ liệu đầy đủ

1. Chạy MLP nhị phân trên một phần nhỏ của train để kiểm tra đầu vào/đầu ra, sau đó huấn luyện với phân vùng đã chốt. Bắt đầu với ba tầng ẩn 128–64–32, dùng early stopping trên validation.
2. Huấn luyện Random Forest với cùng bản ghi và đặc trưng (ví dụ 30 cây, `max_depth=18`, `min_samples_leaf=2` làm điểm khởi đầu). Ghi số luồng train sau làm sạch và chia nhóm, cùng thời gian huấn luyện thực tế.
3. Lưu mô hình, seed, thời gian huấn luyện, phiên bản thư viện và điểm dự đoán validation của cả hai. Tải lại mô hình và đối chiếu dự đoán trên một lô đã lưu.

**Tổng kết cuối ngày.** Có hai mô hình train trên toàn bộ phạm vi 8 tệp, tệp mô hình đã lưu, điểm validation và nhật ký cấu hình.

## Ngày 5 — So sánh trên validation và chốt ngưỡng

1. So sánh F1, FPR, AP và recall từng nhóm trên validation (lưu ý ba nhãn siêu hiếm chỉ mang tính minh họa). Nếu cần tinh chỉnh, ưu tiên thử một thay đổi có mục đích rõ, ghi lại cấu hình thử và lý do giữ cấu hình cuối.
2. Chốt ngưỡng cho từng mô hình: một ngưỡng tối ưu F1 và một ngưỡng tối đa recall trong ngân sách FPR validation ≤ 1%. Ghi ngưỡng, recall và FPR thực đo.
3. Khóa mô hình (hash SHA-256 checkpoint), ngưỡng cho chế độ IDS/IPS và quy tắc mô phỏng **trước khi xem test**. Lưu cấu hình JSON để dùng nguyên khi chấm tập test.

**Tổng kết cuối ngày.** Có bảng so sánh validation, hai cấu hình đã khóa và ngưỡng DNN dùng cho mô phỏng.

## Ngày 6 — Chấm test, đo độ trễ, recall theo nhãn có cảnh báo cỡ mẫu

1. Chạy hai mô hình trên cùng tập test với cấu hình đã khóa. Xuất confusion matrix, precision, recall, F1, FPR, ROC-AUC, AP và đường Precision–Recall.
2. Lập bảng recall với đủ 14 nhãn Attack, ghi số luồng phát hiện và tổng số luồng test của từng nhãn. Giữ dòng `N/A (0 mẫu)` cho nhãn vắng mặt và ghi chú cỡ mẫu nhỏ cho ba nhãn siêu hiếm.
3. Đo suy luận trên cùng máy, batch size 1, sau lượt làm nóng, ghi p50/p95.
4. Xuất mã luồng, điểm DNN và nhãn thật cho Ngày 7. Đối chiếu tổng mẫu với confusion matrix, phân tích một vài trường hợp FP/FN có căn cứ.

**Tổng kết cuối ngày.** Có bảng so sánh DNN/Random Forest trên test đầy đủ, biểu đồ, độ trễ, recall theo nhãn kèm chú thích cỡ mẫu, và tệp điểm DNN để chạy mô phỏng.

## Ngày 7 — Mô phỏng hai chế độ IDS và IPS trên test đầy đủ

1. Viết trình phát lại bản ghi theo thứ tự cố định. IDS ghi cảnh báo khi điểm đạt ngưỡng và cho qua tất cả. IPS mô phỏng Drop khi điểm đạt ngưỡng. Dùng nhãn thật sau quyết định để chấm kết quả.
2. Kiểm tra luồng có điểm dưới, bằng và trên ngưỡng bằng một kịch bản nhỏ, có một ca luồng hợp lệ bị Drop để minh họa chặn nhầm. Sau kiểm tra logic, chạy trên toàn bộ điểm DNN của tập test Ngày 6.
3. Lưu mã luồng, điểm, ngưỡng, chế độ và hành động. Báo cáo số cảnh báo, số Drop, tỷ lệ Attack bị Drop, tỷ lệ Benign bị Drop và p95 thời gian ra quyết định. Hai tỷ lệ ở chế độ IPS phải khớp recall và FPR của DNN tại cùng ngưỡng — dùng đối chiếu này để kiểm tra demo.

**Tổng kết cuối ngày.** Có mã mô phỏng chạy lại được, log hai chế độ, bảng kết quả từ tập test đầy đủ và demo có tình huống chặn nhầm.

## Ngày 8 — RQ4: giữ riêng Friday và hoàn thiện ma trận khảo sát

1. Chạy một giao thức đánh giá riêng với **cả ba tệp Friday** (`DDoS-Friday`, `Botnet-Friday`, `Portscan-Friday`) làm test. Lấy train và validation từ Monday đến Thursday, đồng thời loại khỏi hai tập này các nhóm có vector đặc trưng trùng với Friday và ghi số luồng bị loại. Kiểm tra giao nhau giữa cả ba tập. Huấn luyện lại MLP và Random Forest, học tiền xử lý từ train và khóa ngưỡng theo cùng quy tắc trên validation của giao thức này. Chấm Friday sau khi khóa ngưỡng. Báo cáo recall và số mẫu riêng cho `DDoS`, `Bot` và `PortScan`, cùng FPR trên Benign. Khi đối chiếu với phép chia theo nhóm, dùng cùng ba nhãn và ghi rõ ngày thu thập, họ tấn công có mặt trong train và thành phần tập đánh giá cùng thay đổi.
2. Hoàn thiện ma trận khảo sát sáu công trình: thêm cột dữ liệu/đơn vị dự đoán, vai trò IDS/IPS, giao thức đánh giá, kết quả, ưu điểm và hạn chế. Ghi "không báo cáo" nếu bài thiếu thông tin.
3. Dùng kết quả thực nghiệm trả lời RQ2–RQ4. Đối chiếu với Dique theo sự tương đồng về luồng xử lý phát hiện → phản ứng, ghi rõ khác biệt về benchmark hoặc cơ chế phản ứng khi trình bày số liệu.
4. Chọn hướng phát triển từ hạn chế quan sát được (ví dụ: so sánh thêm một ablation phạm vi hẹp — chỉ DoS/DDoS — với phạm vi đầy đủ, nếu còn thời gian, để minh họa mức độ kết luận thay đổi theo phạm vi nhãn).

**Tổng kết cuối ngày.** Có bảng recall theo họ tấn công khi giữ riêng Friday, ma trận khảo sát hoàn thiện, câu trả lời cho cả bốn RQ và các hướng phát triển gắn với hạn chế cụ thể.

## Ngày 9 — Viết báo cáo cuối kỳ và kiểm tra khả năng tái lập

1. Ghép tổng quan, phương pháp khảo sát, ma trận, thực nghiệm và thảo luận. Thêm sơ đồ IDPS cuối cùng, bảng nhãn đầy đủ 8 tệp, bảng kết quả hai mô hình và một ví dụ log IDS/IPS. Ghi tỷ lệ theo đúng mẫu số, nêu rõ cảnh báo cỡ mẫu cho ba nhãn siêu hiếm.
2. Viết hướng dẫn lấy đúng bản dữ liệu, thư viện và thứ tự chạy. Chạy lại tiền xử lý, đánh giá và demo từ cấu hình/mô hình đã lưu. Đối chiếu bảng sinh ra với bản thảo, đặc biệt ở ngưỡng, tên tập và số mẫu.
3. Nếu có phần bảo vệ, tái sử dụng slide mở đầu và khảo sát giữa kỳ, thay phần "Hướng thực nghiệm" bằng giao thức đã chạy, kết quả test, demo và giới hạn (bao gồm phát hiện khi giữ riêng Friday ở RQ4).

**Tổng kết cuối ngày.** Có bản báo cáo đầy đủ, hướng dẫn tái lập, bảng/biểu đồ khớp kết quả chạy lại và bản trình bày cập nhật nếu môn học yêu cầu.

## Ngày 10 — Rà yêu cầu giảng viên và đóng gói nộp

1. Đối chiếu ba yêu cầu của đề tài với minh chứng tương ứng. Khảo sát có nguồn và phương pháp chọn bài. So sánh có ưu/nhược và hướng tương lai. Thực nghiệm có giao thức, bảng test đầy đủ 8 tệp và mô phỏng IDS/IPS.
2. Rà số liệu, trích dẫn và giới hạn — đặc biệt nhắc lại cảnh báo cỡ mẫu cho Infiltration, Heartbleed, Web Attack – Sql Injection ở mọi nơi chúng xuất hiện. Chạy lại demo cho một luồng tấn công và một luồng hợp lệ.
3. Đóng gói báo cáo, mã, cấu hình, log, kết quả, hướng dẫn chạy và slide nếu yêu cầu. Mở lại các tệp trong gói để kiểm tra đường dẫn, biểu đồ và khả năng đọc.

**Tổng kết cuối ngày.** Có bộ nộp gồm báo cáo trả lời bốn RQ, kết quả hai mô hình trên cùng test đầy đủ 8 tệp và demo IDS/IPS tái lập được.

## Mẫu ghi tổng kết hằng ngày

| Mục | Nội dung cần ghi |
| --- | --- |
| **Hoàn thành** | Tối đa 3 đầu việc đã xong, kèm số bài, số mẫu hoặc kết quả nếu có. |
| **Minh chứng** | Tên file/đường dẫn, phiên bản hoặc seed của kết quả. |
| **Đã kiểm tra** | Chỉ số, điều kiện chạy hoặc tiêu chí đã đối chiếu. |
| **Còn vướng** | Vấn đề cụ thể, phần bị ảnh hưởng và quyết định xử lý. |
| **Việc đầu tiên ngày mai** | Một hành động có thể làm ngay, ưu tiên việc chặn các bước phía sau. |
