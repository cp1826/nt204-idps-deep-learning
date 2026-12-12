# Kế hoạch 5 tuần nghiên cứu IDPS sử dụng Deep Learning

**Tên đề tài đề xuất** — Khảo sát hệ thống phát hiện và ngăn chặn xâm nhập mạng sử dụng Deep Learning, thực nghiệm trên UNSW-NB15 và mô phỏng chính sách phản ứng.

Trọng tâm là **IDPS cấp mạng, dựa trên đặc trưng luồng (network flow)**. Phần khảo sát bao quát các kiến trúc phát hiện và các cách tích hợp phản ứng. Phần thực nghiệm dùng dữ liệu CSV đã gán nhãn để so sánh bộ phát hiện, sau đó phát lại các bản ghi trong mô phỏng để kiểm tra quyết định cho qua, cảnh báo và chặn. NIST SP 800-94 cung cấp nền tảng để phân biệt vai trò của IDS và IPS. [NIST SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final)

## 1. Câu hỏi nghiên cứu và sản phẩm cần nộp

| Câu hỏi | Cách trả lời | Sản phẩm |
| --- | --- | --- |
| **RQ1.** Các hướng tiếp cận DL cho IDPS khác nhau về dữ liệu đầu vào, cách học và cơ chế phản ứng ra sao? | Tìm, sàng lọc và trích xuất bằng chứng từ các khảo sát, công trình gốc và tài liệu hệ thống. | Sơ đồ phân loại, nhật ký sàng lọc, ma trận bài báo và bảng dữ liệu. |
| **RQ2.** Khi dùng cùng dữ liệu và ngân sách cảnh báo sai, MLP và Random Forest đánh đổi thế nào giữa khả năng phát hiện và độ trễ? | Thực nghiệm đối chứng với cùng phân vùng dữ liệu và cùng quy tắc chọn ngưỡng. Đối chiếu với các nghiên cứu có điều kiện đánh giá tương đương. | Notebook hoặc script tái lập, bảng chỉ số, đồ thị PR và phân tích lỗi. |
| **RQ3.** Khi điểm phát hiện được dùng để ra quyết định chặn, mỗi chính sách ảnh hưởng thế nào tới luồng tấn công và luồng hợp lệ? | Phát lại cùng một luồng bản ghi cho ba chính sách. Đo chặn đúng, chặn nhầm và kiểm tra hành vi hết hạn chặn. | Trình mô phỏng, nhật ký quyết định, bảng so sánh và demo ngắn. |

**Phạm vi tối thiểu** gồm khảo sát có phương pháp, thực nghiệm Random Forest và MLP trên một bộ dữ liệu, mô phỏng IPS có đối chứng. Khảo sát CNN, LSTM, Autoencoder, Transformer và GNN trong báo cáo. Chỉ thêm Autoencoder hoặc phép thử họ tấn công được giữ lại sau khi phần tối thiểu đã chạy trọn vẹn. Đóng góp của đề tài là cách tổng hợp bằng chứng và giao thức đánh giá chung cho phát hiện lẫn phản ứng.

## 2. Cách làm khảo sát

### 2.1. Tìm và sàng lọc tài liệu

1. Tìm trên Google Scholar để phát hiện nguồn, sau đó đối chiếu bài gốc ở IEEE Xplore, ACM Digital Library, ScienceDirect, USENIX hoặc NDSS. Lấy giai đoạn **2020–13/11/2026** làm mốc tìm chính và bổ sung tài liệu nền tảng trước 2020 khi cần. Ghi lại ngày tìm thực tế và cập nhật mốc cuối nếu tìm bổ sung. Mục tiêu khoảng **25–30 nguồn** gồm 3–5 khảo sát để dựng khung, các nghiên cứu gốc về mô hình và benchmark, cùng tài liệu dữ liệu và hệ thống. Điều chỉnh số lượng theo độ phù hợp của nguồn.
2. Chạy hai nhóm truy vấn. Chạy lại truy vấn với từng kiến trúc và tên bộ dữ liệu khi cần lấp chỗ trống. Đọc tài liệu tham khảo và bài trích dẫn các công trình trọng tâm để tìm nghiên cứu liên quan.

   ```text
   ("network intrusion detection" OR "network IDPS") AND
   ("deep learning" OR CNN OR LSTM OR autoencoder OR transformer OR GNN)

   ("intrusion prevention" OR "active intrusion response" OR "inline IPS") AND
   ("deep learning" OR "anomaly detection" OR Suricata OR SDN)
   ```

