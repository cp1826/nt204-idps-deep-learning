# Kế hoạch 10 ngày hoàn thành đồ án NT204 sau báo cáo giữa kỳ

**Đề tài** — IDPS sử dụng Deep Learning. Phần thực nghiệm đánh giá DNN và mô phỏng hai chế độ IDS/IPS trên các bản ghi luồng mạng CIC-IDS2017 Cleaned.

**Lịch đề xuất** — 12–21/12/2026, khoảng 3–4 giờ làm việc chủ động mỗi ngày. Ngày 1 đã hoàn thành. Các ngày 2–10 là lịch tiếp tục sau giữa kỳ và có thể dịch theo tiến độ thực tế.

## Tiến độ khi bắt đầu

| Nội dung | Bằng chứng hiện có | Việc tiếp theo |
| --- | --- | --- |
| Khảo sát và phạm vi | Slide 2–8 đã trình bày bối cảnh, năm hướng DNN, LSTM, Transformer, GNN, DRL và sáu công trình theo nhóm nền tảng, IDS, IPS. | Dùng lại phần khảo sát để lập ma trận và phân tích bằng chứng, ưu tiên các mục còn thiếu về cách đánh giá và hạn chế. |
| Thiết kế IDPS | Slide 9–11 chọn Dique làm tham chiếu và đề xuất chuỗi CIC-IDS2017 → tiền xử lý → DNN → quyết định Allow/Drop. Slide 12 đánh dấu khảo sát và thiết kế đã hoàn thành. | Chuyển sơ đồ thành pipeline, huấn luyện bộ phát hiện, phát lại điểm dự đoán và đo đầu ra. |
| Dữ liệu | Đã kiểm kê tám Parquet. Tổng số 2.313.810 dòng, gồm 1.977.318 Benign và 336.492 Attack. Mỗi tệp có 77 cột đặc trưng và một cột `Label`. | Chọn phạm vi nhãn, kiểm tra tương thích của các cột cần dùng, tạo tập thực nghiệm và chia train/validation/test. [Log kiểm kê](report/Ngay_02_kiem_ke.txt) |
| Ngày 1 | Đã lập đề cương, viết tổng quan và kiểm tra quyền truy cập sáu bài cùng danh mục dữ liệu. | Dùng báo cáo Ngày 1 làm nền cho báo cáo cuối kỳ. [Báo cáo Ngày 1](report/Ngay_01.md) |

## Phạm vi thực nghiệm và câu hỏi nghiên cứu

- **Dữ liệu và mô hình.** Chọn bài toán nhị phân Benign/Attack trên các nhóm Benign, DoS và DDoS. DNN dạng MLP là bộ phát hiện chính. Random Forest là đối chứng học máy phù hợp với hướng so sánh ML và DL ở slide 9. Cả hai dùng cùng bản ghi, cột đầu vào và phân vùng dữ liệu. Transformer, GNN, LSTM và DRL tiếp tục được phân tích trong khảo sát. Các hướng có yêu cầu bổ sung về chuỗi, đồ thị hoặc môi trường phản ứng được bàn trong phần khả năng triển khai và hướng phát triển.
- **Mô phỏng.** Dùng điểm do DNN sinh ra để chạy hai chế độ trên cùng bản ghi đã thu thập. Chế độ IDS cảnh báo khi đạt ngưỡng và cho qua mọi luồng. Chế độ IPS mô phỏng Drop khi đạt ngưỡng. Dique là tham chiếu kiến trúc. Chỉ số của bài Dique được trình bày kèm dữ liệu và cách đánh giá của bài.
- **RQ1.** Các công trình đã khảo sát dùng dữ liệu gì, đảm nhiệm chức năng gì và chứng minh hiệu quả đến đâu?
- **RQ2.** DNN và Random Forest khác nhau thế nào về khả năng phát hiện, FPR và độ trễ trên cùng tập test?
- **RQ3.** Khi áp dụng chính sách Drop theo ngưỡng, tỷ lệ luồng tấn công bị chặn và tỷ lệ luồng hợp lệ bị chặn nhầm là bao nhiêu?

## Ngày 1 · 12/12 — Chốt phạm vi và sửa phần tổng quan

1. Rà thẻ **NT204-Hệ thống** và **Giữa kỳ**. Đưa ba yêu cầu của đề tài thành mục lục báo cáo gồm mở đầu, phương pháp khảo sát, tổng quan kỹ thuật, so sánh và hướng nghiên cứu, thực nghiệm và mô phỏng, kết luận. Gắn RQ1–RQ3 vào mục lục.
2. Sửa “Bối cảnhx” và viết phần bối cảnh, giới hạn phương pháp truyền thống, động lực dùng DL. Giải thích IDS phát hiện/cảnh báo, IPS ra quyết định phản ứng; mô tả ví dụ flow đi qua hai khâu. Sửa cách mô tả mất cân bằng thành so sánh số mẫu thật của mỗi lớp. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final)
3. Tạo thư mục làm việc `survey`, `experiment`, `results`, `report`, `demo`. Lập bảng theo dõi `yêu cầu | đầu ra | ngày chốt | trạng thái`. Kiểm tra truy cập sáu bài trong thẻ **Tài liệu** và tám Parquet ngay trong ngày để phát hiện sớm thiếu tệp hoặc thiếu toàn văn.

