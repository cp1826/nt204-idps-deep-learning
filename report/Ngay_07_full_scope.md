# Ngày 7 · Phát lại điểm MLP và mô phỏng IDS/IPS trên 8 tệp

**Đồ án NT204 · CIC-IDS2017 Cleaned V3**

Đã kiểm tra bốn ca quyết định và phát lại cùng **346.831 luồng test** cho hai chế độ. IDS ghi **50.175 cảnh báo** và cho qua mọi luồng. IPS mô phỏng **50.175 lượt Drop**, gồm **49.758 Attack** và **417 Benign**. Tỷ lệ chặn và chặn nhầm khớp với recall và FPR của MLP tại ngưỡng Max F1 ở Ngày 6. [Kế hoạch Ngày 7](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-7--mô-phỏng-hai-chế-độ-ids-và-ips-trên-test-đầy-đủ) · [Báo cáo Ngày 6](Ngay_06_full_scope.md)

## 1. Đầu vào và cách phát lại

1. Đọc điểm `p_attack`, nhãn thật và định danh từ tệp điểm MLP Ngày 6. Kiểm tra định danh `(source_file, source_row)` duy nhất và sắp xếp theo cặp này để hai chế độ phát lại cùng bản ghi theo cùng thứ tự. Tập đầu vào gồm **50.687 Attack** và **296.144 Benign**. [Điểm MLP trên test](../results/day6_full_scope_mlp_test.parquet)
2. Đọc ngưỡng **Max F1 của MLP** từ JSON khóa, có giá trị **`0.5190425515174866`**. Hàm `decide()` nhận điểm, ngưỡng và chế độ. Nhãn thật được dùng sau khi ghi quyết định để tính kết quả theo Attack và Benign. [JSON khóa Ngày 5](../results/day5_full_scope_locked_config.json) · [Quy tắc quyết định](../demo/replay_idps_full_scope.py)
3. Chạy kiểm thử dưới, bằng và trên ngưỡng cùng một ca chặn nhầm từ test. Sau đó phát lại toàn bộ dữ liệu và lưu log riêng cho IDS và IPS. Mỗi log có tệp và dòng nguồn, thứ tự phát lại, điểm MLP, ngưỡng, chế độ, trạng thái cảnh báo, hành động, thời gian quyết định và nhãn để chấm. [Script phát lại 8 tệp](../demo/replay_idps_full_scope.py)

| Điều kiện | IDS | IPS |
| --- | --- | --- |
| `p_attack < threshold` | Cho qua | Cho qua |
| `p_attack >= threshold` | Cảnh báo và cho qua | Drop mô phỏng |

## 2. Kiểm thử bốn ca

| Ca | Điểm `p_attack` | IDS | IPS |
| --- | ---: | --- | --- |
| Dưới ngưỡng | `0.25952127575874329` | Cho qua | Cho qua |
| Bằng ngưỡng | `0.51904255151748657` | Cảnh báo và cho qua | Drop |
| Trên ngưỡng | `0.75952127575874329` | Cảnh báo và cho qua | Drop |
| Benign · `DoS-Wednesday-no-metadata.parquet`, dòng `24772` | `0.99999833106994629` | Cảnh báo và cho qua | Drop nhầm |

Ba ca đầu dùng điểm dựng để kiểm tra biên so sánh `>=`. Ca cuối lấy đúng luồng Benign có điểm FP cao nhất trong phân tích Ngày 6. Điểm của ca này lấy từ tệp điểm Parquet. Khi phát lại toàn bộ, cùng bản ghi ở vị trí **190.459** xuất hiện trong cả hai log, với hành động **Allow** ở IDS và **Drop** ở IPS. [CSV ca lỗi Ngày 6](../results/day6_full_scope_mlp_error_examples.csv) · [Log IDS](../results/day7_full_scope_ids_log.parquet) · [Log IPS](../results/day7_full_scope_ips_log.parquet)

## 3. Kết quả phát lại toàn bộ tập test

| Chế độ | Luồng | Cảnh báo | Cho qua | Drop | Attack bị Drop | Benign bị Drop | Tỷ lệ Attack bị Drop | Tỷ lệ Benign bị Drop |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| IDS | 346.831 | 50.175 | 346.831 | 0 | 0 | 0 | 0,0000% | 0,0000% |
| IPS | 346.831 | 0 | 296.656 | 50.175 | 49.758 | 417 | 98,1672% | 0,1408% |

