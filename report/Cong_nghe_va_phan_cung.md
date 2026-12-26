# Công nghệ và phần cứng thực hiện đồ án NT204

Đồ án xây dựng và đánh giá hệ thống phát hiện và ngăn chặn xâm nhập mạng (IDPS) ở cấp luồng. Thực nghiệm dùng **8 tệp CIC-IDS2017 Cleaned V3**, gồm **2.313.810 luồng nguồn** và **77 đặc trưng số**. Mô hình MLP phân loại luồng thành Benign hoặc Attack, Random Forest làm đối chứng, và chương trình phát lại mô phỏng hai chế độ IDS và IPS từ điểm dự đoán đã lưu. [Phạm vi dữ liệu](Ngay_02_full_scope.md) · [Báo cáo mô phỏng](Ngay_07_full_scope.md)

## Phần cứng và hệ điều hành

| Thành phần | Cấu hình máy thực nghiệm |
| --- | --- |
| Máy tính | Lenovo ThinkPad P16 Gen 2 |
| CPU | Intel Core i7-13850HX thế hệ 13, 20 lõi vật lý và 28 luồng logic |
| RAM | 63,66 GiB bộ nhớ vật lý hệ điều hành nhận diện |
| Đồ họa | Intel UHD Graphics và NVIDIA RTX 2000 Ada Generation Laptop GPU với khoảng 8 GiB VRAM |
| Lưu trữ dự án | SSD Samsung NVMe `MZVL41T0HBLB-00BH2`. Phân vùng `D:` dùng NTFS, dung lượng khoảng 700,20 GiB |
| Hệ điều hành | Windows 11 Pro 64-bit, build 26300 |

Tiền xử lý, huấn luyện và suy luận đều chạy trên CPU. Random Forest dùng `n_jobs=4` khi huấn luyện. Trong phép đo độ trễ Ngày 6, cả hai mô hình dùng một luồng CPU, kích thước lô 1, 100 lượt làm nóng và 1.000 lượt đo. Kết quả p95 của lời gọi `predict_proba` trên đầu vào đã tiền xử lý là **0,1165 ms/luồng** với MLP và **1,6728 ms/luồng** với Random Forest. [Mã huấn luyện RF](../experiment/train_rf_full_scope.py) · [CSV độ trễ](../results/day6_full_scope_inference_latency.csv)

## Công nghệ phần mềm

| Công nghệ | Phiên bản | Vai trò trong đồ án |
| --- | --- | --- |
| Python | 3.14.8 | Chạy các script kiểm kê, tiền xử lý, huấn luyện, đánh giá và mô phỏng. |
| DuckDB | 2.0.1 | Truy vấn trực tiếp Parquet bằng SQL, thống kê nhãn, kiểm tra vector trùng và tạo phân vùng. |
| PyArrow | 26.0.1 | Đọc cấu trúc cột Parquet và kiểm tra kiểu dữ liệu giữa các tệp nguồn. |
| NumPy | 2.5.4 | Chuẩn bị mảng đặc trưng `float32`, thao tác với điểm dự đoán và tính phân vị độ trễ. |
| pandas | 3.1.2 | Đối chiếu định danh bản ghi, tổng hợp kết quả và xuất bảng CSV, nhật ký Parquet. |
| scikit-learn | 1.9.1 | Cung cấp `StandardScaler`, `MLPClassifier`, `RandomForestClassifier` và các hàm tính chỉ số đánh giá. |
| Joblib | 1.6.0 | Lưu và tải bộ tiền xử lý và checkpoint mô hình. |
| Matplotlib | 3.11.2 | Vẽ đường Precision–Recall trên tập test. |
| threadpoolctl | 3.8.0 | Giới hạn số luồng tính toán trong phép đo độ trễ. |
| PowerShell | 7.7.0 | Chạy các lệnh tái lập trên Windows. |
| Git | 2.53.0.windows.2 | Quản lý phiên bản mã nguồn, tài liệu và kết quả tổng hợp. |

Các phiên bản Python và thư viện trong bảng khớp với môi trường dùng để tái lập Ngày 1–8. [Hướng dẫn cài đặt và tái lập](Huong_dan_tai_lap_Ngay_01_08.md)

## Cách các công nghệ phối hợp

1. **Chuẩn bị dữ liệu.** DuckDB và PyArrow kiểm kê tám tệp, chuẩn hóa nhãn và chia tập theo nhóm đặc trưng. `StandardScaler` học tham số từ train để chuẩn hóa đầu vào cho MLP. [Tiền xử lý Ngày 3](Ngay_03_full_scope.md)
2. **Huấn luyện và khóa ngưỡng.** MLP có ba tầng ẩn 128–64–32. Random Forest đối chứng dùng 30 cây. Ngưỡng được chọn trên validation và lưu cùng mã SHA-256 của checkpoint trong JSON để chấm lại đúng cặp mô hình và ngưỡng. [Huấn luyện Ngày 4](Ngay_04_full_scope.md) · [Khóa ngưỡng Ngày 5](Ngay_05_full_scope.md)
3. **Đánh giá và mô phỏng.** scikit-learn tính các chỉ số phát hiện, pandas tổng hợp recall theo nhãn, và Matplotlib xuất biểu đồ. Chương trình phát lại dùng chung điểm MLP để ghi cảnh báo IDS hoặc quyết định Drop mô phỏng của IPS. [Chấm test Ngày 6](Ngay_06_full_scope.md) · [Đánh giá bổ sung Ngày 8](Ngay_08_full_scope.md)