**Tổng kết cuối ngày.** Có mục lục gắn ba RQ, bản nháp tổng quan, danh sách sáu bài kèm tình trạng truy cập, danh sách tệp dữ liệu và một bảng theo dõi. Ghi tên nguồn hoặc tệp còn thiếu để xử lý đầu Ngày 2.

## Ngày 2 · 13/12 — Chốt tập dữ liệu và giao thức thực nghiệm

1. Dùng trực tiếp kết quả kiểm kê. Chọn `Benign-Monday`, `DoS-Wednesday` và `DDoS-Friday`. Giữ nhãn `Benign`, bốn nhãn DoS (Hulk, GoldenEye, slowloris, Slowhttptest) và `DDoS`. Ghi riêng số mẫu bị loại theo phạm vi, gồm Heartbleed trong tệp Wednesday. Giữ nhãn gốc để tính recall theo từng nhóm sau này.
2. Kiểm tra tên và kiểu cột trên ba tệp, báo cáo tỷ lệ thiếu/vô hạn, giá trị bất thường và số bản ghi có cùng bộ đặc trưng nhưng khác nhãn. Ghi phiên bản CIC-IDS2017 Cleaned và xác định các cột dùng làm đầu vào. Đưa `Label`, tên tệp và mã định danh vào dữ liệu đối chiếu hoặc loại khỏi đầu vào mô hình.
3. Chốt DNN dạng MLP, Random Forest, tiêu chí chọn ngưỡng trên validation và hai chế độ mô phỏng. Nếu thời gian chạy hạn chế, đặt trước kích thước tập thử khoảng 100.000–150.000 luồng, ghi seed và phân bố nhãn trước/sau khi lấy mẫu. Dùng ghi chú ba bài nền để bổ sung liên hệ với đề tài vào ma trận. Ghi những kết luận hoặc số bảng vẫn cần kiểm chứng ở lần rà khảo sát cuối.

**Tổng kết cuối ngày.** Có bảng nhãn giữ/loại và số mẫu, bảng rà cột, quyết định dùng đầy đủ hay lấy mẫu và bản mô tả giao thức đối chứng. Nhóm biết chính xác tệp và nhãn nào sẽ đi vào pipeline Ngày 3.

## Ngày 3 · 14/12 — Tạo phân vùng và pipeline tiền xử lý

1. Tạo các phân vùng khoảng 70% train, 15% validation và 15% test. Với tệp thiếu thông tin thời gian tin cậy, dùng chia có phân tầng gần đúng theo nhãn gốc và gom các vector đặc trưng trùng hệt vào cùng phân vùng. Lưu seed, định danh bản ghi và phân bố nhãn từng tập. Kiểm tra giao nhau của định danh và vector đặc trưng giữa các tập.
2. Viết bước xử lý giá trị thiếu/vô hạn và chuẩn hóa cho MLP. Học các tham số biến đổi từ train, sau đó dùng lại cho validation/test. Random Forest dùng cùng cột và quy tắc xử lý thiếu với MLP. Ghi trong cấu hình phép chuẩn hóa mà mỗi mô hình dùng. Lưu bộ tiền xử lý để chạy lại lúc đánh giá.
3. Chạy thử đọc, tiền xử lý và tạo một batch hoặc lô dữ liệu mẫu. Kiểm tra số dòng đầu ra khớp nhãn và tập validation/test được giữ theo phân bố gốc của tập thực nghiệm đã chốt.

**Tổng kết cuối ngày.** Có mã tiền xử lý chạy được, cấu hình phân vùng cố định, bảng đếm nhãn từng tập và kết quả kiểm tra rò rỉ do bản ghi trùng. Hai mô hình có thể đọc đúng cùng phân vùng.

## Ngày 4 · 15/12 — Huấn luyện DNN và dựng đối chứng ML

1. Chạy MLP nhị phân trên một phần nhỏ của train để kiểm tra đầu vào và đầu ra. Sau đó huấn luyện với phân vùng đã chốt. Có thể bắt đầu với ba tầng ẩn 128–64–32, dùng early stopping trên validation và ghi lại cấu hình.
2. Huấn luyện Random Forest với cùng bản ghi và đặc trưng. Chạy cấu hình gọn để có kết quả đối chứng sớm. Giới hạn số lượt thử cấu hình để đủ thời gian khóa ngưỡng Ngày 5.
3. Lưu mô hình, seed, thời gian huấn luyện, phiên bản thư viện và điểm dự đoán validation của cả hai. Tải lại mô hình và đối chiếu dự đoán trên một lô đã lưu.

