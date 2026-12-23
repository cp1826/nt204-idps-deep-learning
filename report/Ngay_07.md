# Ngày 7 · Phát lại điểm MLP và mô phỏng IDS/IPS

**Đồ án NT204 · Mốc Ngày 7 trong kế hoạch sau giữa kỳ**

Đã kiểm thử quy tắc quyết định rồi phát lại cùng **190.130 luồng test** cho hai chế độ. IDS cảnh báo **48.563** lần và cho qua toàn bộ luồng. IPS mô phỏng **48.563** lượt chặn, gồm **48.218** luồng Attack và **345** luồng Benign. Hai tỷ lệ chặn của IPS khớp với recall và FPR của MLP trên tập test Ngày 6. [Kế hoạch Ngày 7](https://github.com/cp1826/nt204-idps-deep-learning/blob/35e3b6278b775c04e87f0db9ab0a9b03e9e21cc1/Ke_hoach_10_ngay_NT204_IDPS.md#ngày-7--1812--mô-phỏng-hai-chế-độ-ids-và-ips) · [Báo cáo Ngày 6](Ngay_06.md)

## 1. Viết quy tắc quyết định và kiểm thử

Hàm `decide()` nhận điểm `p_attack`, ngưỡng và chế độ. Demo dùng MLP với ngưỡng Max F1 **`0.658966064453125`** từ cấu hình đã khóa ở Ngày 5. Khi `p_attack >= threshold`, IDS ghi cảnh báo và cho qua, còn IPS mô phỏng chặn. Khi điểm dưới ngưỡng, cả hai chế độ cho qua. [Cấu hình đã khóa](../results/day5_locked_config.json) · [Script quy tắc và kiểm thử](../demo/replay_idps.py)

| Ca kiểm thử | Điểm `p_attack` hiển thị | IDS | IPS |
| --- | ---: | --- | --- |
| Dưới ngưỡng | 0,648966064 | Cho qua | Cho qua |
| Đúng bằng ngưỡng | 0,658966064 | Cảnh báo và cho qua | Chặn mô phỏng |
| Trên ngưỡng | 0,668966064 | Cảnh báo và cho qua | Chặn mô phỏng |
| Luồng Benign `DoS-Wednesday`, dòng `363055` | 0,999879100 | Cảnh báo và cho qua | Chặn nhầm trong mô phỏng |

Cả bốn ca cho kết quả đúng dự kiến. Ca bằng ngưỡng kiểm tra phép so sánh `>=`. Luồng Benign dòng `363055` đến từ tập test Ngày 6 và xuất hiện trong cả hai nhật ký phát lại, với `alert=True`, `action=Allow` ở IDS và `action=Drop` ở IPS. [Ca lỗi đã trích ở Ngày 6](../results/day6_mlp_error_examples.csv) · [Log IDS](../results/day7_ids_log.parquet) · [Log IPS](../results/day7_ips_log.parquet)

## 2. Phát lại toàn bộ tập test và ghi nhật ký

Đọc điểm MLP đã lưu từ Ngày 6, sắp xếp theo `(source_file, source_row)` và kiểm tra 190.130 định danh duy nhất. IDS và IPS nhận cùng chuỗi điểm theo cùng thứ tự. Script dùng nhãn thật để đếm kết quả sau khi đã ghi quyết định. Mỗi dòng log chứa định danh, thứ tự phát lại, nhãn gốc, nhãn nhị phân, điểm, ngưỡng, chế độ, cờ cảnh báo, hành động và thời gian quyết định tính bằng nano giây. [Điểm MLP trên test](../results/day6_mlp_test.parquet) · [Script phát lại](../demo/replay_test.py)

| Chỉ số | IDS | IPS |
| --- | ---: | ---: |
| Luồng đã phát lại | 190.130 | 190.130 |
| Cảnh báo | 48.563 | 0 |
| Luồng cho qua | 190.130 | 141.567 |
| Tổng lượt chặn mô phỏng | 0 | 48.563 |
| Luồng Attack bị chặn | 0 | 48.218 |
| Luồng Benign bị chặn nhầm | 0 | 345 |
| Tỷ lệ Attack bị chặn | 0% | 99,0570% |
| Tỷ lệ Benign bị chặn | 0% | 0,2439% |
| p95 thời gian quyết định | 0,200 µs | 0,200 µs |

Mỗi luồng có cảnh báo ở IDS đều tương ứng với một lượt Drop ở IPS. Trên toàn tập test, IPS chặn **48.218/48.677** luồng Attack và **345/141.453** luồng Benign. Hai kết quả khớp lần lượt với TP và FP của MLP ở ngưỡng demo. [Bảng phát lại](../results/day7_replay_summary.csv) · [Bảng chấm test Ngày 6](../results/day6_test_metrics.csv)

## 3. Đo thời gian ra quyết định

Mỗi chế độ làm nóng bằng **1.000 lượt gọi** rồi dùng `perf_counter_ns()` để đo lời gọi `decide()` cho từng luồng trong **190.130 lượt phát lại**. Script tính p95 từ các thời lượng ghi trong log và đổi sang micro giây. Ở Ngày 7, đầu vào phép đo là điểm `p_attack` đã có sẵn. Ở Ngày 6, phép đo bắt đầu từ lời gọi `predict_proba()` với đặc trưng đã chuẩn bị. [Bảng phát lại Ngày 7](../results/day7_replay_summary.csv) · [Bảng độ trễ suy luận Ngày 6](../results/day6_inference_latency.csv)

## 4. Lệnh PowerShell đã chạy

Chạy hai lệnh theo thứ tự từ thư mục gốc `AI`.

```powershell
python -u .\demo\replay_idps.py
python -u .\demo\replay_test.py
```

Lệnh đầu in ngưỡng, quyết định trên từng ca và dòng `OK: 4 replay cases verified`. Lệnh sau in bảng tổng hợp hai chế độ và dòng `OK: replay logs saved and IPS drop rates match Day 6`.

## 5. Tệp tạo trong Ngày 7

| Tệp | Nội dung |
| --- | --- |
| [demo/replay_idps.py](../demo/replay_idps.py) | Hàm quyết định IDS/IPS và kịch bản kiểm thử bốn ca. |
| [demo/replay_test.py](../demo/replay_test.py) | Phát lại toàn bộ tập test, ghi log, đo p95 và đối chiếu với Ngày 6. |
| [results/day7_ids_log.parquet](../results/day7_ids_log.parquet) | 190.130 bản ghi IDS gồm điểm, cờ cảnh báo và hành động. |
| [results/day7_ips_log.parquet](../results/day7_ips_log.parquet) | 190.130 bản ghi IPS gồm điểm và hành động Allow/Drop mô phỏng. |
| [results/day7_replay_summary.csv](../results/day7_replay_summary.csv) | Số cảnh báo, số lượt chặn theo nhãn, tỷ lệ chặn và p95 của hai chế độ. |
