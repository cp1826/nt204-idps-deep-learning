# Kế hoạch 10 ngày hoàn thành đồ án NT204

**Đề tài** — Khảo sát IDPS sử dụng Deep Learning, thực nghiệm phát hiện xâm nhập trên CIC-IDS2017 Cleaned và mô phỏng ngăn chặn.

**Lịch đề xuất** — 12–21/12/2026, khoảng 3–4 giờ làm việc chủ động mỗi ngày. Nếu bắt đầu vào ngày khác, dịch các mốc theo Ngày 1–10. Lịch dựa trên năm thẻ **NT204-Hệ thống, Tài liệu, Giữa kỳ, Deep Learning và Dataset** của đề cương đồ án, cùng bản tổng hợp công việc.

## Phạm vi và đầu ra ngày 10

| Yêu cầu | Sản phẩm để kiểm tra |
| --- | --- |
| **Khảo sát chi tiết** | Báo cáo có phương pháp tìm tài liệu, sơ đồ phân loại và nội dung về DNN, LSTM, Transformer, GNN, DRL. Đọc sâu sáu công trình trong đề cương, bổ sung nguồn gốc cho LSTM và những luận điểm còn thiếu bằng chứng. |
| **So sánh và hướng nghiên cứu** | Ma trận công trình và phần lập luận về dữ liệu phù hợp, chất lượng bằng chứng, độ trễ, triển khai và chặn nhầm. Mỗi hướng nghiên cứu tương lai đi kèm một phép kiểm chứng. |
| **Thực nghiệm phát hiện** | DNN dạng MLP và Transformer dạng bảng gọn nhẹ phân loại `Benign/Attack` trên cùng tập con của CIC-IDS2017 Cleaned. Có notebook hoặc script, bảng chỉ số, biểu đồ và hướng dẫn tái lập. |
| **Mô phỏng ngăn chặn** | Phát lại bản ghi đã chấm điểm trong Python để so sánh chính sách chỉ cảnh báo với chính sách chặn theo ngưỡng. Có bảng tỷ lệ chặn đúng/chặn nhầm, độ trễ xử lý, log và demo. |

**Ba câu hỏi nghiên cứu.** RQ1 hỏi mỗi kiến trúc cần loại dữ liệu nào và đảm nhiệm phát hiện hay phản ứng. RQ2 hỏi MLP và Transformer khác nhau ra sao về khả năng phát hiện, báo động nhầm và độ trễ trên cùng dữ liệu. RQ3 hỏi việc dùng điểm phát hiện để chặn ảnh hưởng thế nào đến luồng tấn công và luồng hợp lệ.

**Quyết định thực nghiệm.** Các tệp Parquet trong đề cương có hậu tố `no-metadata`. MLP và Transformer dạng bảng đều nhận cùng vector đặc trưng của một flow. Transformer xem mỗi đặc trưng là một phần tử đầu vào theo ý tưởng FT-Transformer. FlowTransformer trong bài khảo sát xử lý chuỗi flow, còn LSTM và GNN cần lần lượt dữ liệu có thứ tự hoặc quan hệ kết nối phù hợp. Ngày 5 có mốc chuyển sang Random Forest làm đối chứng nếu Transformer không chạy ổn với tài nguyên hiện có. Ghi đúng cặp mô hình thực tế trong báo cáo. [FT-Transformer, NeurIPS 2021](https://proceedings.neurips.cc/paper_files/paper/2021/hash/9d86d83f925f2149e9edb0ac3b49229c-Abstract.html), [Bài gốc FlowTransformer](https://arxiv.org/abs/2304.14746)

## Ngày 1 · 12/12 — Chốt phạm vi và sửa phần tổng quan

1. Rà thẻ **NT204-Hệ thống** và **Giữa kỳ**. Đưa ba yêu cầu của đề tài thành mục lục báo cáo gồm mở đầu, phương pháp khảo sát, tổng quan kỹ thuật, so sánh và hướng nghiên cứu, thực nghiệm và mô phỏng, kết luận. Gắn RQ1–RQ3 vào mục lục.
2. Sửa “Bối cảnhx” và viết phần bối cảnh, giới hạn phương pháp truyền thống, động lực dùng DL. Giải thích IDS phát hiện/cảnh báo, IPS ra quyết định phản ứng; mô tả ví dụ flow đi qua hai khâu. Sửa cách mô tả mất cân bằng thành so sánh số mẫu thật của mỗi lớp. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final)
3. Tạo thư mục làm việc `survey`, `experiment`, `results`, `report`, `demo`. Lập bảng theo dõi `yêu cầu | đầu ra | ngày chốt | trạng thái`. Kiểm tra truy cập sáu bài trong thẻ **Tài liệu** và tám Parquet ngay trong ngày để phát hiện sớm thiếu tệp hoặc thiếu toàn văn.