**Tổng kết cuối ngày.** Có hai mô hình chạy đến validation, tệp mô hình đã lưu, điểm validation và nhật ký cấu hình. Nếu tài nguyên hạn chế, ghi thời gian và kích thước tập train mà cả hai có thể chạy được.

## Ngày 5 · 16/12 — So sánh trên validation và chốt ngưỡng

1. So sánh F1, FPR, AP và recall từng nhóm trên validation. Nếu cần tinh chỉnh, ưu tiên thử một thay đổi có mục đích rõ, chẳng hạn trọng số lớp tính từ train. Ghi cấu hình thử và lý do giữ cấu hình cuối.
2. Chốt ngưỡng cho từng mô hình theo cùng quy tắc. Có thể báo cáo một ngưỡng tối ưu F1 và một ngưỡng tối đa recall trong ngân sách **FPR validation ≤ 1%**. Mức 1% là lựa chọn minh họa của đồ án. Ghi ngưỡng, recall và FPR thực đo, kể cả khi ngân sách dẫn tới rất ít cảnh báo.
3. Khóa mô hình, ngưỡng cho chế độ IDS/IPS và quy tắc mô phỏng trước khi xem test. Chọn điểm vận hành của DNN cho demo. Lưu cấu hình để dùng nguyên khi chấm tập test.

**Tổng kết cuối ngày.** Có bảng validation, hai cấu hình đã khóa và ngưỡng DNN dùng cho mô phỏng. Có thể tái tạo quyết định chọn ngưỡng từ tệp điểm validation.

## Ngày 6 · 17/12 — Chấm test và đo độ trễ phát hiện

1. Chạy hai mô hình trên cùng tập test với cấu hình đã khóa. Xuất confusion matrix, precision, recall, F1, FPR, ROC-AUC, AP và đường Precision–Recall. Ghi số mẫu, tỷ lệ Attack và recall theo nhãn gốc để nhìn nhóm bị bỏ sót.
2. Đo suy luận trên cùng máy với batch size 1, sau lượt làm nóng. Ghi p50/p95, số lượt đo và công đoạn được tính. Với đầu vào là flow đã có sẵn, ghi độ trễ của mô hình theo điều kiện đo này.
3. Xuất mã luồng, điểm DNN và nhãn thật cho Ngày 7. Đối chiếu tổng mẫu với confusion matrix, kiểm tra metric và phân tích một vài trường hợp FP/FN có căn cứ từ đặc trưng hoặc nhóm nhãn.

**Tổng kết cuối ngày.** Có bảng so sánh DNN/Random Forest trên test, biểu đồ, độ trễ và tệp điểm DNN để chạy mô phỏng. Bảng ghi rõ ngưỡng và điều kiện đo.

## Ngày 7 · 18/12 — Mô phỏng hai chế độ IDS và IPS

1. Viết trình phát lại bản ghi theo thứ tự cố định. Chế độ IDS ghi cảnh báo khi điểm đạt ngưỡng và cho qua tất cả. Chế độ IPS mô phỏng Drop khi điểm đạt ngưỡng. Hai chế độ nhận cùng một chuỗi điểm đã lưu. Dùng nhãn thật sau quyết định để chấm kết quả.
2. Kiểm tra luồng có điểm dưới, bằng và trên ngưỡng bằng một kịch bản nhỏ. Có một ca luồng hợp lệ bị Drop để minh họa chặn nhầm. Sau kiểm tra logic, chạy trên toàn bộ điểm DNN của tập test đã chốt.
3. Lưu mã luồng, điểm, ngưỡng, chế độ và hành động. Báo cáo số cảnh báo, số Drop, tỷ lệ Attack bị Drop, tỷ lệ Benign bị Drop và p95 thời gian ra quyết định từ điểm có sẵn. Với Drop theo ngưỡng trên từng luồng, hai tỷ lệ ở chế độ IPS phải khớp recall và FPR của DNN tại cùng ngưỡng. Dùng đối chiếu này để kiểm tra demo.

**Tổng kết cuối ngày.** Có mã mô phỏng chạy lại được, log hai chế độ, bảng kết quả từ tập test và demo có tình huống chặn nhầm. Nhóm phân biệt được thời gian suy luận ở Ngày 6 với thời gian ra quyết định ở Ngày 7.

## Ngày 8 · 19/12 — Hoàn thiện ma trận khảo sát và thảo luận

