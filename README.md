# NT204 — IDPS sử dụng Deep Learning

Đồ án khảo sát Deep Learning cho hệ thống phát hiện và ngăn chặn xâm nhập mạng. Kế hoạch hiện hành so sánh MLP và Random Forest cho bài toán phân loại luồng Benign/Attack trên **cả 8 tệp CIC-IDS2017 Cleaned V3**, giữ 14 nhãn tấn công gốc để báo cáo recall theo loại. RQ4 đánh giá riêng trên ba tệp Friday. Demo phát lại điểm MLP để mô phỏng IDS cảnh báo và cho qua, hoặc IPS áp dụng quyết định Drop theo ngưỡng.

## Tái lập Ngày 1–8 trên Windows

Hướng dẫn đi từ tám tệp Parquet nguồn đến báo cáo Ngày 8. Dùng PowerShell từ thư mục gốc của repo và môi trường Python 3.14.8. [Hướng dẫn tái lập Ngày 1–8](report/Huong_dan_tai_lap_Ngay_01_08.md)

```powershell
git clone https://github.com/cp1826/nt204-idps-deep-learning.git
Set-Location .\nt204-idps-deep-learning
```

Đặt bản **CIC-IDS2017 Cleaned V3** gồm đủ tám tệp `*-no-metadata.parquet` vào `data/`. Git bỏ qua `data/`, `checkpoints/` và các tệp Parquet. Khi chuyển máy, sao chép các đầu ra cục bộ của lượt chạy hoặc tạo lại chúng theo hướng dẫn. [Bộ dữ liệu trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017) · [Danh sách tám tệp nguồn](report/Huong_dan_tai_lap_Ngay_01_08.md#chuẩn-bị-môi-trường-và-dữ-liệu)

## Báo cáo và đầu ra của đợt 8 tệp

| Mốc | Báo cáo và kết quả |
| --- | --- |
| **Ngày 1–3** | Kiểm kê **2.313.810 luồng**, chốt giao thức, lọc trùng và chuẩn bị **2.289.995 luồng** cho phép chia theo nhóm. [Ngày 1](report/Ngay_01_full_scope.md) · [Ngày 2](report/Ngay_02_full_scope.md) · [Ngày 3](report/Ngay_03_full_scope.md) |
| **Ngày 4** | Huấn luyện MLP trên cùng dữ liệu với Random Forest 30 cây, rồi so sánh RF 30 và 60 cây trên validation. Chọn 30 cây làm đối chứng. [Báo cáo huấn luyện](report/Ngay_04_full_scope.md) |
| **Ngày 5** | Chọn hai ngưỡng từ validation cho mỗi mô hình và khóa checkpoint bằng SHA-256. [Báo cáo chọn ngưỡng](report/Ngay_05_full_scope.md) · [Cấu hình khóa](results/day5_full_scope_locked_config.json) |
| **Ngày 6** | Chấm **346.831 luồng test**, báo cáo recall theo 14 nhãn Attack, đo p50/p95 và phân tích bốn ca lỗi MLP. [Báo cáo test](report/Ngay_06_full_scope.md) · [Chỉ số test](results/day6_full_scope_test_metrics.csv) |
| **Ngày 7** | IDS ghi **50.175 cảnh báo**. IPS mô phỏng Drop **49.758 Attack** và **417 Benign**. [Báo cáo mô phỏng](report/Ngay_07_full_scope.md) · [Bảng tổng kết](results/day7_full_scope_replay_summary.csv) |
| **Ngày 8** | Đánh giá trên **516.824 luồng Friday** và chạy ablation DoS/DDoS trên đúng tập test Ngày 6. Tổng hợp RQ1–RQ4. [Báo cáo Ngày 8](report/Ngay_08_full_scope.md) · [Đối chiếu Friday](results/day8_friday_test_comparison.csv) · [Đối chiếu ablation](results/day8_dos_ablation_test_comparison.csv) |

[Kế hoạch 10 ngày](Ke_hoach_10_ngay_NT204_IDPS.md) mô tả giao thức và tiêu chí bàn giao. [Ma trận khảo sát](survey/ma_tran_khao_sat.md) đối chiếu sáu công trình về dữ liệu, vai trò IDS/IPS, giao thức đánh giá và giới hạn.

## Kiểm tra demo IDS/IPS của đợt 8 tệp

Sau khi có JSON khóa Ngày 5, tệp điểm MLP và CSV các ca lỗi từ Ngày 6, dùng Python đã cài thư viện của dự án để kiểm tra bốn ca. Kết quả dự kiến là `OK: 4 replay cases verified`. [Hướng dẫn phát lại toàn bộ](report/Huong_dan_tai_lap_Ngay_01_08.md#ngày-7--phát-lại-idsips)

```powershell
python -B -X utf8 .\demo\replay_idps_full_scope.py --check-only
```