Đã mở lại hai log để xác nhận cùng thứ tự và cùng điểm với tệp MLP Ngày 6. Tập luồng được IDS cảnh báo khớp từng định danh với tập luồng bị IPS Drop. [Bảng tổng kết](../results/day7_full_scope_replay_summary.csv) · [Điểm MLP trên test](../results/day6_full_scope_mlp_test.parquet)

| Đối chiếu IPS với MLP tại Max F1 | Tử số / mẫu số | Kết quả |
| --- | ---: | ---: |
| Attack bị Drop · recall | 49.758 / 50.687 | 98,1672% |
| Benign bị Drop · FPR | 417 / 296.144 | 0,1408% |
| Attack được cho qua · FN | 929 / 50.687 | 1,8328% |
| Benign được cho qua · TN | 295.727 / 296.144 | 99,8592% |

Tại ngưỡng đang dùng, chính sách IPS biến mỗi dự đoán Attack thành một quyết định Drop. Vì vậy số Attack bị Drop bằng **TP** và số Benign bị Drop bằng **FP** của MLP. Đây là kết quả mô phỏng chính sách trên điểm test, dùng để trả lời **RQ3**. [Ma trận nhầm lẫn Ngày 6](../results/day6_full_scope_test_metrics.csv)

## 4. Thời gian ra quyết định

Mỗi chế độ làm nóng `decide()` với **1.000 điểm** đầu tiên rồi đo từng lời gọi bằng `perf_counter_ns()` trong lượt phát lại toàn bộ. Script lưu `decision_ns` theo luồng. Tính lại phân vị 95 từ hai log cho kết quả sau. [Script đo](../demo/replay_idps_full_scope.py) · [CSV tổng kết](../results/day7_full_scope_replay_summary.csv)

| Chế độ | Lượt đo | p95 quyết định (µs/luồng) |
| --- | ---: | ---: |
| IDS | 346.831 | 0,100 |
| IPS | 346.831 | 0,400 |

Phép đo bao quanh lời gọi `decide()` trên **điểm MLP đã tính sẵn**. Phép đo Ngày 6 bao quanh `predict_proba()` và dùng đơn vị mili giây. Hai phép đo phản ánh hai khâu khác nhau trong quy trình mô phỏng. [Độ trễ suy luận Ngày 6](Ngay_06_full_scope.md#4-độ-trễ-suy-luận-p50p95)

## 5. Lệnh PowerShell đã chạy

Chạy từ thư mục gốc `AI`. Lệnh thứ nhất xác nhận bốn ca kiểm thử. Lệnh thứ hai kiểm tra lại bốn ca, phát lại toàn bộ, đối chiếu ma trận nhầm lẫn và lưu ba tệp kết quả.

```powershell
Set-Location -LiteralPath 'D:\DAIHOC\2026_2027\NT240_Hethongtimkiem\AI'

python -B -X utf8 .\demo\replay_idps_full_scope.py --check-only
if ($LASTEXITCODE -ne 0) { throw 'Kiểm tra bốn ca IDS/IPS thất bại.' }

python -B -X utf8 -u .\demo\replay_idps_full_scope.py
if ($LASTEXITCODE -ne 0) { throw 'Phát lại IDS/IPS thất bại.' }
```

Lệnh kiểm thử trả `OK: 4 replay cases verified`. Lượt phát lại kết thúc với `OK: replay logs saved and IPS drop rates match Day 6`.

## 6. Tệp bàn giao

| Tệp | Nội dung |
| --- | --- |
| [replay_idps_full_scope.py](../demo/replay_idps_full_scope.py) | Kiểm thử biên, phát lại hai chế độ, đo p95 và đối chiếu kết quả với Ngày 6. |
| [day7_full_scope_ids_log.parquet](../results/day7_full_scope_ids_log.parquet) | 346.831 quyết định IDS, có trạng thái cảnh báo và hành động. |
| [day7_full_scope_ips_log.parquet](../results/day7_full_scope_ips_log.parquet) | 346.831 quyết định IPS, gồm các luồng Drop và cho qua. |
| [day7_full_scope_replay_summary.csv](../results/day7_full_scope_replay_summary.csv) | Hai dòng tổng hợp gồm số cảnh báo, số Drop, tỷ lệ Drop theo lớp và p95. |

Các chỉ số Ngày 7 mô tả chính sách IDS/IPS trên tập test chia theo nhóm của đợt tám tệp. Kết quả này là phần thực nghiệm cho RQ3 khi tổng hợp báo cáo. [Kế hoạch Ngày 8](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-8--rq4-giữ-riêng-friday-và-hoàn-thiện-ma-trận-khảo-sát)