**Tổng kết cuối ngày.** Có mục lục gắn ba RQ, bản nháp tổng quan, danh sách sáu bài kèm tình trạng truy cập, danh sách tệp dữ liệu và một bảng theo dõi. Ghi tên nguồn hoặc tệp còn thiếu để xử lý đầu Ngày 2.

## Ngày 2 · 13/12 — Đọc nhóm bài nền, hoàn thiện DNN và LSTM, kiểm kê dữ liệu

1. Đọc bài survey ML/DL cho IDS/IPS IoT, bài DNN cho IDPS DoS và bài *Unknown, Atypical and Polymorphic Network Intrusion Detection*. Bổ sung một bài gốc cho mục LSTM/RNN, ưu tiên bài mô tả rõ loại đầu vào. Với mỗi bài, ghi mục tiêu, đầu vào, phương pháp, bộ dữ liệu, cách đánh giá, hạn chế và trang/bảng chứa bằng chứng. Phân biệt họ tấn công vắng mặt khi huấn luyện với khẳng định về zero-day ngoài thực tế. [Survey IoT](https://ieeexplore.ieee.org/document/9941074), [Bài DNN-IDPS](https://ieeexplore.ieee.org/document/9851436), [Survey về tấn công chưa biết](https://doi.org/10.1109/TNSM.2023.3298533), [Bài gốc RNN-IDS](https://doi.org/10.1109/ACCESS.2017.2762418)
2. Viết mục DNN và LSTM còn trống trong đề cương. Với DNN, mô tả vector flow đi qua MLP để sinh điểm tấn công. Với LSTM, mô tả cách tổ chức một chuỗi dữ liệu có thứ tự, đầu ra và chi phí tích lũy cửa sổ. Sửa cách diễn đạt trong thẻ **Deep Learning** về số tầng bằng cách gắn hiệu năng với dữ liệu và kết quả kiểm chứng.
3. Đọc schema và đếm nhãn từng tệp Parquet. Bổ sung các ô Attack đang trống trong bảng. Từ số liệu liệt kê trong Docs, tổng kiểm tra là **2.313.810 dòng, 1.977.318 Benign, 336.492 Attack (~14,54%)**. Xác nhận lại từ tệp, đếm cột đầu vào riêng với cột nhãn và ghi phiên bản nguồn. [Bản CIC-IDS2017 Cleaned trong đề cương](https://www.kaggle.com/datasets/dhoogla/cicids2017)

**Tổng kết cuối ngày.** Có bốn phiếu đọc, hai mục DNN/LSTM đã viết thành đoạn, bảng thống kê tám tệp ghi rõ nguồn và số nhãn thực đo. Nếu một tệp chưa đọc được, ghi trạng thái và dùng các tệp đã xác minh cho pipeline ngày sau.

## Ngày 3 · 14/12 — Hoàn thiện khung survey và khóa dữ liệu thử nghiệm

1. Đọc ba bài còn lại trong bộ sáu bài là E-GraphSAGE, FlowTransformer và nghiên cứu giảm thiểu Slow-rate DDoS bằng DRL/SDN. Với GNN xác định cạnh/nút và đối tượng được phân loại. Với Transformer xác định một phần tử đầu vào đại diện cho gì. Với DRL ghi vai trò của bộ phát hiện, chính sách phản ứng và cách bài đánh giá tác động tới lưu lượng hợp lệ ở mức khái niệm. [E-GraphSAGE](https://doi.org/10.1109/NOMS54207.2022.9789878), [FlowTransformer](https://arxiv.org/abs/2304.14746), [Nghiên cứu DRL/SDN](https://www.sciencedirect.com/science/article/pii/S1084804522000960)
2. Lập bảng với mỗi dòng là một công trình hoặc một lượt đánh giá. Cột gồm mục tiêu IDS/IPS, đầu vào, kiến trúc, nguồn dữ liệu, split, baseline, chỉ số, chi phí, cơ chế phản ứng và hạn chế. Ghi “không báo cáo” ở trường thiếu. Mở rộng từ sáu bài nòng cốt bằng hai truy vấn `"network intrusion detection" AND (DNN OR LSTM OR Transformer OR GNN)` và `"intrusion prevention" AND ("deep learning" OR "reinforcement learning")`. Chọn công trình có dữ liệu/phương pháp đánh giá rõ, ưu tiên nguồn gốc và bổ sung bài khi thiếu bằng chứng cho một nhóm. Lưu truy vấn, ngày tìm, số bài đã sàng lọc và lý do chọn hoặc loại.
3. Chốt bài toán nhị phân với các nhóm chính **Benign, DoS, DDoS**, cân nhắc thêm PortScan nếu đủ tài nguyên. Dùng bốn tệp Monday, DoS-Wednesday, DDoS-Friday và Portscan-Friday nếu chọn PortScan. Lọc các nhãn ngoài phạm vi khỏi thực nghiệm chính và công bố số lượng. Gộp DoS theo họ để đọc kết quả nhưng giữ tên nhãn gốc cho phân tích lỗi. Nếu cần thu nhỏ, lấy khoảng 100.000–150.000 flow theo tỷ lệ nhãn của tập con với seed cố định. Ưu tiên giảm dữ liệu train nếu đã khóa validation/test. [Nguồn CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html), [Nghiên cứu kiểm tra chất lượng CIC-IDS2017](https://intrusion-detection.distrinet-research.be/WTMC2021/)
4. Tạo các phân vùng khoảng **70/15/15**. Với bản không có mốc thời gian tin cậy, dùng chia có phân tầng gần đúng và gom vector đặc trưng trùng hệt về cùng phân vùng. Bỏ nhãn, tên tệp, ID và metadata khỏi đầu vào mô hình. Lưu chỉ mục/seed, danh sách cột, số mẫu và tỷ lệ lớp từng tập. Chỉ học phép biến đổi và trọng số lớp từ train. Giữ validation/test theo phân bố tự nhiên của tập con. Ghi giới hạn khi dùng split trong cùng benchmark.

**Tổng kết cuối ngày.** Hoàn thành phiếu đọc của sáu bài trong Docs và bài bổ sung, có ma trận nháp, bảng tập con, cấu hình split tái lập và xác nhận không có vector trùng hệt giữa các phân vùng. Chốt validation/test để dùng cho cả hai mô hình.

## Ngày 4 · 15/12 — Chạy DNN làm mốc so sánh

1. Viết notebook hoặc script đọc đúng split, xử lý giá trị thiếu/vô hạn, chuẩn hóa cột số và lưu bộ tiền xử lý. Chạy thử chu trình train → validation trên tập train nhỏ để bắt lỗi schema, kích thước đầu vào và xuất tệp.
2. Huấn luyện MLP, có thể khởi đầu với các tầng 128–64–32 và dừng sớm theo validation. Chạy cấu hình cơ bản trước. Nếu recall nhóm hiếm thấp, thử thêm một cấu hình có trọng số lớp từ train và ghi lý do lựa chọn bằng kết quả validation.
3. Xuất điểm dự đoán validation, checkpoint, cấu hình, thời gian huấn luyện và bảng chỉ số nháp. Vẽ sơ đồ pipeline dùng chung. Chuẩn bị hàm đánh giá để mô hình Ngày 5 dùng lại.

**Tổng kết cuối ngày.** MLP chạy từ dữ liệu đến kết quả validation. Có checkpoint, bộ tiền xử lý, log chạy và bảng AP, F1, FPR, recall theo họ kèm số mẫu. Có thể tải checkpoint để dự đoán lại trên vài dòng đã lưu.

## Ngày 5 · 16/12 — Chạy mô hình thứ hai và chốt cấu hình

1. Chạy Transformer dạng bảng gọn trên cùng bản ghi, đặc trưng và split. Dùng một cấu hình nhỏ, thử trên ít mẫu để kiểm tra đầu vào/ràng buộc bộ nhớ, rồi chạy tập train đã chốt. Ghi kiến trúc, số tham số và thời gian. Dùng cùng tiêu chí chọn cấu hình trên validation.
2. **Mốc quyết định sau khoảng hai giờ.** Nếu Transformer vẫn lỗi hoặc không thể chạy đến validation, chuyển sang Random Forest, sử dụng cùng tập dữ liệu, đặc trưng và quy tắc đánh giá. Nếu cần thu nhỏ tập train cho phần đối chứng chính, áp dụng cùng tập train mới cho cả hai mô hình. Báo cáo trung thực phương án đã dùng.
3. Chốt mỗi mô hình với ngưỡng chọn từ validation. Ghi ngưỡng tối ưu F1 và một điểm vận hành chung theo ngân sách báo động nhầm, chẳng hạn **FPR validation ≤ 1%**. Ở điểm vận hành, chọn ngưỡng có recall cao nhất trong ngân sách và báo cáo nếu chỉ có ngưỡng vô hiệu hóa cảnh báo đạt điều kiện. Chọn mô hình demo bằng kết quả validation ở điểm vận hành đó. Lưu ngưỡng và quy tắc mô phỏng trước khi chấm test.

**Tổng kết cuối ngày.** Có hai mô hình hoạt động, bảng so sánh validation, ngưỡng và cấu hình đã khóa. Có ghi nhận thời gian chạy và lý do chọn phương án dự phòng nếu dùng.

## Ngày 6 · 17/12 — Chấm test, đo độ trễ và phân tích lỗi

1. Dùng các cấu hình đã khóa để chấm cùng tập test. Xuất confusion matrix, accuracy, precision, recall, F1, FPR, ROC-AUC, AP và đường PR. Ghi tỷ lệ Attack của tập test ngay cạnh AP. Báo cáo recall theo họ kèm số mẫu và số lọt phát hiện. Giải thích hạn chế của accuracy trong dữ liệu lệch lớp bằng ví dụ từ kết quả thực đo.
2. Đo suy luận trên cùng máy và cùng batch size, ưu tiên batch 1 cho kịch bản từng flow. Làm nóng, ghi phần cứng, số lượt đo, p50/p95 và các bước được tính. Thời gian chờ thu thập đặc trưng hoặc kết thúc flow thuộc phạm vi đánh giá triển khai sau này.
3. Đọc mẫu FN theo họ và FP trên Benign, mô tả đặc điểm quan sát được. Kiểm tra số liệu từ bảng khớp confusion matrix. Xuất điểm, ID bản ghi và nhãn đối chiếu để dùng trong mô phỏng. Nếu kết quả bất thường, kiểm tra nhầm cột nhãn hoặc trùng dữ liệu trước khi viết diễn giải.

**Tổng kết cuối ngày.** Có bảng test chính thức, biểu đồ ROC/PR, confusion matrix, bảng độ trễ, phân tích FP/FN và tệp điểm dự đoán của mô hình demo. Mỗi bảng ghi phiên bản dữ liệu, tập sử dụng, số mẫu, seed và ngưỡng liên quan.

## Ngày 7 · 18/12 — Mô phỏng ngăn chặn và tạo demo

1. Viết trình phát lại bản ghi theo thứ tự mô phỏng cố định có seed. Mỗi bản ghi chứa ID, thời điểm giả lập và điểm dự đoán. Dùng cùng một tập điểm và cùng ngưỡng cho **P0** ghi cảnh báo và cho qua, **P1** ghi quyết định chặn flow khi điểm đạt ngưỡng. Tra nhãn thật sau khi chính sách đã ra quyết định để tính chỉ số.
2. Kiểm tra bằng bốn bản ghi giả với ngưỡng 0,80. Dùng 0,30 cho một flow hợp lệ được cho qua, 0,80 cho một flow tấn công ở đúng ngưỡng, 0,94 cho một flow tấn công trên ngưỡng và 0,85 cho một flow hợp lệ bị chấm điểm cao. Kết quả dự kiến của P0 là 3 cảnh báo, 0 chặn. P1 chặn 2/2 flow tấn công và chặn nhầm 1/2 flow hợp lệ trong kịch bản kiểm tra logic này. Nếu đủ thời gian, thêm chặn nguồn tạm thời với mã định danh nguồn giả và kiểm tra flow tới đúng lúc hết hạn.
3. Chạy trên điểm đầu ra của mô hình. Lưu log gồm `event_id`, thời gian mô phỏng, điểm, ngưỡng, chính sách, quyết định và lý do. Đo số cảnh báo/số quyết định chặn, **flow tấn công bị chặn / tổng flow tấn công**, **flow hợp lệ bị chặn / tổng flow hợp lệ**, p95 xử lý từng bản ghi. Ghi rõ có tính khâu suy luận hay chỉ tính quyết định từ điểm có sẵn. Mô tả đây là kết quả mô phỏng theo bản ghi flow.

**Tổng kết cuối ngày.** Có code chạy được, log của cùng một kịch bản cho P0/P1, bảng tác động và demo ngắn. P0 cho qua mọi flow, còn P1 có log kiểm chứng tại ngưỡng và cho trường hợp chặn nhầm.

## Ngày 8 · 19/12 — Viết phân tích so sánh và hướng nghiên cứu

1. Hoàn thành sơ đồ phân loại theo biểu diễn dữ liệu, cách học và vai trò IDS/IPS. Viết phân tích năm nhóm kiến trúc. Với mỗi nhóm, nêu một lợi thế, một hạn chế, điều kiện để lợi thế có ý nghĩa và trích dẫn. Đối chiếu bằng số chỉ khi bộ dữ liệu, split, nhãn và cách tính chỉ số tương thích.
2. Dùng kết quả của nhóm để trả lời RQ2/RQ3. Nêu mô hình nào phát hiện tốt hơn trong thiết lập đã đo, nhóm nào nhiều FN, đổi lại thời gian suy luận và chặn nhầm ra sao. Với phần survey, dùng bài về tấn công chưa biết để kiểm tra xem các nghiên cứu còn lại thực sự đánh giá tình huống nào.
3. Viết 3 hướng phát triển từ hạn chế quan sát được. **Họ tấn công chưa thấy:** giữ một họ ngoài train và đo recall họ đó. **Khả năng chuyển sang môi trường mới:** thử split theo ngày hoặc một bộ dữ liệu khác với đặc trưng tương thích và đo thay đổi FPR/recall. **Vận hành IPS:** xác thực đặc trưng có sẵn lúc quyết định và đo độ trễ quyết định, lưu lượng hợp lệ bị ảnh hưởng.

**Tổng kết cuối ngày.** Có chương khảo sát và so sánh đầy đủ, ma trận có DOI hoặc liên kết nguồn, phần thảo luận kết nối ba RQ và ba đề xuất đi kèm phương án kiểm chứng.

## Ngày 9 · 20/12 — Ghép báo cáo và kiểm tra khả năng tái lập

1. Ghép bối cảnh, survey, kết quả và kết luận thành bản hoàn chỉnh. Thêm hình kiến trúc, bảng thống kê nhãn, bảng hai mô hình, bảng IPS và một trích đoạn log. Đánh số bảng/hình và thống nhất trích dẫn theo mẫu môn học, hoặc IEEE nếu chưa có mẫu.
2. Viết README ngắn với nguồn dữ liệu, thư viện, phiên bản, thứ tự chạy và vị trí tệp kết quả. Chạy lại quy trình từ checkpoint và split đã lưu, đối chiếu số liệu xuất ra với bảng báo cáo. Chạy lại huấn luyện nếu kịp và ghi thời gian cùng biến động nếu có.
3. Soạn slide ngắn nếu cần bảo vệ. Đi theo thứ tự câu hỏi nghiên cứu, khảo sát, dữ liệu, so sánh, mô phỏng, hạn chế và hướng phát triển. Chuẩn bị ảnh chụp hoặc bản ghi demo dự phòng.

**Tổng kết cuối ngày.** Có bản báo cáo đầy đủ để rà lần cuối, phụ lục/README tái lập, bằng chứng chạy lại từ checkpoint và slide hoặc bản demo dự phòng nếu cần trình bày.

## Ngày 10 · 21/12 — Rà số liệu, tập demo và đóng gói nộp

1. Đối chiếu từng yêu cầu trong thẻ NT204-Hệ thống với mục và minh chứng tương ứng trong báo cáo. Rà số liệu, trích dẫn, nhãn trục, số mẫu theo họ, ngưỡng, phiên bản dữ liệu và giới hạn của mô phỏng.
2. Chạy thử demo từ đầu. Tập trả lời ba câu hỏi phản biện về lựa chọn DNN/Transformer hoặc đối chứng dự phòng, cách tránh rò rỉ và cách đo chặn nhầm. Chuẩn bị một ví dụ log cho từng chính sách để trình bày nhanh.
3. Xuất bản báo cáo cuối, gom notebook/script, README, cấu hình, bảng/biểu đồ, log và slide nếu cần. Mở lại file sau khi đóng gói, kiểm tra các đường dẫn chạy tương đối và thử đọc các kết quả đã xuất.

**Tổng kết cuối ngày.** Có gói nộp đọc được, báo cáo trả lời đủ RQ1–RQ3, hai mô hình có kết quả đối chứng và demo mô phỏng chạy lại được. Mỗi kết luận chính trong báo cáo truy được về một bài báo, một bảng đo hoặc một kịch bản demo.

## Mẫu ghi tổng kết hằng ngày

| Mục | Nội dung cần ghi |
| --- | --- |
| **Hoàn thành** | Tối đa 3 đầu việc đã xong, kèm số bài, số mẫu hoặc kết quả nếu có. |
| **Minh chứng** | Tên file/đường dẫn, phiên bản hoặc seed của kết quả. |
| **Đã kiểm tra** | Chỉ số, điều kiện chạy hoặc tiêu chí đã đối chiếu. |
| **Còn vướng** | Vấn đề cụ thể, phần bị ảnh hưởng và quyết định xử lý. |
| **Việc đầu tiên ngày mai** | Một hành động có thể làm ngay, ưu tiên việc chặn các bước phía sau. |
