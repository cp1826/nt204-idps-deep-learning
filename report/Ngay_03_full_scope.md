# Ngày 3 · Ghép dữ liệu, chia tập và tiền xử lý IDPS

**Đồ án NT204 · Đợt thực nghiệm trên 8 tệp**

Đã ghép 8 tệp CIC-IDS2017 Cleaned V3, loại **566 luồng thuộc 270 nhóm mâu thuẫn Benign/Attack** và lưu **2.313.244 luồng** đã chia theo nhóm. Hai mô hình dùng chung 77 đặc trưng sau khi giới hạn giá trị. `StandardScaler` cho MLP được học từ **1.619.987 luồng train**. [Kế hoạch Ngày 3](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-3--làm-sạch-chia-tập-và-xây-dựng-pipeline-tiền-xử-lý) · [Báo cáo Ngày 2](Ngay_02_full_scope.md)

## 1. Ghép dữ liệu và xử lý nhóm mâu thuẫn

Ghép theo schema đã đối chiếu trên 8 tệp. Giữ `Fwd Header Length` ở `int64` khi ghép và tạo nhóm. Chuẩn hóa ba nhãn Web Attack theo ánh xạ Ngày 2, dùng `target = 0` cho Benign và `target = 1` cho Attack. Cặp `source_file` và `source_row` truy ngược về tệp và chỉ số dòng bắt đầu từ 0 trong Parquet nguồn. [Log phạm vi và ánh xạ nhãn](Ngay_02_pham_vi.txt)

Đối chiếu chính xác 77 giá trị đặc trưng trước khi giới hạn giá trị. Loại toàn bộ luồng trong nhóm có cùng vector nhưng chứa cả Benign và Attack. Các nhóm trùng cùng nhãn được giữ để gán chung một phân vùng. [Log kiểm tra trùng trên 8 tệp](Ngay_02_kiem_tra_trung.txt)

| Giai đoạn | Tổng số luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
| Tám tệp nguồn | 2.313.810 | 1.977.318 | 336.492 |
| Loại do mâu thuẫn nhãn | 566 | 296 | 270 |
| **Tập sạch trước khi chia** | **2.313.244** | **1.977.022** | **336.222** |

## 2. Chia tập theo nhóm trước khi học ngưỡng

Dùng DuckDB 2.0.1 tính `group_id` từ 77 đặc trưng trước khi giới hạn giá trị. Dùng `hash(group_id, 42) % 10000` với seed **42** để gán train nếu chỉ số dưới `7000`, validation nếu chỉ số từ `7000` đến `8499`, và test từ `8500` trở lên.

| Tập | Tổng luồng | Tỷ lệ trên tập sạch | Benign | Attack |
| --- | ---: | ---: | ---: | ---: |
| Train | 1.619.987 | 70,03% | 1.385.166 | 234.821 |
| Validation | 346.412 | 14,98% | 295.706 | 50.706 |
| Test | 346.845 | 14,99% | 296.150 | 50.695 |
| **Tổng** | **2.313.244** | **100%** | **1.977.022** | **336.222** |

| Nhãn | Train | Validation | Test |
| --- | ---: | ---: | ---: |
| `Benign` | 1.385.166 | 295.706 | 296.150 |
| `Bot` | 988 | 206 | 218 |
| `DDoS` | 89.207 | 19.267 | 19.537 |
| `DoS GoldenEye` | 7.157 | 1.593 | 1.536 |
| `DoS Hulk` | 120.812 | 26.009 | 25.891 |
| `DoS Slowhttptest` | 3.700 | 745 | 783 |
| `DoS slowloris` | 3.772 | 821 | 790 |
| `FTP-Patator` | 4.171 | 919 | 841 |
| `Heartbleed` | **7** | **2** | **2** |
| `Infiltration` | **31** | **3** | **2** |
| `PortScan` | 1.278 | 287 | 285 |
| `SSH-Patator` | 2.252 | 493 | 474 |
| `Web Attack - Brute Force` | 988 | 251 | 231 |
| `Web Attack - Sql Injection` | **15** | **3** | **3** |
| `Web Attack - XSS` | 443 | 107 | 102 |

Ba nhãn hiếm đều có mặt trong cả ba tập. Kết quả recall trên test của `Heartbleed`, `Infiltration` và `Web Attack - Sql Injection` sẽ dùng mẫu số lần lượt là **2**, **2** và **3**, nên chỉ mang tính minh họa.

## 3. Kết quả trước và sau khi giới hạn giá trị

Với ba cột độ dài, tính cận trên bằng `quantile_disc(..., 0.999)` trên các giá trị không âm của **train**. Dùng cùng cận dưới `0` và cận trên đã học cho cả ba tập. Với `Flow Duration`, đưa giá trị âm về `0`. Bảng dưới đây tính trên **2.313.244 luồng** sau khi xử lý mâu thuẫn nhãn.

