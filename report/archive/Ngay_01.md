# Ngày 1 · Tổng quan và đề cương đồ án NT204

**IDPS sử dụng Deep Learning · 12/12/2026**

Đã chốt phạm vi IDPS cấp mạng, xác minh nguồn của sáu công trình và đối chiếu đủ tám tên tệp CIC-IDS2017 Cleaned với danh mục Kaggle. Bốn công trình có bản toàn văn đọc được. Hai công trình còn lại có tóm tắt để sàng lọc và cần bổ sung toàn văn trước khi trích kết quả chi tiết.

## 1. Tổng quan

### Bối cảnh

Khi một dịch vụ nhận nhiều kết nối ngắn trong thời gian gần nhau, người vận hành cần biết lưu lượng đó đến từ nhu cầu sử dụng hợp lệ hay có dấu hiệu gây gián đoạn dịch vụ. Một bản ghi luồng mạng (*flow*) tóm tắt cuộc trao đổi bằng các thuộc tính như thời lượng, số gói và số byte. Hệ thống phát hiện xâm nhập (IDS) phân tích dữ liệu quan sát được và phát cảnh báo. Hệ thống ngăn chặn xâm nhập (IPS) còn có thể áp dụng chính sách phản ứng. Một cảnh báo nhầm làm tăng công việc rà soát, trong khi một quyết định chặn nhầm có thể ảnh hưởng trực tiếp đến người dùng hợp lệ. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final), [E-GraphSAGE](https://arxiv.org/pdf/2103.16329)

### Hạn chế của phương pháp dựa trên chữ ký

Một chữ ký mô tả mẫu cần tìm trong lưu lượng. Khi có mẫu phù hợp, người vận hành có thể truy ngược cảnh báo về quy tắc đã kích hoạt. Khả năng bao phủ phụ thuộc vào các mẫu đã biết và việc cập nhật chúng. Với hành vi chưa có chữ ký phù hợp, phân tích bất thường bổ sung một tín hiệu bằng cách so sánh hoạt động quan sát được với hành vi thông thường. Biến động hợp lệ của dịch vụ cũng có thể tạo ra sai khác, nên đồ án cần đo đồng thời tỷ lệ phát hiện và tỷ lệ cảnh báo sai. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final), [Sabeel và cộng sự](https://doi.org/10.1109/TNSM.2023.3298533)

### Động lực sử dụng Deep Learning và phạm vi

Đặc trưng của một flow, diễn biến của nhiều flow liên tiếp và quan hệ giữa các thiết bị cung cấp những góc nhìn khác nhau về cùng hoạt động mạng. DNN dạng MLP học từ vector của từng flow. LSTM và Transformer có thể dùng chuỗi khi xác định được thứ tự quan sát. GNN khai thác quan hệ giữa đầu cuối và kết nối. Ở khâu phản ứng, DRL có thể học cách chọn hành động theo trạng thái mạng. Phần khảo sát sẽ đối chiếu dữ liệu mà từng cách tiếp cận đòi hỏi, chi phí xử lý và loại bằng chứng tác giả đưa ra về phát hiện hoặc ngăn chặn. [FlowTransformer](https://arxiv.org/pdf/2304.14746), [E-GraphSAGE](https://arxiv.org/pdf/2103.16329), [Yungaicela-Naula và cộng sự](https://doi.org/10.1016/j.jnca.2022.103444)

Phần thực nghiệm dùng bản ghi CIC-IDS2017 Cleaned để phân loại **Benign/Attack**, ưu tiên các nhóm DoS và DDoS. MLP và Transformer dạng bảng dự kiến nhận cùng tập đặc trưng của từng flow. Ví dụ, nếu một bản ghi đạt ngưỡng phát hiện, chính sách chỉ cảnh báo sẽ ghi sự kiện rồi cho qua, còn chính sách chặn theo ngưỡng sẽ ghi quyết định chặn mô phỏng. Nhãn thật được dùng sau quyết định để xác định một flow tấn công đã bị chặn hay một flow hợp lệ đã bị chặn nhầm. Độ trễ đo từ bản ghi có sẵn đến quyết định được báo cáo riêng với thời gian thu thập flow. [Kế hoạch thực nghiệm](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md)

## 2. Câu hỏi nghiên cứu và đề cương

| Câu hỏi | Bằng chứng để trả lời |
| --- | --- |
| **RQ1.** Năm nhóm DNN, LSTM, Transformer, GNN và DRL dùng đầu vào gì, đảm nhiệm khâu nào của IDPS và có những ưu nhược điểm nào? | Ma trận ghi từng công trình, kiến trúc, dữ liệu, cách đánh giá, cơ chế phản ứng, chi phí và giới hạn. |
| **RQ2.** Trên cùng tập test và cùng ngân sách cảnh báo sai, hai bộ phát hiện đánh đổi thế nào giữa recall, số báo động nhầm và độ trễ? | Confusion matrix, precision, recall, F1, FPR, ROC-AUC, AP và độ trễ trên cùng máy. Báo cáo số mẫu khi phân tích từng họ. |
| **RQ3.** Khi chuyển từ cảnh báo sang chặn theo ngưỡng, tỷ lệ flow tấn công bị chặn và tỷ lệ flow hợp lệ bị chặn nhầm thay đổi thế nào? | Phát lại cùng bản ghi, cùng điểm và ngưỡng đã chốt trên validation. Đếm hành động theo nhãn thật và đối chiếu nhật ký. |

| Chương | Nội dung và đầu ra |
| --- | --- |
| **1. Mở đầu** | Bối cảnh, mục tiêu, phạm vi mạng, ba RQ và ví dụ IDS → IPS. |
| **2. Phương pháp khảo sát** | Nguồn tìm, truy vấn, tiêu chí chọn/loại và mẫu trích xuất dữ liệu cho RQ1. |
| **3. Nghiên cứu và giải pháp liên quan** | Sơ đồ phân loại năm nhóm, loại dữ liệu đầu vào, phương pháp học và mức kiểm chứng phản ứng. |
| **4. So sánh và hướng nghiên cứu** | Trả lời RQ1 bằng ma trận công trình. Phân tích khả năng tổng quát hóa, chi phí chặn nhầm và độ trễ, gắn mỗi hạn chế với một phép thử tương lai. |
| **5. Thực nghiệm và mô phỏng** | Trình bày dữ liệu, chia tập và kiểm soát rò rỉ. Trả lời RQ2 bằng đánh giá phát hiện, RQ3 bằng mô phỏng phản ứng. |
| **6. Kết luận** | Tóm tắt bằng chứng cho từng RQ, phạm vi áp dụng và giới hạn của dữ liệu cùng mô phỏng. |

## 3. Kiểm tra quyền truy cập sáu bài báo

| Công trình trong đề cương | Vai trò khi đọc sâu | Mức truy cập đã xác minh |
| --- | --- | --- |
| Jayalaxmi và cộng sự (2022), *Machine and Deep Learning Solutions for Intrusion Detection and Prevention in IoTs* | Dùng cách phân loại các giải pháp phát hiện và phòng ngừa để dựng khung survey. | **Toàn văn**, PDF bản tác giả tại Đại học Padua. [Kho học thuật](https://research.unipd.it/handle/11577/3506978) |
| Lo và cộng sự (2022), *E-GraphSAGE* | Xác định thông tin bổ sung từ cấu trúc mạng khi phân loại flow biểu diễn dưới dạng cạnh. | **Toàn văn**, PDF bản tác giả, 9 trang. [arXiv](https://arxiv.org/pdf/2103.16329) |
| Manocchio và cộng sự (2024), *FlowTransformer* | Đối chiếu cách mã hóa chuỗi flow, chất lượng dự đoán, kích thước và tốc độ mô hình. | **Toàn văn**, PDF bản thảo, 15 trang. [arXiv](https://arxiv.org/pdf/2304.14746) |
| Cañola Garcia và Taborda Blandon (2022), bài về hệ thống Dique cho DoS | Ví dụ cụ thể về đưa điểm phân loại vào chế độ IDS và IPS. Cần ghi đơn vị phân tích khi đối chiếu với dữ liệu flow của đồ án. | **Toàn văn**, đọc được nội dung và phần tài liệu tham khảo trong bản tác giả chia sẻ. [IEEE DOI](https://doi.org/10.1109/ACCESS.2022.3196642), [bản đọc được](https://www.academia.edu/119766587/A_Deep_Learning_Based_Intrusion_Detection_and_Preventation_System_for_Detecting_and_Preventing_Denial_of_Service_Attacks) |
| Sabeel và cộng sự (2024), *Unknown, Atypical and Polymorphic Network Intrusion Detection* | Đặt câu hỏi về bằng chứng cho khả năng phát hiện họ tấn công chưa xuất hiện trong train. | **Tóm tắt và thông tin xuất bản**. Trang IEEE trực tiếp yêu cầu JavaScript để xác minh truy cập. Cần bổ sung bản toàn văn trước khi trích bảng. [IEEE](https://doi.org/10.1109/TNSM.2023.3298533) |
| Yungaicela-Naula và cộng sự (2022), *A flexible SDN-based framework for slow-rate DDoS attack mitigation by using deep reinforcement learning* | Đối chiếu vai trò của bộ phát hiện DL với chính sách phản ứng DRL trong SDN. | **Tóm tắt và trích đoạn trên ScienceDirect**. Chưa xác minh được bản toàn văn mở. [ScienceDirect](https://doi.org/10.1016/j.jnca.2022.103444) |

## 4. Kiểm tra tám tệp CIC-IDS2017 Cleaned

Cập nhật ngày 13/12/2026. Cả tám tệp trong `data/` khớp tên và kích thước theo byte trong danh mục Kaggle. Kiểm tra dấu nhận dạng `PAR1` ở đầu và cuối thành công trên cả tám tệp. Hai cột nhãn và cột số dòng trong bảng lấy từ đề cương để đối chiếu khi đọc nội dung ở Ngày 2. [Danh mục tệp Kaggle](https://www.kaggle.com/api/v1/datasets/list/dhoogla/cicids2017), [trang bản Cleaned](https://www.kaggle.com/datasets/dhoogla/cicids2017), [nguồn CIC-IDS2017 gốc](https://www.unb.ca/cic/datasets/ids-2017.html)

| Tệp được Kaggle liệt kê | Byte trên Kaggle | Số dòng theo đề cương | Benign | Attack |
| --- | ---: | ---: | ---: | ---: |
| `Benign-Monday-no-metadata.parquet` | 56.765.918 | 458.831 | 458.831 | 0 |
| `Botnet-Friday-no-metadata.parquet` | 19.855.151 | 176.038 | 174.601 | 1.437 |
| `Bruteforce-Tuesday-no-metadata.parquet` | 46.140.640 | 389.714 | 380.564 | 9.150 |
| `DDoS-Friday-no-metadata.parquet` | 25.302.305 | 221.264 | 93.250 | 128.014 |
| `DoS-Wednesday-no-metadata.parquet` | 68.198.756 | 584.991 | 391.235 | 193.756 |
| `Infiltration-Thursday-no-metadata.parquet` | 23.145.829 | 207.630 | 207.594 | 36 |
| `Portscan-Friday-no-metadata.parquet` | 13.594.122 | 119.522 | 117.566 | 1.956 |
| `WebAttacks-Thursday-no-metadata.parquet` | 17.652.834 | 155.820 | 153.677 | 2.143 |
| **Tổng** | **270.655.555** | **2.313.810** | **1.977.318** | **336.492** |

Tỷ lệ Attack theo bảng là **14,54%**. Tỷ lệ này được tính từ nhãn thật của toàn bộ bản Cleaned. Khi chọn tập con, cần tính lại phân bố của từng tập train, validation và test. Chẳng hạn, bộ phân loại luôn đoán Benign sẽ đạt khoảng **85,46% accuracy** trên phân bố trong bảng, trong khi recall của lớp Attack bằng 0.

## 5. Theo dõi yêu cầu của giảng viên

| Yêu cầu | Đầu ra | Ngày chốt | Trạng thái cuối Ngày 1 |
| --- | --- | --- | --- |
| Khảo sát chi tiết | Nhật ký tìm nguồn, phiếu đọc và sơ đồ phân loại năm nhóm | Ngày 3 có bản nháp, Ngày 8 hoàn thiện | Đã xác minh sáu nguồn. Cần bổ sung toàn văn hai bài và nguồn chuyên về LSTM. |
| So sánh, đánh giá, hướng tương lai | Ma trận công trình, ưu nhược điểm theo bối cảnh và đề xuất phép thử | Ngày 8 | Đã xác định tiêu chí và câu hỏi so sánh ở RQ1–RQ3. |
| Thực nghiệm phát hiện | Hai bộ phát hiện, bảng test và độ trễ | Ngày 6 | Đã xác định bộ dữ liệu, đối chứng và chỉ số. Tám tệp đã khớp danh mục nguồn. |
| Mô phỏng ngăn chặn | Chính sách chỉ cảnh báo/chặn theo ngưỡng, log, bảng chặn nhầm và demo | Ngày 7, kiểm tra lại Ngày 10 | Đã xác định đầu vào, hành động và cách đối chiếu kết quả theo nhãn. |

**Việc đầu tiên của Ngày 2** là đọc cấu trúc cột và đếm số dòng, số mẫu theo từng nhãn trong tám tệp. Kiểm tra riêng số cột đầu vào sau khi bỏ cột nhãn, ghi tên các nhãn hiếm và mọi sai khác so với bảng trên. Song song, lập phiếu đọc cho hai bài khảo sát và bài Dique, tìm nguồn gốc phù hợp cho mục LSTM.
