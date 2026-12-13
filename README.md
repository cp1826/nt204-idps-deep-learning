# NT204 — IDPS sử dụng Deep Learning

Đồ án khảo sát Deep Learning cho hệ thống phát hiện và ngăn chặn xâm nhập mạng. Phần thực nghiệm so sánh MLP và Random Forest trên cùng phân vùng **CIC-IDS2017 Cleaned V3** cho bài toán phân loại luồng Benign/Attack trong phạm vi Benign, DoS và DDoS. Demo phát lại điểm MLP để mô phỏng IDS cảnh báo và cho qua, hoặc IPS áp dụng quyết định Drop theo ngưỡng.

## Tài liệu và kết quả

| Tài liệu | Nội dung |
| --- | --- |
| [Kế hoạch 10 ngày](Ke_hoach_10_ngay_NT204_IDPS.md) | Lịch thực hiện hiện tại, đầu ra từng ngày và tiêu chí bàn giao. |
| [Ma trận khảo sát](survey/ma_tran_khao_sat.md) | Sáu công trình theo nhóm nền tảng, IDS và IPS, cùng phần tổng hợp RQ1. |
| [Ngày 6](report/Ngay_06.md) · [Chỉ số test](results/day6_test_metrics.csv) | So sánh MLP và Random Forest về phát hiện, báo nhầm và độ trễ suy luận. |
| [Ngày 7](report/Ngay_07.md) · [Kết quả mô phỏng](results/day7_replay_summary.csv) | Phát lại điểm MLP, kiểm tra quy tắc IDS/IPS và tính tỷ lệ chặn nhầm. |
| [Ngày 8](report/Ngay_08.md) | Thảo luận RQ2–RQ3, kiểm thử Random Forest khi giữ riêng Friday và đề xuất hướng phát triển. |

## Làm việc từ máy khác

```sh
git clone https://github.com/cp1826/nt204-idps-deep-learning.git
cd nt204-idps-deep-learning
```

Dùng `git pull --ff-only` để cập nhật trước khi làm việc. Sau khi lưu các thay đổi vào một commit, dùng `git push` để đồng bộ lên GitHub. Tải bản **CIC-IDS2017 Cleaned V3** vào `data/`. Git bỏ qua `data/`, `checkpoints/` và các tệp Parquet, vì vậy mỗi máy cần chuẩn bị riêng các đầu vào cho lượt chạy. [Bộ dữ liệu trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017) · [Phạm vi và tệp nguồn Ngày 2](report/Ngay_02.md)

## Chạy demo nhanh

Từ thư mục gốc của repo, chạy lệnh sau để kiểm tra bốn ca IDS/IPS bằng cấu hình và mẫu điểm đã lưu trong `results/`. Kết quả dự kiến là `OK: 4 replay cases verified`. [Báo cáo Ngày 7](report/Ngay_07.md#4-lệnh-powershell-đã-chạy)

```powershell
python -u .\demo\replay_idps.py
```

## Chạy lại phần đánh giá và mô phỏng

Môi trường hiện tại dùng Python 3.14.8, DuckDB 2.0.1 và scikit-learn 1.9.1. Cài các thư viện trong môi trường Python của dự án.

```powershell
python -m pip install duckdb==2.0.1 scikit-learn==1.9.1 joblib matplotlib numpy pandas pyarrow threadpoolctl
```

Để chấm lại bản đã khóa, chuẩn bị `data/cicids2017_scope_split.parquet`, hai checkpoint `checkpoints/day4_mlp.joblib` và `checkpoints/day4_rf.joblib`, cùng [cấu hình Ngày 5](results/day5_locked_config.json) tương ứng. Các script đánh giá kiểm tra SHA-256 của checkpoint theo cấu hình. Để huấn luyện lại, chuẩn bị dữ liệu đã chia và `data/mlp_preprocessing.joblib` theo Ngày 3, chạy MLP trước Random Forest theo Ngày 4, rồi chọn ngưỡng validation và lưu cấu hình mới theo Ngày 5. [Tiền xử lý](report/Ngay_03.md) · [Huấn luyện](report/Ngay_04.md#3-lệnh-powershell) · [Chọn ngưỡng và khóa cấu hình](report/Ngay_05.md#4-lệnh-powershell-đã-chạy)

Chạy từ thư mục gốc của repo bằng PowerShell.

```powershell
python -u .\experiment\evaluate_test.py
python -u .\experiment\benchmark_inference.py
python -u .\demo\replay_test.py
```

Lệnh đầu chấm test và xuất `results/day6_mlp_test.parquet`. Lệnh thứ hai ghi độ trễ suy luận. Lệnh cuối dùng điểm MLP để ghi nhật ký IDS/IPS và đối chiếu tỷ lệ Drop với chỉ số Ngày 6. Các lệnh cập nhật đầu ra trong `results/`. [Đầu ra Ngày 6](report/Ngay_06.md#5-tệp-tạo-trong-ngày-6) · [Đầu ra Ngày 7](report/Ngay_07.md#5-tệp-tạo-trong-ngày-7)