| Đặc trưng | Min / max trước | Min / max sau | Dưới cận | Trên cận | Luồng thay đổi |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Fwd Header Length` | −32.212.234.632 / 4.644.908 | 0 / 8.480 | 35 | 2.304 | 2.339 |
| `Bwd Header Length` | −1.073.741.320 / 5.838.440 | 0 / 12.456 | 22 | 2.333 | 2.355 |
| `Fwd Seg Size Min` | −536.870.661 / 138 | 0 / 44 | 35 | 358 | 393 |
| `Flow Duration` | −13 / 119.999.998 | 0 / 119.999.998 | 88 | — | 88 |

Có **3.087 luồng riêng biệt** thay đổi ở ít nhất một trong bốn đặc trưng. Tổng số luồng sau biến đổi vẫn là **2.313.244**. Đã đối chiếu từng dòng trong Parquet đầu ra với dòng nguồn cho bốn đặc trưng và xác nhận tất cả giá trị khớp quy tắc. CSV ghi min, max, số dòng dưới cận, trên cận và số dòng thay đổi theo từng tập, tệp nguồn, nhãn và đặc trưng. [Bảng đối chiếu trước/sau](Ngay_03_full_scope_clipping.csv)

Riêng `Fwd Header Length`, độ lệch chuẩn tính trên train giảm từ khoảng **27.287.402,92** xuống **430,75** sau giới hạn. Các giá trị âm cực đoan là bất thường quan sát được trong bản Cleaned V3 của đồ án. Ngưỡng phân vị là quy tắc tiền xử lý và có thể giới hạn cả một số luồng có giá trị lớn hợp lệ. Các vấn đề về trích xuất đặc trưng của CICIDS2017 đã được mô tả trong nghiên cứu của Engelen và cộng sự. [Tài liệu phân tích CICIDS2017](https://intrusion-detection.distrinet-research.be/WTMC2021/extended_doc.html)

## 4. Kiểm tra tệp chia và bộ tiền xử lý

Tải lại Parquet và bộ tiền xử lý để kiểm tra. Có **0 định danh nguồn trùng**, **0 nhãn hoặc mã đích sai quy tắc**, **0 `group_id` xuất hiện ở nhiều tập** và **0 vector đặc trưng cùng giá trị lưu trong Parquet xuất hiện ở nhiều tập sau khi giới hạn**.

Dùng `StandardScaler.partial_fit()` theo lô tối đa 65.536 dòng trên **1.619.987 luồng train đã giới hạn giá trị**. Đã tải lại Joblib và biến đổi thử 256 dòng từ mỗi tập. Cả ba lô đều có kích thước `256 × 77` và toàn bộ giá trị hữu hạn.

**Kiểm tra bổ sung ở độ chính xác `float32`.** Khi ép cả 77 cột sang `float32` theo cách các script huấn luyện cũ đọc dữ liệu, xuất hiện **15.276 vector giống hệt nhau ở nhiều tập**, trong đó **15 vector** có cả hai giá trị `target`. Có **6.937 vector** xuất hiện ở cả train và test, tính cả các vector có mặt trong cả ba tập. Đây là kiểm tra riêng của biểu diễn đầu vào mô hình. Dataset Ngày 3 giữ nguyên cách chia đã chốt theo vector gốc. Giao thức Ngày 4 cần xử lý giao nhau ở biểu diễn dùng để huấn luyện trước khi dùng các tập này để đo hiệu năng.

## 5. Tệp bàn giao và cách tái lập

| Tệp | Vai trò |
| --- | --- |
| `data/cicids2017_full_scope_split.parquet` | 77 đặc trưng đã xử lý và các cột nhãn, nguồn, nhóm, phân vùng. |
| `data/mlp_preprocessing_full_scope.joblib` | Danh sách đặc trưng, `StandardScaler`, các cận đã chốt, seed và số luồng từng tập. |
| [Ngay_03_full_scope_clipping.csv](Ngay_03_full_scope_clipping.csv) | Bảng trước/sau theo tập, tệp, nhãn và đặc trưng. |
| [prepare_full_scope.py](../experiment/prepare_full_scope.py) | Ghép dữ liệu, xử lý nhóm mâu thuẫn, chia tập, giới hạn giá trị, lưu kết quả và kiểm tra tải lại. |

Môi trường chạy dùng Python 3.14.8, DuckDB 2.0.1, PyArrow 26.0.1, NumPy 2.5.4, scikit-learn 1.9.1 và Joblib 1.6.0. Chạy từ thư mục gốc của repo để tạo lại các tệp.

```powershell
python -X utf8 -u .\experiment\prepare_full_scope.py
```
