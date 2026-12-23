# Ngày 3 · Làm sạch, chia tập và chuẩn hóa dữ liệu IDPS

**Đồ án NT204 · Mốc Ngày 3 trong kế hoạch sau giữa kỳ**

Đã tạo tập dữ liệu **1.264.965 luồng** từ ba tệp CIC-IDS2017 Cleaned, chia các luồng thành train, validation và test, rồi lưu bộ chuẩn hóa cho MLP. DNN dạng MLP và Random Forest sẽ dùng cùng phân vùng và cùng 77 đặc trưng. [Báo cáo Ngày 2](Ngay_02.md) · [Kế hoạch sau giữa kỳ](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md)

## 1. Ghép và làm sạch dữ liệu

Ghép các luồng thuộc phạm vi Benign, DoS và DDoS từ `Benign-Monday`, `DoS-Wednesday` và `DDoS-Friday`. Chuẩn hóa kiểu lưu trữ của sáu cột số nguyên về `int32`, gồm `Fwd Seg Size Min`, `Fwd Act Data Packets`, hai cột `Subflow Bwd Packets` và `Subflow Fwd Packets`, cùng `Total Backward Packets` và `Total Fwd Packets`.

Nhóm các luồng theo toàn bộ 77 đặc trưng và loại **110 luồng thuộc 55 nhóm có cả nhãn Benign và Attack**. Mỗi nhóm mâu thuẫn gồm một luồng Benign và một luồng Attack. Các nhóm trùng cùng nhãn được giữ để phân bổ theo nhóm ở bước chia tập. Cột `Label` giữ nhãn gốc, cột `target` mã hóa Benign thành `0` và Attack thành `1`. Cặp `source_file` và `source_row` dùng để truy lại bản ghi nguồn.

| Giai đoạn | Tổng số luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
| Sau khi lọc phạm vi ở Ngày 2 | 1.265.075 | 943.316 | 321.759 |
| Loại do mâu thuẫn nhãn | 110 | 55 | 55 |
| **Tập sạch** | **1.264.965** | **943.261** | **321.704** |

Đầu ra là `data/cicids2017_scope_clean.parquet`. Số dòng đầu ra khớp với dự kiến ở Ngày 2 và tỷ lệ Attack sau làm sạch là **25,43%**. [Log làm sạch](../Ngay_03_lam_sach.txt)

## 2. Chia tập theo nhóm đặc trưng

Dùng DuckDB **2.0.1** và seed **42** để tạo mã nhóm `group_id` từ 77 giá trị đặc trưng. Dùng mã nhóm để gán luồng vào một trong ba tập theo tỷ lệ mục tiêu **70/15/15**. Các luồng có cùng vector đặc trưng nhận cùng mã nhóm và cùng giá trị `split`.

| Tập | Số luồng | Tỷ lệ trên tập sạch | Benign | Attack | Tỷ lệ Attack trong tập |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train | 884.990 | 69,96% | 659.992 | 224.998 | 25,42% |
| Validation | 189.845 | 15,01% | 141.816 | 48.029 | 25,30% |
| Test | 190.130 | 15,03% | 141.453 | 48.677 | 25,60% |
| **Tổng** | **1.264.965** | **100%** | **943.261** | **321.704** | **25,43%** |

| Nhãn gốc | Train | Validation | Test |
| --- | ---: | ---: | ---: |
| Benign | 659.992 | 141.816 | 141.453 |
| DDoS | 89.578 | 19.032 | 19.404 |
| DoS GoldenEye | 7.163 | 1.541 | 1.582 |
| DoS Hulk | 120.805 | 25.872 | 26.115 |
| DoS Slowhttptest | 3.647 | 774 | 807 |
| DoS slowloris | 3.805 | 810 | 769 |

Kiểm tra tệp đã chia cho kết quả **0 mã bản ghi trùng** và **0 nhóm xuất hiện ở nhiều tập**. Tổng số luồng và số mẫu của hai lớp bằng tập sạch. Phân bố nhãn gốc được giữ trong bảng để đối chiếu khi đánh giá recall theo từng loại tấn công.

Đầu ra là `data/cicids2017_scope_split.parquet`. Đây là cách chia theo nhóm đặc trưng trong cùng bộ dữ liệu. Kết quả đánh giá sau này phản ánh giao thức chia này. [Log chia tập](../Ngay_03_chia_tap.txt)

## 3. Chuẩn hóa đặc trưng cho MLP

Dùng `StandardScaler` trong scikit-learn **1.9.1** để tính trung bình và độ lệch chuẩn theo từng cột. Bộ chuẩn hóa được tính theo lô bằng `partial_fit` trên đúng **884.990 luồng train**. Dùng các tham số train đã lưu để chạy thử phép biến đổi trên mỗi tập. Lô đầu ra được chuyển thành `float32` cho MLP.

| Tập kiểm tra | Kích thước `X` | Kích thước `y` | Kết quả |
| --- | --- | --- | --- |
| Train | 256 × 77 | 256 | Toàn bộ giá trị hữu hạn |
| Validation | 256 × 77 | 256 | Toàn bộ giá trị hữu hạn |
| Test | 256 × 77 | 256 | Toàn bộ giá trị hữu hạn |

Đã lưu bộ chuẩn hóa cùng danh sách 77 đặc trưng theo thứ tự vào `data/mlp_preprocessing.joblib`. Dùng danh sách đó để lấy `X`, lấy `target` làm `y`, và dùng `split` để chọn phân vùng. Các cột `Label`, `target`, `source_file`, `source_row`, `group_id` và `split` phục vụ huấn luyện, đánh giá hoặc đối chiếu theo vai trò riêng của chúng. Random Forest nhận giá trị đặc trưng gốc. [Log tiền xử lý](../Ngay_03_tien_xu_ly.txt)

## 4. Bàn giao Ngày 4

| Tệp | Vai trò |
| --- | --- |
| `data/cicids2017_scope_clean.parquet` | Tập đã loại 110 luồng mâu thuẫn nhãn. |
| `data/cicids2017_scope_split.parquet` | Tập dùng chung cho MLP và Random Forest, có cột `split` để đọc đúng phân vùng. |
| `data/mlp_preprocessing.joblib` | Bộ chuẩn hóa MLP và thứ tự 77 đặc trưng. |

**Việc đầu tiên của Ngày 4** là chạy thử MLP trên một phần nhỏ của train và kiểm tra đầu ra trên validation. Sau đó huấn luyện MLP và Random Forest theo cùng phân vùng đã chốt, lưu mô hình cùng điểm dự đoán validation để chọn ngưỡng ở Ngày 5. [Kế hoạch Ngày 4](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-4--1512--huấn-luyện-dnn-và-dựng-đối-chứng-ml)