3. Sàng lọc theo tiêu đề và tóm tắt, rồi đọc toàn văn. Giữ nguồn đúng phạm vi mạng và mô tả đủ phương pháp để trả lời ít nhất một RQ. Với bài thực nghiệm, ưu tiên nguồn nêu bộ dữ liệu, cách chia và chỉ số. Với tài liệu IPS, kiểm tra rõ cách ra quyết định và loại hành động. Loại bản trùng, bài chỉ xét log máy chủ ngoài phạm vi và nguồn thiếu nội dung để kiểm tra kết luận. Nếu một bài phù hợp nhưng thiếu thông tin về split hoặc mã nguồn, ghi **“không báo cáo”** ở trường tương ứng và hạ mức tin cậy khi so sánh.
4. Tạo nhật ký gồm `ngày tìm`, `nguồn tìm`, `truy vấn`, `số tìm thấy`, `số sau bỏ trùng`, `số đọc toàn văn`, `số giữ`, `lý do loại`. Lưu DOI, PDF hoặc liên kết chính thức. Trích số liệu kèm số trang hoặc bảng để truy ngược được.

Ba điểm bắt đầu để lần theo trích dẫn là khảo sát có thực nghiệm đối chứng của Gamage và Samarabandu, khảo sát ứng dụng DL trong NIDS trên IEEE Access và khảo sát tập trung vào bối cảnh triển khai mới trên Artificial Intelligence Review. [Gamage và Samarabandu, 2020](https://doi.org/10.1016/j.jnca.2020.102767), [Khảo sát trên IEEE Access, 2025](https://doi.org/10.1109/ACCESS.2025.3624952), [Khảo sát trên Artificial Intelligence Review](https://doi.org/10.1007/s10462-025-11346-z)

### 2.2. Xây dựng sơ đồ phân loại

- **Biểu diễn dữ liệu** — Gói tin, một bản ghi flow, chuỗi có thứ tự của gói hoặc flow, đồ thị kết nối. Ghi rõ đặc trưng có sẵn khi nào, nhất là đặc trưng chỉ tính được khi flow kết thúc.
- **Cách học và kiến trúc** — Học có giám sát, phát hiện bất thường bằng mô hình tái tạo, học bán giám sát hoặc tự giám sát. Gắn kiến trúc vào cách học cụ thể của từng bài vì cùng một kiến trúc có thể phục vụ nhiều thiết lập. Xếp GAN theo vai trò tạo dữ liệu hoặc mô hình hóa phân phối, tùy nghiên cứu.
- **Mức tích hợp phản ứng** — Chỉ phát hiện/cảnh báo, phản ứng theo chính sách được cấu hình, hoặc phản ứng trong hệ thống chạy inline. Khi đọc bài, đánh dấu bằng chứng tương ứng là mô tả kiến trúc, mô phỏng, hay thực nghiệm tích hợp. Dùng Suricata làm ví dụ về IPS theo luật ở chế độ inline và xNIDS làm ví dụ về liên hệ giữa giải thích mô hình và phản ứng phòng thủ. [Suricata IPS Concept](https://docs.suricata.io/en/latest/ips/ips-concept.html), [Wei và cộng sự, xNIDS, 2023](https://www.usenix.org/conference/usenixsecurity23/presentation/wei-feng)

Lập bảng riêng cho **NSL-KDD, UNSW-NB15, CIC-IDS2017, CSE-CIC-IDS2018 và ToN-IoT**. Mỗi dòng ghi năm/phiên bản, bối cảnh thu thập, đơn vị quan sát, đặc trưng, nhãn, cách chia, giới hạn và mục đích dùng. Xem NSL-KDD như dữ liệu lịch sử. Với CIC-IDS2017, ghi rõ phiên bản gốc hay đã hiệu chỉnh vì đã có nghiên cứu chỉ ra lỗi ở khâu tạo flow và gán nhãn. Với ToN-IoT, xác định đang nói về dữ liệu mạng, telemetry hay log hệ điều hành. [NSL-KDD](https://www.unb.ca/cic/datasets/nsl.html), [UNSW-NB15](https://research.unsw.edu.au/projects/unsw-nb15-dataset), [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html), [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html), [Engelen và cộng sự, 2021](https://intrusion-detection.distrinet-research.be/WTMC2021/), [ToN-IoT](https://research.unsw.edu.au/projects/toniot-datasets)

## 3. Phân tích ưu nhược điểm và hướng nghiên cứu

### 3.1. Ma trận bằng chứng

Mỗi dòng ứng với **một cấu hình đánh giá** nếu một bài có nhiều thiết lập. Tạo bảng với các cột sau.

| Thông tin bài | Giao thức | Kết quả phát hiện | Vận hành và phản ứng | Nhận định |
| --- | --- | --- | --- | --- |
| Tác giả, năm, DOI, trang/bảng | Kiến trúc, cách học, đầu vào, dữ liệu/phiên bản, nhị phân hay đa lớp, cách chia, tiền xử lý và baseline | F1 và cách lấy trung bình, recall, FPR, AP/PR-AUC nếu có | Phần cứng, batch size, độ trễ, throughput, cơ chế phản ứng và mức kiểm chứng | Điểm mạnh, giới hạn, khả năng tái lập, mức tương đồng với các bài khác |

Đối chiếu định lượng khi bộ dữ liệu, phiên bản, cách chia, loại nhãn và cách tính chỉ số tương thích. Nếu khác giao thức, trình bày kết quả cùng bối cảnh và dùng chúng để phân tích xu hướng. Chẳng hạn, F1 của phân loại nhị phân trên chia ngẫu nhiên và macro-F1 đa lớp trên chia theo ngày trả lời hai câu hỏi khác nhau. Với độ trễ, ghi phần cứng, kích thước batch và công đoạn được tính. [Gamage và Samarabandu, khảo sát và thực nghiệm đối chứng, 2020](https://doi.org/10.1016/j.jnca.2020.102767), [Expectations Versus Reality, 2025](https://seclab.skku.edu/wp-content/uploads/2025/07/DSN-S_2025_59.pdf)

Với các giải pháp ngăn chặn, đối chiếu **IPS theo luật chạy inline**, **bộ phát hiện kết hợp tường lửa hoặc SDN** và **phản ứng có người duyệt**. Với mỗi giải pháp, ghi vị trí ra quyết định, thời điểm có đủ dữ liệu, phạm vi tác động (flow, nguồn hoặc thiết bị), cách gỡ chặn và số liệu về chặn nhầm nếu bài có đo. Tìm bằng chứng về độ trễ áp dụng quyết định và chi phí khi quyết định sai. [Suricata IPS Concept](https://docs.suricata.io/en/latest/ips/ips-concept.html), [Wei và cộng sự, xNIDS, 2023](https://www.usenix.org/conference/usenixsecurity23/presentation/wei-feng)

### 3.2. Các nhận định cần kiểm chứng

| Nhóm | Lợi thế cần tìm bằng chứng | Giới hạn cần kiểm tra |
| --- | --- | --- |
| Luật/chữ ký | Quy tắc rõ ràng, có thể gắn trực tiếp với hành động. | Độ bao phủ phụ thuộc vào tập luật và công sức duy trì. [Suricata IPS Concept](https://docs.suricata.io/en/latest/ips/ips-concept.html) |
| Random Forest và MLP | Cùng dùng được với vector đặc trưng flow. Có thể làm đối chứng trực tiếp trên cùng split. | Phụ thuộc chất lượng đặc trưng, nhãn và độ đại diện của dữ liệu. So sánh thêm độ trễ, FPR và lỗi theo họ tấn công. [Gamage và Samarabandu, 2020](https://doi.org/10.1016/j.jnca.2020.102767) |
| CNN | Học mẫu cục bộ nếu trục đầu vào có ý nghĩa. | Kiểm tra cách tạo lân cận khi biến bảng thành chuỗi/ảnh. Đo chi phí tiền xử lý. [Kim và cộng sự, 2020](https://doi.org/10.3390/electronics9060916) |
| RNN/LSTM/GRU | Khai thác phụ thuộc khi đầu vào là chuỗi có thứ tự thực. | Kiểm tra cách dựng chuỗi, độ dài cửa sổ và độ trễ tích lũy. [Yin và cộng sự, 2017](https://doi.org/10.1109/ACCESS.2017.2762418) |
| Autoencoder | Học biểu diễn hành vi bình thường và dùng sai số tái tạo làm điểm bất thường. | Điểm tái tạo phụ thuộc dữ liệu bình thường và ngưỡng. Cần phép thử riêng để đánh giá họ tấn công vắng mặt khi huấn luyện. [Mirsky và cộng sự, Kitsune, 2018](https://www.ndss-symposium.org/wp-content/uploads/2018/02/ndss2018_03A-3_Mirsky_paper.pdf) |
| Transformer và GNN | Attention có thể học tương tác giữa phần tử đầu vào. GNN khai thác quan hệ giữa các thực thể mạng khi biểu diễn được bằng đồ thị. | Làm rõ ý nghĩa token/cạnh, dữ liệu cần để dựng đầu vào và chi phí suy luận. Kiểm tra chia đồ thị để tránh thông tin từ test ảnh hưởng huấn luyện. [Wu và cộng sự, RTIDS, 2022](https://doi.org/10.1109/ACCESS.2022.3182333), [Lo và cộng sự, E-GraphSAGE, 2022](https://doi.org/10.1109/NOMS54207.2022.9789878) |

### 3.3. Chuyển hạn chế thành hướng nghiên cứu có thể đo

- **Khả năng tổng quát hóa và trôi dạt dữ liệu.** Đánh giá theo thời gian hoặc trên bộ dữ liệu khác đã đồng nhất ý nghĩa đặc trưng và nhãn. Giữ ngưỡng từ miền nguồn, đo thay đổi recall và FPR. [Cantone và cộng sự, đánh giá chéo bộ dữ liệu](https://arxiv.org/abs/2402.10974), [Jin và Lee, kiểm định ngưỡng khi đổi benchmark, 2026](https://doi.org/10.3390/electronics15173761)
- **Khả năng giải thích và chi phí chặn nhầm.** Kiểm tra một số cảnh báo đúng/sai và mức ổn định của giải thích khi đầu vào thay đổi nhẹ. Đo số quyết định chặn nhầm trên 1.000 flow hợp lệ khi bổ sung chính sách kiểm duyệt. [Wei và cộng sự, xNIDS, 2023](https://www.usenix.org/conference/usenixsecurity23/presentation/wei-feng)
- **Triển khai trên thiết bị biên.** So sánh mô hình gốc và mô hình lượng tử hóa trên cùng CPU/thiết bị, cùng dữ liệu và batch. Đo bộ nhớ, p95 latency, throughput và thay đổi recall tại cùng ngân sách FPR. Dùng Kitsune làm mốc đọc về đánh giá tài nguyên của NIDS chạy trực tuyến. [Mirsky và cộng sự, Kitsune, 2018](https://www.ndss-symposium.org/wp-content/uploads/2018/02/ndss2018_03A-3_Mirsky_paper.pdf)

## 4. Giao thức thực nghiệm phát hiện

**Dữ liệu chính.** Dùng hai CSV train/test của UNSW-NB15, tương ứng 175.341 và 82.332 bản ghi theo UNSW. Bài toán chính là nhị phân, `label=0` hợp lệ và `label=1` tấn công. Giữ `attack_cat` làm metadata để tính recall theo họ tấn công. [UNSW Research](https://research.unsw.edu.au/projects/unsw-nb15-dataset)

1. **Kiểm tra dữ liệu.** Ghi nguồn, tên file, checksum, số dòng, tỷ lệ nhãn, phân bố từng họ, giá trị thiếu/vô hạn và giá trị phân loại chưa gặp. Loại `id`, `label`, `attack_cat` khỏi ma trận đặc trưng. Thống kê vector đặc trưng giống hệt nhau giữa hai tệp. Nếu có chồng lặp, công bố tỷ lệ và thêm kết quả trên phần test có vector chưa xuất hiện trong train chính thức, kèm số lượng mẫu theo nhãn/họ còn lại.
2. **Chia tập.** Giữ nguyên test chính thức. Tách khoảng 20% từ train chính thức làm validation, giữ phân bố nhãn gần nhau và đặt các vector trùng hệt vào cùng một phân vùng. Lưu chỉ mục, seed và phân bố thực tế. Học phép điền thiếu, one-hot cho các cột phân loại như `proto`, `service`, `state` và chuẩn hóa số trên train. Áp dụng các phép biến đổi đã học cho validation/test. Nếu dùng trọng số lớp, tính từ train. Dùng validation để chọn cấu hình và ngưỡng, sau đó chốt trước khi đánh giá test.
3. **Chạy đối chứng.** Dùng Python với pandas, scikit-learn và một framework DL. Chạy CPU hoặc Google Colab. Random Forest và MLP dùng cùng bản ghi, đặc trưng và phân vùng, với mã hóa phân loại nhất quán. MLP khởi đầu với ba tầng ẩn 128–64–32, Adam, batch 512 và early stopping trên validation. Random Forest có thể bắt đầu với 150 cây. Ghi các cấu hình đã thử. Lặp với ba seed huấn luyện trên cùng phân vùng, báo cáo trung bình ± độ lệch chuẩn cho F1/AP và recall ở ngưỡng đã chốt cho từng lần chạy.
4. **Chọn ngưỡng và báo cáo.** Với mỗi mô hình, chọn một ngưỡng cho F1 cao nhất trên validation và một ngưỡng cho recall cao nhất với **FPR validation ≤ 1%**. Mức 1% là ngân sách minh họa để so sánh. Báo cáo FPR thực đo trên test tại ngưỡng đã chốt. Nếu chỉ có chế độ không cảnh báo mới thỏa ngân sách, ghi rõ. Báo cáo confusion matrix, precision, recall, F1 của lớp tấn công, FPR = FP/(FP+TN), Average Precision (AP), đường Precision–Recall và recall từng họ kèm số mẫu. Chọn mô hình cho demo theo recall validation ở ngân sách FPR, rồi dùng độ trễ để phân xử nếu bằng nhau. Cố định seed dùng cho demo từ trước.
5. **Đo chi phí.** Làm nóng mô hình, dùng chung máy và batch size 1 để đo p50/p95 thời gian suy luận theo flow. Ghi mẫu đo, phần cứng, thư viện và số luồng xử lý. Đo thêm throughput nếu đủ thời gian và ghi batch size của phép đo đó. Tách thời gian suy luận khỏi thời gian xử lý bản ghi của mô phỏng. Vì đầu vào là đặc trưng tính sẵn, phép đo chưa bao gồm bắt gói, tạo flow hoặc chờ flow kết thúc.

**Phép thử bổ sung nếu đủ thời gian.** Chọn trước một họ tấn công có đủ mẫu test. Loại họ đó khỏi train và validation, huấn luyện lại, chọn ngưỡng trên validation còn lại rồi báo cáo recall cho họ được giữ lại và FPR trên flow hợp lệ. Nếu thử Autoencoder, huấn luyện trên flow hợp lệ trong train và chọn ngưỡng sai số tái tạo trên validation. Mô tả thiết lập giữ lại một họ như một phép thử ngoài tập họ huấn luyện và giới hạn kết luận ở benchmark.

## 5. Mô phỏng phần ngăn chặn

```text
Bản ghi CSV có đặc trưng sẵn → Tiền xử lý → Bộ phát hiện → Điểm rủi ro
    → Chính sách phản ứng → Cho qua / Cảnh báo / Chặn mô phỏng → Nhật ký
```

**Đầu vào và cách phát lại.** Mỗi sự kiện chứa `event_id`, `sim_time`, `source_id` giả lập và đặc trưng flow. Ví dụ, xáo trộn bản ghi test với seed cố định, dùng một giây mô phỏng cho mỗi bản ghi và gán `source_id` từ 10 nguồn giả bằng bộ sinh ngẫu nhiên có seed riêng. Phát lại cùng chuỗi cho cả ba chính sách và lưu cấu hình. Dùng nhãn thật sau khi mô phỏng để tính chỉ số. Dùng một bộ sự kiện giả có điểm định sẵn để kiểm tra logic chính sách, sau đó chạy lại bằng điểm thực do mô hình tạo từ CSV. Cấu hình demo dùng danh sách chặn trong bộ nhớ.

| Chính sách | Quy tắc mô phỏng |
| --- | --- |
| **P0 · Chỉ cảnh báo** | Đạt ngưỡng cảnh báo thì ghi cảnh báo. Mọi flow đều được cho qua. Đây là đối chứng. |
| **P1 · Chặn theo điểm flow** | Chặn flow hiện tại nếu điểm đạt ngưỡng chặn. Với flow được cho qua, ghi cảnh báo nếu điểm đạt ngưỡng cảnh báo. |
| **P2 · Chặn nguồn tạm thời** | Chặn flow từ nguồn đang trong thời gian bị chặn. Với nguồn còn lại, cho qua và ghi cảnh báo nếu đạt ngưỡng cảnh báo. Khi đủ `K` flow của cùng nguồn đạt ngưỡng chặn trong cửa sổ `W`, đánh dấu flow kích hoạt và chặn các flow tiếp theo trong thời gian `TTL`. Hết hạn thì xóa trạng thái chặn và bắt đầu đếm lại. |

**Cấu hình thử.** Lấy ngưỡng cảnh báo từ điểm tối ưu F1 trên validation. Chọn ngưỡng chặn lớn hơn hoặc bằng ngưỡng cảnh báo, ưu tiên recall cao nhất trong ngân sách FPR 1% trên validation. Nếu chỉ có ngưỡng vô hiệu hóa chặn mới đạt ngân sách, báo cáo tình huống đó và dùng bộ sự kiện giả để trình diễn logic P1/P2. Với P2 có thể thử cấu hình minh họa `K=2`, `W=10 giây`, `TTL=30 giây` mô phỏng. Chốt các giá trị trước khi xem kết quả test. Flow bị chặn khi trạng thái còn hiệu lực giữ nguyên thời điểm hết hạn.

**Kịch bản demo.** Dùng ngưỡng cảnh báo 0,50 và ngưỡng chặn 0,85 cho các điểm giả dưới đây. Với `K=2`, `W=10 giây`, `TTL=30 giây`, P2 kích hoạt chặn nguồn A tại giây 7 và hết hạn tại giây 37.

| Giây mô phỏng | Nguồn | Điểm | Nhãn để chấm | P0 | P1 | P2 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | A | 0,20 | Hợp lệ | Cho qua | Cho qua | Cho qua |
| 1 | B | 0,65 | Tấn công | Cảnh báo | Cảnh báo | Cảnh báo |
| 3 | A | 0,90 | Tấn công | Cảnh báo | Chặn | Cảnh báo |
| 7 | A | 0,85 | Tấn công | Cảnh báo | Chặn | Cảnh báo, bắt đầu chặn nguồn A |
| 8 | A | 0,20 | Hợp lệ | Cho qua | Cho qua | Chặn nhầm |
| 9 | A | 0,90 | Tấn công | Cảnh báo | Chặn | Chặn |
| 37 | A | 0,20 | Hợp lệ | Cho qua | Cho qua | Cho qua, đã hết hạn |

**Chỉ số và giới hạn.** Ghi `sim_time`, `event_id`, `source_id`, điểm, chính sách, hành động, lý do và thời điểm hết chặn. Tính `flow tấn công bị chặn / tổng flow tấn công`, `flow hợp lệ bị chặn / tổng flow hợp lệ`, số cảnh báo trên các flow được cho qua, và p95 thời gian xử lý một bản ghi đã sẵn sàng đến lúc có quyết định. Đặt bảng này cạnh kết quả IDS để phân tích chi phí chặn nhầm khi gắn chính sách theo nguồn. Các chỉ số P2 phụ thuộc vào cách gán nguồn, thứ tự và thời gian mô phỏng. Chúng phản ánh hành vi trên kịch bản phát lại bản ghi. Đánh giá IPS inline trên gói tin và đo thời gian ngăn chặn thực tế thuộc phạm vi nghiên cứu tiếp theo.

## 6. Lịch thực hiện và mốc kiểm tra

| Tuần | Việc cần làm | Mốc hoàn thành |
| --- | --- | --- |
| **1 · Chốt phạm vi và thử dữ liệu** | Ngày 1–2 chốt RQ và truy vấn, đọc NIST và 2–3 bài nền. Ngày 3–5 tìm tài liệu, tải hai CSV, kiểm tra schema, nhãn và chồng lặp. Cuối tuần tạo split và chạy thử Random Forest trên một phần train. | Đề cương, nhật ký tìm kiếm, bảng mô tả dữ liệu và một lần chạy thử có kết quả validation. |
| **2 · Viết khảo sát và dựng pipeline** | Ngày 1–3 đọc toàn văn theo nhóm kiến trúc và cơ chế IPS, cập nhật sơ đồ phân loại. Ngày 4–5 hoàn thiện tiền xử lý, huấn luyện RF và MLP. Cuối tuần viết bản nháp khảo sát và chốt chỉ số. | Ma trận tài liệu có trích nguồn, bảng bộ dữ liệu và cả hai mô hình chạy được đến validation. |
| **3 · Đánh giá và phân tích** | Đầu tuần hoàn thành ma trận so sánh, ghi điều kiện so sánh. Giữa tuần chốt mô hình, ngưỡng và cấu hình replay trước khi chạy test. Đo độ trễ, đọc lỗi theo họ tấn công, viết hạn chế và hướng nghiên cứu. | Bảng RF/MLP, confusion matrix, đường PR, bảng độ trễ và dự thảo chương phân tích. |
| **4 · Mô phỏng và thử lại** | Đầu tuần triển khai replay và P0–P2. Giữa tuần kiểm tra các trường hợp ở ngưỡng, chặn nhầm và hết hạn. Cuối tuần phát lại điểm mô hình, tổng hợp chỉ số IPS và ghi demo. Chỉ mở thêm một thực nghiệm nếu các phần chính đã xong. | Demo chạy lại được, log quyết định, bảng chỉ số IPS và sơ đồ kiến trúc có chú thích. |
| **5 · Nộp và bảo vệ** | Ngày 1–3 hoàn thiện báo cáo và phụ lục tái lập. Ngày 4–5 chạy lại từ đầu và đối chiếu số liệu báo cáo với kết quả lưu. Cuối tuần làm slide và tập trình bày demo. | Báo cáo có trích dẫn IEEE, notebook/script, cấu hình và log, slide cùng demo. |

Nếu hết tuần 2 mới chỉ có một pipeline chạy ổn, tập trung đưa mô hình còn lại qua cùng pipeline ở đầu tuần 3. Ưu tiên hoàn thành RF/MLP và demo P0–P2 trước Autoencoder hoặc mở rộng bộ dữ liệu.

## 7. Đề cương báo cáo và tiêu chí bàn giao

1. **Giới thiệu và phương pháp khảo sát.** Bối cảnh, RQ1–RQ3, phạm vi, truy vấn, tiêu chí và số bài qua mỗi vòng.
2. **Cơ sở lý thuyết.** IDS/IPS, phát hiện theo luật và bất thường, biểu diễn flow, chỉ số phát hiện và vận hành.
3. **Khảo sát nghiên cứu và giải pháp.** Sơ đồ phân loại, công trình tiêu biểu, bộ dữ liệu và cơ chế phản ứng.
4. **Phân tích so sánh và hướng nghiên cứu.** Ma trận bằng chứng, ưu nhược điểm theo điều kiện, các hướng nghiên cứu gắn với phép đo.
5. **Thực nghiệm và mô phỏng.** Pipeline, baseline, giao thức, kết quả IDS, nhật ký và chỉ số IPS, giới hạn của mô phỏng.
6. **Kết luận.** Trả lời lần lượt ba RQ bằng bằng chứng từ khảo sát và kết quả đã đo.

**Kiểm tra trước khi nộp**

- [ ] Mọi số liệu trích dẫn có nguồn và bối cảnh đánh giá. Ma trận phân biệt công trình chỉ phát hiện với công trình có đánh giá phản ứng.
- [ ] Notebook hoặc script có hướng dẫn lấy đúng dữ liệu, chạy theo thứ tự và tái tạo bảng/biểu đồ. Lưu phiên bản thư viện, seed, cấu hình mô hình và phân vùng dữ liệu.
- [ ] Bảng phát hiện và bảng ngăn chặn có mẫu số, ngưỡng, số lượng mẫu và điều kiện đo. Phân tích cả kết quả thuận lợi lẫn lỗi quan sát được.
- [ ] Demo cho thấy cảnh báo, chặn mô phỏng, chặn nhầm và hết hạn chặn, có log để đối chiếu.
