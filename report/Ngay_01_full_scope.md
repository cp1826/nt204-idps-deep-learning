# Ngày 1 · Tổng quan, đề cương và kiểm kê dữ liệu đồ án NT204

**IDPS sử dụng Deep Learning · Đợt thực nghiệm trên 8 tệp**

Đã chốt phạm vi IDPS cấp mạng và đề cương với bốn câu hỏi nghiên cứu. Kết quả đếm trực tiếp từ 8 tệp CIC-IDS2017 Cleaned V3 trong `data/` xác nhận **2.313.810 luồng**, gồm **1.977.318 Benign** và **336.492 Attack** thuộc 14 nhãn tấn công. Phần khảo sát ghi lại sáu công trình và mức độ truy cập của từng nguồn. [Kế hoạch 10 ngày](../Ke_hoach_10_ngay_NT204_IDPS.md) · [Ma trận khảo sát](../survey/ma_tran_khao_sat.md)

## 1. Tổng quan

### Bối cảnh

Khi một dịch vụ nhận nhiều kết nối ngắn trong thời gian gần nhau, người vận hành cần biết lưu lượng đó đến từ nhu cầu sử dụng hợp lệ hay có dấu hiệu gây gián đoạn dịch vụ. Một bản ghi luồng mạng (*flow*) tóm tắt cuộc trao đổi bằng các thuộc tính như thời lượng, số gói và số byte. Hệ thống phát hiện xâm nhập (IDS) phân tích dữ liệu quan sát được và phát cảnh báo. Hệ thống ngăn chặn xâm nhập (IPS) còn có thể áp dụng chính sách phản ứng. Một cảnh báo nhầm làm tăng công việc rà soát, trong khi một quyết định chặn nhầm có thể ảnh hưởng trực tiếp đến người dùng hợp lệ. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final), [E-GraphSAGE](https://arxiv.org/pdf/2103.16329)

### Hạn chế của phương pháp dựa trên chữ ký

Một chữ ký mô tả mẫu cần tìm trong lưu lượng. Khi có mẫu phù hợp, người vận hành có thể truy ngược cảnh báo về quy tắc đã kích hoạt. Khả năng bao phủ phụ thuộc vào các mẫu đã biết và việc cập nhật chúng. Với hành vi chưa có chữ ký phù hợp, phân tích bất thường bổ sung một tín hiệu bằng cách so sánh hoạt động quan sát được với hành vi thông thường. Biến động hợp lệ của dịch vụ cũng có thể tạo ra sai khác, nên đồ án cần đo đồng thời tỷ lệ phát hiện và tỷ lệ cảnh báo sai. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final), [Sabeel và cộng sự](https://doi.org/10.1109/TNSM.2023.3298533)

### Động lực sử dụng Deep Learning và phạm vi

Đặc trưng của một flow, diễn biến của nhiều flow liên tiếp và quan hệ giữa các thiết bị cung cấp những góc nhìn khác nhau về cùng hoạt động mạng. DNN dạng MLP học từ vector của từng flow. LSTM và Transformer có thể dùng chuỗi khi xác định được thứ tự quan sát. GNN khai thác quan hệ giữa đầu cuối và kết nối. Ở khâu phản ứng, DRL có thể học cách chọn hành động theo trạng thái mạng. Phần khảo sát sẽ đối chiếu dữ liệu mà từng cách tiếp cận đòi hỏi, chi phí xử lý và loại bằng chứng tác giả đưa ra về phát hiện hoặc ngăn chặn. [FlowTransformer](https://arxiv.org/pdf/2304.14746), [E-GraphSAGE](https://arxiv.org/pdf/2103.16329), [Yungaicela-Naula và cộng sự](https://doi.org/10.1016/j.jnca.2022.103444)

Phần thực nghiệm dùng cả 8 tệp CIC-IDS2017 Cleaned V3 để phân loại luồng thành **Benign hoặc Attack**. DNN dạng MLP là bộ phát hiện chính và Random Forest là mô hình đối chứng. Hai mô hình dùng cùng bản ghi, danh sách đặc trưng và phân vùng. Nhãn gốc được giữ để tính recall theo từng loại tấn công. LSTM, Transformer, GNN và DRL được phân tích trong phần khảo sát. [Kế hoạch thực nghiệm](../Ke_hoach_10_ngay_NT204_IDPS.md)

Dique là tham chiếu cho thiết kế nối điểm phát hiện với hành động phản ứng. Khi phát lại một luồng có điểm MLP đạt ngưỡng, chế độ IDS ghi cảnh báo và cho qua, còn chế độ IPS ghi quyết định Drop mô phỏng. Nhãn thật được dùng sau quyết định để tính tỷ lệ luồng tấn công bị chặn và tỷ lệ luồng hợp lệ bị chặn nhầm. [Ma trận khảo sát, mục Dique](../survey/ma_tran_khao_sat.md)

## 2. Câu hỏi nghiên cứu và đề cương

| Câu hỏi | Bằng chứng để trả lời |
| --- | --- |
| **RQ1.** Các công trình đã khảo sát dùng dữ liệu gì, đảm nhiệm khâu nào của IDPS và chứng minh hiệu quả đến đâu? | Ma trận sáu công trình, ghi đơn vị dự đoán, vai trò IDS/IPS, giao thức đánh giá, kết quả và giới hạn. |
| **RQ2.** MLP và Random Forest khác nhau thế nào về khả năng phát hiện, tỷ lệ báo nhầm và độ trễ trên phạm vi đầy đủ? | Chấm hai mô hình trên cùng tập test bằng các ngưỡng đã khóa từ validation. Báo cáo ma trận nhầm lẫn, precision, recall, F1, FPR, ROC-AUC, AP, độ trễ trên cùng máy và recall kèm cỡ mẫu cho từng nhãn. |
| **RQ3.** Với chính sách Drop theo ngưỡng, tỷ lệ luồng Attack bị chặn và tỷ lệ luồng Benign bị chặn nhầm là bao nhiêu? | Phát lại cùng bản ghi, cùng điểm MLP và ngưỡng đã chốt trên validation. Tính số Attack bị Drop trên tổng Attack và số Benign bị Drop trên tổng Benign. Đối chiếu hai tỷ lệ với recall và FPR của MLP ở cùng ngưỡng. |
| **RQ4.** Khi giữ riêng ba tệp Friday làm test, khả năng phát hiện thay đổi thế nào so với phép chia theo nhóm? | Huấn luyện và chọn ngưỡng từ các tệp Monday đến Thursday. Kiểm tra trùng vector giữa các tập. Báo cáo recall và cỡ mẫu riêng cho `DDoS`, `Bot` và `PortScan`, cùng FPR trên Benign. Đối chiếu với cùng ba nhãn trong kết quả chia theo nhóm. |

| Chương | Nội dung và đầu ra |
| --- | --- |
| **1. Mở đầu** | Bối cảnh, mục tiêu, phạm vi thực nghiệm 8 tệp, RQ1–RQ4 và ví dụ IDS/IPS xử lý một luồng. |
| **2. Phương pháp khảo sát** | Nguồn tìm, truy vấn, tiêu chí chọn/loại và mẫu trích xuất dữ liệu cho RQ1. |
| **3. Nghiên cứu và giải pháp liên quan** | Sơ đồ phân loại năm nhóm, loại dữ liệu đầu vào, phương pháp học và mức kiểm chứng phản ứng. |
| **4. So sánh và hướng nghiên cứu** | Trả lời RQ1 bằng ma trận công trình. Phân tích khả năng tổng quát hóa, chi phí chặn nhầm và độ trễ, gắn mỗi hạn chế với một phép thử tương lai. |
| **5. Thực nghiệm và mô phỏng** | Trình bày dữ liệu, chia tập và kiểm soát rò rỉ. Trả lời RQ2 bằng so sánh MLP và Random Forest, RQ3 bằng phát lại IDS/IPS và RQ4 bằng phép thử giữ riêng Friday. |
| **6. Kết luận** | Tóm tắt bằng chứng cho từng RQ, phạm vi áp dụng và giới hạn của dữ liệu cùng mô phỏng. |

## 3. Sáu công trình khảo sát và mức truy cập

Theo hồ sơ khảo sát đã lập, bốn công trình có toàn văn đã đọc được. Hai công trình còn lại có tóm tắt hoặc trích đoạn. Khi tổng hợp RQ1, ghi rõ phần tài liệu làm căn cứ cho từng nhận định. Phần LSTM dùng thêm nguồn của Corsini và cộng sự đã có trong ma trận. [Ma trận khảo sát và nguồn LSTM](../survey/ma_tran_khao_sat.md#nguồn-bổ-sung-về-lstm)

| Công trình trong đề cương | Vai trò khi đọc sâu | Mức truy cập đã xác minh |
| --- | --- | --- |
| Jayalaxmi và cộng sự (2022), *Machine and Deep Learning Solutions for Intrusion Detection and Prevention in IoTs* | Dùng cách phân loại các giải pháp phát hiện và phòng ngừa để dựng khung survey. | **Toàn văn**, PDF bản tác giả tại Đại học Padua. [Kho học thuật](https://research.unipd.it/handle/11577/3506978) |
| Lo và cộng sự (2022), *E-GraphSAGE* | Xác định thông tin bổ sung từ cấu trúc mạng khi phân loại flow biểu diễn dưới dạng cạnh. | **Toàn văn**, PDF bản tác giả, 9 trang. [arXiv](https://arxiv.org/pdf/2103.16329) |
| Manocchio và cộng sự (2024), *FlowTransformer* | Đối chiếu cách mã hóa chuỗi flow, chất lượng dự đoán, kích thước và tốc độ mô hình. | **Toàn văn**, PDF bản thảo, 15 trang. [arXiv](https://arxiv.org/pdf/2304.14746) |
| Cañola Garcia và Taborda Blandon (2022), bài về hệ thống Dique cho DoS | Ví dụ cụ thể về đưa điểm phân loại vào chế độ IDS và IPS. Cần ghi đơn vị phân tích khi đối chiếu với dữ liệu flow của đồ án. | **Toàn văn**, đọc được nội dung và phần tài liệu tham khảo trong bản tác giả chia sẻ. [IEEE DOI](https://doi.org/10.1109/ACCESS.2022.3196642), [bản đọc được](https://www.academia.edu/119766587/A_Deep_Learning_Based_Intrusion_Detection_and_Preventation_System_for_Detecting_and_Preventing_Denial_of_Service_Attacks) |
| Sabeel và cộng sự (2024), *Unknown, Atypical and Polymorphic Network Intrusion Detection* | Đặt câu hỏi về bằng chứng cho khả năng phát hiện họ tấn công chưa xuất hiện trong train. | **Tóm tắt và thông tin xuất bản**. Trang IEEE trực tiếp yêu cầu JavaScript để xác minh truy cập. Cần bổ sung bản toàn văn trước khi trích bảng. [IEEE](https://doi.org/10.1109/TNSM.2023.3298533) |
| Yungaicela-Naula và cộng sự (2022), *A flexible SDN-based framework for slow-rate DDoS attack mitigation by using deep reinforcement learning* | Đối chiếu vai trò của bộ phát hiện DL với chính sách phản ứng DRL trong SDN. | **Tóm tắt và trích đoạn trên ScienceDirect**. Chưa xác minh được bản toàn văn mở. [ScienceDirect](https://doi.org/10.1016/j.jnca.2022.103444) |

## 4. Kiểm kê tám tệp CIC-IDS2017 Cleaned V3

Cả tám tệp nguồn có tên và kích thước khớp với danh mục Kaggle, tổng cộng **270.655.555 byte**. Mỗi tệp đều có dấu nhận dạng Parquet `PAR1` ở đầu và cuối. [Bản Cleaned trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017) · [Bộ dữ liệu gốc](https://www.unb.ca/cic/datasets/ids-2017.html)

Dùng DuckDB đọc các tệp `data/*-no-metadata.parquet` và đếm theo tên tệp với giá trị `Label` đọc được. Kết quả bên dưới lấy từ lượt kiểm kê Ngày 1, trước khi chuẩn hóa nhãn, làm sạch và chia tập. Trong bảng, tên tệp được rút gọn bằng cách bỏ hậu tố `-no-metadata.parquet`.

| Tệp | Giá trị `Label` đọc được | Số luồng |
| --- | --- | ---: |
| `Benign-Monday` | `Benign` | 458.831 |
| `Botnet-Friday` | `Benign` | 174.601 |
| `Botnet-Friday` | `Bot` | 1.437 |
| `Bruteforce-Tuesday` | `Benign` | 380.564 |
| `Bruteforce-Tuesday` | `FTP-Patator` | 5.931 |
| `Bruteforce-Tuesday` | `SSH-Patator` | 3.219 |
| `DDoS-Friday` | `Benign` | 93.250 |
| `DDoS-Friday` | `DDoS` | 128.014 |
| `DoS-Wednesday` | `Benign` | 391.235 |
| `DoS-Wednesday` | `DoS GoldenEye` | 10.286 |
| `DoS-Wednesday` | `DoS Hulk` | 172.846 |
| `DoS-Wednesday` | `DoS Slowhttptest` | 5.228 |
| `DoS-Wednesday` | `DoS slowloris` | 5.385 |
| `DoS-Wednesday` | `Heartbleed` | **11** |
| `Infiltration-Thursday` | `Benign` | 207.594 |
| `Infiltration-Thursday` | `Infiltration` | **36** |
| `Portscan-Friday` | `Benign` | 117.566 |
| `Portscan-Friday` | `PortScan` | 1.956 |
| `WebAttacks-Thursday` | `Benign` | 153.677 |
| `WebAttacks-Thursday` | `Web Attack � Brute Force` | 1.470 |
| `WebAttacks-Thursday` | `Web Attack � Sql Injection` | **21** |
| `WebAttacks-Thursday` | `Web Attack � XSS` | 652 |
| **Tổng 8 tệp** | **15 nhãn gốc** | **2.313.810** |

**Mất cân bằng lớp.** Dữ liệu nguồn gồm **1.977.318 Benign (85,46%)** và **336.492 Attack (14,54%)**. Bộ phân loại luôn đoán Benign có thể đạt 85,46% accuracy trên phân bố nguồn với recall của lớp Attack bằng 0. Do đó, phần đánh giá sẽ ghi cả tỷ lệ báo nhầm, recall Attack và recall theo nhãn.

**Nhãn hiếm.** `Heartbleed`, `Infiltration` và `Web Attack - Sql Injection` lần lượt có 11, 36 và 21 luồng trong dữ liệu nguồn. Cả ba thuộc phạm vi thực nghiệm. Khi chấm từng tập, ghi số luồng phát hiện trên tổng số luồng của nhãn trong chính tập đó và chú thích cỡ mẫu nhỏ. Nếu một nhãn có 0 mẫu trong tập đang chấm, ghi `N/A (0 mẫu)`.

**Lỗi mã hóa.** DuckDB đọc ký tự thay thế `�` (`U+FFFD`) ở cả ba giá trị nhãn Web Attack. Ngày 2 sẽ nhận diện chúng theo tiền tố `Web Attack` và các hậu tố `Brute Force`, `Sql Injection`, `XSS`, sau đó đối chiếu số mẫu lần lượt là 1.470, 21 và 652. Tổng 2.143 luồng Attack trong tệp Thursday là mốc kiểm tra khi chuẩn hóa.

Chạy lại phép đếm từ thư mục gốc của repo bằng PowerShell.

```powershell
@'
import duckdb

query = """
    SELECT filename, Label, count(*) AS so_mau
    FROM read_parquet(?, filename = true, union_by_name = true)
    GROUP BY filename, Label
    ORDER BY filename, Label
"""
rows = duckdb.connect().execute(query, ["data/*-no-metadata.parquet"]).fetchall()
print(*rows, sep="\n")
print("So tep:", len({file for file, label, count in rows}),
      "| So nhan:", len({label for file, label, count in rows}),
      "| Tong luong:", sum(count for file, label, count in rows))
'@ | python -X utf8 -
```

## 5. Theo dõi yêu cầu của giảng viên

| Yêu cầu | Đầu ra | Ngày chốt | Trạng thái cuối Ngày 1 |
| --- | --- | --- | --- |
| Khảo sát chi tiết | Nhật ký tìm nguồn, phiếu đọc và sơ đồ phân loại năm nhóm | Ngày 8 | Đã chốt danh sách sáu công trình và mức truy cập theo hồ sơ khảo sát. |
| So sánh, đánh giá và hướng tương lai | Ma trận công trình, ưu nhược điểm theo bối cảnh và đề xuất từ kết quả | Ngày 8 | Đã gắn RQ1–RQ4 với mục lục và minh chứng tương ứng. |
| Thực nghiệm IDPS | So sánh hai mô hình trên phạm vi 8 tệp, mô phỏng IDS/IPS và phép thử giữ riêng Friday | Ngày 6 cho RQ2, Ngày 7 cho RQ3, Ngày 8 cho RQ4 | Đã kiểm kê dữ liệu nguồn, chốt cặp MLP và Random Forest, xác định đầu ra cho từng phép thử. |

**Bàn giao sang Ngày 2.** Rà tên và kiểu cột trên cả tám tệp, kiểm tra giá trị thiếu hoặc vô hạn và xác định danh sách đặc trưng đầu vào. Chuẩn hóa các nhãn Web Attack rồi đối chiếu số luồng trước và sau với bảng kiểm kê. Chốt cách chọn ngưỡng trên validation cho hai mô hình và ghi quy tắc mô phỏng dùng cho IDS/IPS.
