# Ngày 2 · Chốt dữ liệu và giao thức thực nghiệm IDPS

**Đồ án NT204 · 13/12/2026**

Đã kiểm kê tám tệp CIC-IDS2017 Cleaned, xác định **1.265.075 luồng** thuộc phạm vi Benign, DoS và DDoS trong ba tệp, rồi kiểm tra cột và các nhóm luồng trùng đặc trưng. Kết quả là đầu vào cho bước tạo tập train, validation và test ở Ngày 3.

## 1. Kiểm kê dữ liệu gốc

Nhóm dùng bản **CIC-IDS2017 Cleaned V3** phân phối trên Kaggle dưới dạng tám tệp Parquet. Mỗi tệp có 78 cột, gồm 77 cột đặc trưng và cột `Label`. Số dòng và số mẫu Benign/Attack của từng tệp khớp với bảng tham chiếu Ngày 1. [Bản Cleaned trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017) · [Bài báo gốc CIC-IDS2017](https://www.scitepress.org/papers/2018/66398/66398.pdf) · [Báo cáo Ngày 1](Ngay_01.md) · [Log kiểm kê](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/report/Ngay_02_kiem_ke.txt)

| Phạm vi | Tổng số luồng | Benign | Attack | Tỷ lệ Attack |
| --- | ---: | ---: | ---: | ---: |
| Toàn bộ tám tệp | 2.313.810 | 1.977.318 | 336.492 | 14,54% |
| Ba tệp, sau khi lọc theo nhãn đã chọn | 1.265.075 | 943.316 | 321.759 | 25,43% |

## 2. Chọn luồng cho thực nghiệm

Phần thực nghiệm dự kiến phân loại nhị phân **Benign = 0** và **Attack = 1**. Lưu nhãn gốc để tính recall theo từng loại tấn công. Các bản ghi được kiểm tra ở Ngày 2 bao gồm toàn bộ luồng thuộc các nhãn sau trong ba tệp đã chọn. [Log xác định phạm vi](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/report/Ngay_02_pham_vi.txt)

| Tệp | Nhãn giữ lại | Số luồng giữ | Số luồng loại trong tệp |
| --- | --- | ---: | ---: |
| `Benign-Monday-no-metadata.parquet` | Benign | 458.831 | 0 |
| `DoS-Wednesday-no-metadata.parquet` | Benign, DoS Hulk, DoS GoldenEye, DoS slowloris, DoS Slowhttptest | 584.980 | 11 Heartbleed |
| `DDoS-Friday-no-metadata.parquet` | Benign, DDoS | 221.264 | 0 |
| **Tổng** | | **1.265.075** | **11** |

Năm tệp còn lại được dùng để thống kê bộ dữ liệu đầy đủ. Số 11 ở bảng là số luồng ngoài phạm vi **trong ba tệp đã chọn**.

| Nhãn gốc giữ lại | Lớp nhị phân | Số mẫu trước khi xử lý trùng |
| --- | --- | ---: |
| Benign | Benign | 943.316 |
| DoS Hulk | Attack | 172.846 |
| DoS GoldenEye | Attack | 10.286 |
| DoS slowloris | Attack | 5.385 |
| DoS Slowhttptest | Attack | 5.228 |
| DDoS | Attack | 128.014 |

## 3. Kiểm tra cột và kiểu dữ liệu

Ba tệp có cùng tên và thứ tự cột. Trên **1.265.075 luồng đã lọc**, kết quả kiểm tra 77 cột đặc trưng ghi nhận **0 `null`, 0 `NaN` và 0 giá trị vô hạn**. Sáu cột bên dưới khác độ rộng kiểu số nguyên. [Log kiểm tra cột](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/report/Ngay_02_kiem_tra_cot.txt)

| Đặc trưng | Monday | Wednesday | Friday | Kiểu dùng khi ghép |
| --- | --- | --- | --- | --- |
| `Fwd Seg Size Min` | `int32` | `int8` | `int8` | `int32` |
| `Fwd Act Data Packets` | `int32` | `int32` | `int16` | `int32` |
| `Subflow Bwd Packets` | `int32` | `int32` | `int16` | `int32` |
| `Subflow Fwd Packets` | `int32` | `int32` | `int16` | `int32` |
| `Total Backward Packets` | `int32` | `int32` | `int16` | `int32` |
| `Total Fwd Packets` | `int32` | `int32` | `int16` | `int32` |

Ở Ngày 3, chuyển sáu cột về `int32` để thống nhất kiểu mà vẫn biểu diễn được giá trị số nguyên hiện có. Kết quả kiểm tra trên xác nhận các giá trị thiếu và vô hạn. Việc đánh giá ngoại lệ hoặc cột có thể gây rò rỉ cần xem xét khi chốt danh sách đặc trưng.

## 4. Kiểm tra các luồng trùng đặc trưng

Sau khi lọc nhãn, truy vấn DuckDB nhóm các bản ghi theo **cả 77 giá trị đặc trưng**. Cột `Label` được dùng để kiểm tra sự nhất quán trong từng nhóm. [Log kiểm tra trùng](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/report/Ngay_02_kiem_tra_trung.txt)

| Kết quả | Số lượng |
| --- | ---: |
| Luồng đã kiểm tra | 1.265.075 |
| Nhóm có từ hai luồng trở lên với cùng đặc trưng | 6.346 |
| Nhóm có nhãn gốc khác nhau | 55 |
| Nhóm có cả nhãn Benign và Attack | 55 |
| Luồng thuộc các nhóm Benign/Attack mâu thuẫn | 110 |
| Nhóm trùng có cùng nhãn gốc | 6.291 |

Mỗi nhóm mâu thuẫn gồm đúng hai bản ghi, một Benign và một Attack. Hai bản ghi có cùng đầu vào nhưng mang hai đáp án khác nhau. Với các nhóm trùng cùng nhãn, đưa cả nhóm vào một phân vùng để tránh việc mô hình gặp lại cùng vector đặc trưng ở tập đánh giá.

## 5. Giao thức và bàn giao Ngày 3

- **Phân vùng dữ liệu.** Dự kiến loại 110 luồng trong 55 nhóm mâu thuẫn trước khi chia. Giữ 6.291 nhóm trùng cùng nhãn và phân bổ theo nhóm với tỷ lệ mục tiêu **70% train, 15% validation, 15% test**. Lưu seed và số mẫu thực tế. Kiểm tra giao nhau của mã bản ghi và vector đặc trưng giữa ba tập.
- **Quy mô thử nghiệm.** Dùng toàn bộ phạm vi đã lọc để tạo phân vùng. Nếu thời gian huấn luyện hạn chế, xác định cùng một tập con train có seed và dùng cho cả hai mô hình theo kế hoạch sau giữa kỳ.
- **Đối chứng mô hình.** DNN dạng MLP và Random Forest dùng cùng các luồng, đặc trưng và phân vùng. Cột `Label` làm biến đích. Lưu tên tệp và mã bản ghi riêng để đối chiếu. Ước lượng tham số tiền xử lý từ train rồi áp dụng cho validation/test.
- **Đánh giá và phản ứng.** Dùng validation để chọn ngưỡng rồi cố định trước khi chấm test. Đo khả năng phát hiện và độ trễ trên cùng tập test. Trong mô phỏng, IDS ghi cảnh báo và cho qua, còn IPS ghi quyết định Drop khi điểm DNN đạt ngưỡng. Dùng nhãn thật sau quyết định để tính tỷ lệ chặn luồng tấn công và tỷ lệ chặn nhầm. [Kế hoạch sau giữa kỳ](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md)

Nếu loại đủ 110 luồng mâu thuẫn và giữ các luồng còn lại, kết quả **dự kiến** trước khi chia là **1.264.965 luồng**, gồm **943.261 Benign** và **321.704 Attack**. Các con số này được tính từ log. Ngày 3 xác nhận lại bằng kết quả chạy bước làm sạch và phân vùng.

**Tổng kết cuối ngày.** Đã hoàn thành kiểm kê, chọn nhãn, rà cột và đếm nhóm trùng/mâu thuẫn. Việc đầu tiên của Ngày 3 là ghép ba tệp theo kiểu cột thống nhất, áp dụng quy tắc xử lý nhóm mâu thuẫn rồi tạo ba phân vùng. Các ghi chú bài nền đã có được dùng khi hoàn thiện ma trận khảo sát.