1. Tái sử dụng ba nhóm trong slide giữa kỳ. Với sáu công trình, thêm cột về dữ liệu/đơn vị dự đoán, vai trò IDS/IPS, giao thức đánh giá, kết quả, ưu điểm và hạn chế. Ghi “không báo cáo” nếu bài thiếu thông tin. Với nguồn chỉ có tóm tắt, giới hạn nhận định theo phần đã xác minh.
2. Dùng kết quả thực nghiệm để trả lời RQ2–RQ3. Đối chiếu với Dique theo sự tương đồng về luồng xử lý phát hiện → phản ứng và ghi rõ khác biệt về benchmark, đơn vị đánh giá hoặc cơ chế phản ứng khi trình bày số liệu. Bổ sung nguồn LSTM có mô tả đơn vị thời gian nếu còn thiếu. [Corsini và cộng sự](https://arxiv.org/abs/2106.07961)
3. Chọn hướng phát triển từ hạn chế quan sát được. Ví dụ, giữ một họ tấn công ngoài train để đo recall trên họ chưa thấy, kiểm tra mô hình trên thời đoạn hoặc mạng khác, hoặc đánh giá khả năng tích hợp điểm phát hiện vào một cơ chế phản ứng trong môi trường kiểm thử. Nêu phép đo và dữ liệu cần có cho từng hướng.

**Tổng kết cuối ngày.** Có ma trận sáu công trình có nguồn, phần phân tích ưu/nhược điểm, câu trả lời cho ba RQ và các hướng phát triển gắn với hạn chế cụ thể.

## Ngày 9 · 20/12 — Viết báo cáo cuối kỳ và kiểm tra khả năng tái lập

1. Ghép tổng quan đã có, phương pháp khảo sát, ma trận, thực nghiệm và thảo luận. Thêm sơ đồ IDPS cuối cùng, bảng nhãn, bảng kết quả hai mô hình và một ví dụ log IDS/IPS. Ghi tỷ lệ theo đúng mẫu số và trích nguồn theo mẫu môn học.
2. Viết hướng dẫn lấy đúng bản dữ liệu, thư viện và thứ tự chạy. Chạy lại tiền xử lý, đánh giá và demo từ cấu hình hoặc mô hình đã lưu. Đối chiếu bảng sinh ra với bản thảo, đặc biệt ở ngưỡng, tên tập và số mẫu.
3. Nếu có phần bảo vệ, tái sử dụng slide mở đầu và khảo sát giữa kỳ. Thay phần “Hướng thực nghiệm” bằng giao thức đã chạy, kết quả test, demo và giới hạn. Chuẩn bị ảnh hoặc bản ghi demo dự phòng.

**Tổng kết cuối ngày.** Có bản báo cáo đầy đủ, hướng dẫn tái lập, bảng/biểu đồ khớp kết quả chạy lại và bản trình bày cập nhật nếu môn học yêu cầu.

## Ngày 10 · 21/12 — Rà yêu cầu giảng viên và đóng gói nộp

1. Đối chiếu ba yêu cầu với minh chứng tương ứng. Khảo sát có nguồn và phương pháp chọn bài. So sánh có ưu/nhược và hướng tương lai. Thực nghiệm có giao thức, bảng test và mô phỏng IDS/IPS.
2. Rà số liệu, trích dẫn và giới hạn. Chạy lại demo cho một luồng tấn công và một luồng hợp lệ. Chuẩn bị giải thích lựa chọn DNN, cách ngăn rò rỉ giữa phân vùng và cách tính tỷ lệ chặn nhầm.
3. Đóng gói báo cáo, mã, cấu hình, log, kết quả, hướng dẫn chạy và slide nếu yêu cầu. Mở lại các tệp trong gói để kiểm tra đường dẫn, biểu đồ và khả năng đọc.

**Tổng kết cuối ngày.** Có bộ nộp gồm báo cáo trả lời ba RQ, kết quả hai mô hình trên cùng test và demo IDS/IPS tái lập được. Mỗi kết luận chính có thể truy về bài báo, kết quả đánh giá hoặc log mô phỏng.

## Mẫu ghi tổng kết hằng ngày

| Mục | Nội dung cần ghi |
| --- | --- |
| **Hoàn thành** | Tối đa 3 đầu việc đã xong, kèm số bài, số mẫu hoặc kết quả nếu có. |
| **Minh chứng** | Tên file/đường dẫn, phiên bản hoặc seed của kết quả. |
| **Đã kiểm tra** | Chỉ số, điều kiện chạy hoặc tiêu chí đã đối chiếu. |
| **Còn vướng** | Vấn đề cụ thể, phần bị ảnh hưởng và quyết định xử lý. |
| **Việc đầu tiên ngày mai** | Một hành động có thể làm ngay, ưu tiên việc chặn các bước phía sau. |
