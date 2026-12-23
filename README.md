# NT204 — IDPS sử dụng Deep Learning

Đồ án khảo sát Deep Learning cho hệ thống phát hiện và ngăn chặn xâm nhập mạng. Kế hoạch hiện hành so sánh MLP và Random Forest cho bài toán phân loại luồng Benign/Attack trên **cả 8 tệp CIC-IDS2017 Cleaned V3**, giữ 14 nhãn tấn công gốc để báo cáo recall theo loại. RQ4 đánh giá riêng trên ba tệp Friday. Demo phát lại điểm MLP để mô phỏng IDS cảnh báo và cho qua, hoặc IPS áp dụng quyết định Drop theo ngưỡng.

## Kế hoạch và khảo sát

| Tài liệu | Nội dung |
| --- | --- |
| [Kế hoạch 10 ngày](Ke_hoach_10_ngay_NT204_IDPS.md) | Giao thức thực nghiệm 8 tệp, đầu ra từng ngày và tiêu chí bàn giao. |
| [Hướng dẫn tự chạy Ngày 1–3](report/Huong_dan_tai_lap_Ngay_01_03.md) | Cài môi trường, chuẩn bị dữ liệu, chạy các lệnh và đối chiếu đầu ra trên PowerShell. |
| [Ngày 1 · Đợt 8 tệp](report/Ngay_01_full_scope.md) | Bối cảnh, đề cương RQ1–RQ4, sáu nguồn khảo sát và kết quả kiểm kê theo nhãn. |
| [Ma trận khảo sát](survey/ma_tran_khao_sat.md) | Sáu công trình theo nhóm nền tảng, IDS và IPS, cùng phần tổng hợp RQ1. |

## Kết quả đợt Benign, DoS và DDoS

Các báo cáo, script đánh giá và đầu ra dưới đây thuộc đợt thực nghiệm ba tệp. Các chỉ số cho phạm vi 8 tệp sẽ được tạo sau khi chạy lại theo kế hoạch hiện hành.

| Tài liệu | Nội dung |
| --- | --- |
| [Ngày 6](report/Ngay_06.md) · [Chỉ số test](results/day6_test_metrics.csv) | So sánh MLP và Random Forest về phát hiện, báo nhầm và độ trễ suy luận. |
| [Ngày 7](report/Ngay_07.md) · [Kết quả mô phỏng](results/day7_replay_summary.csv) | Phát lại điểm MLP, kiểm tra quy tắc IDS/IPS và tính tỷ lệ chặn nhầm. |
| [Ngày 8](report/Ngay_08.md) | Thảo luận RQ2–RQ3, kiểm thử Random Forest khi giữ riêng `DDoS-Friday` và đề xuất hướng phát triển. |

## Làm việc từ máy khác

```sh
git clone https://github.com/cp1826/nt204-idps-deep-learning.git
cd nt204-idps-deep-learning
```

Dùng `git pull --ff-only` để cập nhật trước khi làm việc. Sau khi lưu các thay đổi vào một commit, dùng `git push` để đồng bộ lên GitHub. Tải bản **CIC-IDS2017 Cleaned V3** vào `data/`. Git bỏ qua `data/`, `checkpoints/` và các tệp Parquet, vì vậy mỗi máy cần chuẩn bị riêng các đầu vào cho lượt chạy. [Bộ dữ liệu trên Kaggle](https://www.kaggle.com/datasets/dhoogla/cicids2017) · [Phạm vi và tệp nguồn Ngày 2](report/Ngay_02_full_scope.md)

## Chạy demo của đợt ba tệp

Từ thư mục gốc của repo, chạy lệnh sau để kiểm tra bốn ca IDS/IPS bằng cấu hình và mẫu điểm đã lưu trong `results/`. Kết quả dự kiến là `OK: 4 replay cases verified`. [Báo cáo Ngày 7](report/Ngay_07.md#4-lệnh-powershell-đã-chạy)

```powershell
python -u .\demo\replay_idps.py
```

## Chạy lại đánh giá và mô phỏng của đợt ba tệp

Môi trường hiện tại dùng Python 3.14.8, DuckDB 2.0.1 và scikit-learn 1.9.1. Cài các thư viện trong môi trường Python của dự án.

```powershell
python -m pip install duckdb==2.0.1 scikit-learn==1.9.1 joblib matplotlib numpy pandas pyarrow threadpoolctl
```

Để chấm lại bản đã khóa, chuẩn bị `data/cicids2017_scope_split.parquet`, hai checkpoint `checkpoints/day4_mlp.joblib` và `checkpoints/day4_rf.joblib`, cùng [cấu hình Ngày 5](results/day5_locked_config.json) tương ứng. Các script đánh giá kiểm tra SHA-256 của checkpoint theo cấu hình. Để huấn luyện lại, chuẩn bị dữ liệu đã chia và `data/mlp_preprocessing.joblib` theo Ngày 3, chạy MLP trước Random Forest theo Ngày 4, rồi chọn ngưỡng validation và lưu cấu hình mới theo Ngày 5. [Tiền xử lý](report/archive/Ngay_03.md) · [Huấn luyện](report/Ngay_04.md#3-lệnh-powershell) · [Chọn ngưỡng và khóa cấu hình](report/Ngay_05.md#4-lệnh-powershell-đã-chạy)

Chạy từ thư mục gốc của repo bằng PowerShell.

```powershell
python -u .\experiment\evaluate_test.py
python -u .\experiment\benchmark_inference.py
python -u .\demo\replay_test.py
```

Lệnh đầu chấm test và xuất `results/day6_mlp_test.parquet`. Lệnh thứ hai ghi độ trễ suy luận. Lệnh cuối dùng điểm MLP để ghi nhật ký IDS/IPS và đối chiếu tỷ lệ Drop với chỉ số Ngày 6. Các lệnh cập nhật đầu ra trong `results/`. [Đầu ra Ngày 6](report/Ngay_06.md#5-tệp-tạo-trong-ngày-6) · [Đầu ra Ngày 7](report/Ngay_07.md#5-tệp-tạo-trong-ngày-7)
