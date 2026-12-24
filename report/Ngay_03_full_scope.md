# Ngày 3 · Ghép dữ liệu, chia tập và tiền xử lý IDPS

**Đồ án NT204 · Đợt thực nghiệm trên 8 tệp**

Đã ghép 8 tệp CIC-IDS2017 Cleaned V3, loại **566 luồng mâu thuẫn ở dữ liệu nguồn** và **23.249 luồng ở bước kiểm tra đầu vào mô hình**. Parquet cuối có **2.289.995 luồng**, đủ 14 nhãn Attack. `StandardScaler` cho MLP được học từ **1.598.963 luồng train**. [Kế hoạch Ngày 3](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-3--làm-sạch-chia-tập-và-xây-dựng-pipeline-tiền-xử-lý) · [Báo cáo Ngày 2](Ngay_02_full_scope.md)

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

| Tập | Sau chia theo nhóm | Loại ở bước đầu vào | Tổng cuối | Tỷ lệ cuối | Benign | Attack |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Train | 1.619.987 | 21.024 | 1.598.963 | 69,82% | 1.364.215 | 234.748 |
| Validation | 346.412 | 2.211 | 344.201 | 15,03% | 293.500 | 50.701 |
| Test | 346.845 | 14 | 346.831 | 15,15% | 296.144 | 50.687 |
| **Tổng** | **2.313.244** | **23.249** | **2.289.995** | **100%** | **1.953.859** | **336.136** |

| Nhãn | Train | Validation | Test |
| --- | ---: | ---: | ---: |
| `Benign` | 1.364.215 | 293.500 | 296.144 |
| `Bot` | 977 | 205 | 215 |
| `DDoS` | 89.207 | 19.267 | 19.537 |
| `DoS GoldenEye` | 7.151 | 1.593 | 1.536 |
| `DoS Hulk` | 120.767 | 26.007 | 25.886 |
| `DoS Slowhttptest` | 3.699 | 745 | 783 |
| `DoS slowloris` | 3.762 | 820 | 790 |
| `FTP-Patator` | 4.171 | 919 | 841 |
| `Heartbleed` | **7** | **2** | **2** |
| `Infiltration` | **31** | **3** | **2** |
| `PortScan` | 1.278 | 286 | 285 |
| `SSH-Patator` | 2.252 | 493 | 474 |
| `Web Attack - Brute Force` | 988 | 251 | 231 |
| `Web Attack - Sql Injection` | **15** | **3** | **3** |
| `Web Attack - XSS` | 443 | 107 | 102 |

Ba nhãn hiếm đều có mặt trong cả ba tập. Kết quả recall trên test của `Heartbleed`, `Infiltration` và `Web Attack - Sql Injection` sẽ dùng mẫu số lần lượt là **2**, **2** và **3**, nên chỉ mang tính minh họa.

## 3. Kết quả trước và sau khi giới hạn giá trị

Winsorize ba cột độ dài với cận trên `quantile_disc(..., 0.999)` học từ các giá trị không âm của **train**. Sau mỗi lượt lọc vector trùng, tính lại cận từ các dòng nguồn của train còn lại. Dùng cùng cận dưới `0` và cận trên đã học cho cả ba tập. Với `Flow Duration`, đưa giá trị âm về `0`. Bảng dưới đây tính trên **2.289.995 luồng** cuối cùng.

| Đặc trưng | Min / max trước | Min / max sau | Dưới cận | Trên cận | Luồng thay đổi |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Fwd Header Length` | −32.212.234.632 / 4.644.908 | 0 / 8.544 | 35 | 2.283 | 2.318 |
| `Bwd Header Length` | −1.073.741.320 / 5.838.440 | 0 / 12.632 | 22 | 2.302 | 2.324 |
| `Fwd Seg Size Min` | −536.870.661 / 138 | 0 / 44 | 35 | 358 | 393 |
| `Flow Duration` | −13 / 119.999.998 | 0 / 119.999.998 | 88 | — | 88 |

Có **3.054 luồng riêng biệt** thay đổi ở ít nhất một trong bốn đặc trưng. Đối chiếu từng dòng trong Parquet đầu ra với dòng nguồn cho bốn đặc trưng cho thấy tất cả giá trị khớp quy tắc. CSV ghi min, max, số dòng dưới cận, trên cận và số dòng thay đổi theo từng tập, tệp nguồn, nhãn và đặc trưng. [Bảng đối chiếu trước/sau](Ngay_03_full_scope_clipping.csv)

Riêng `Fwd Header Length`, độ lệch chuẩn trên train cuối giảm từ khoảng **27.466.211,22** xuống **434,56** sau giới hạn. Các giá trị âm cực đoan là bất thường quan sát được trong bản Cleaned V3 của đồ án. Ngưỡng phân vị có thể giới hạn cả một số luồng có giá trị lớn hợp lệ. [Tài liệu phân tích CICIDS2017](https://intrusion-detection.distrinet-research.be/WTMC2021/extended_doc.html)

## 4. Kiểm tra tệp chia và bộ tiền xử lý

Tải lại Parquet và bộ tiền xử lý để kiểm tra. Có **0 định danh nguồn trùng**, **0 nhãn hoặc mã đích sai quy tắc**, **0 `group_id` xuất hiện ở nhiều tập** và **0 vector đặc trưng cùng giá trị lưu trong Parquet xuất hiện ở nhiều tập sau khi giới hạn**.

Kiểm tra cả 77 giá trị của đầu vào `float32` sau clip cho Random Forest và sau chuẩn hóa cho MLP. Loại toàn bộ nhóm có cả Benign và Attack. Với nhóm còn lại xuất hiện ở nhiều tập, ưu tiên **test → validation → train**. Lượt đầu của Random Forest tìm được **15.276 vector giao nhau** và **39 nhóm mâu thuẫn** tính trên toàn bộ dữ liệu. Các lượt sau chuẩn hóa MLP phát hiện thêm lần lượt **194**, **9** và **7** vector giao nhau, với tổng cộng **303 luồng** bị loại ở bước này.

| Đầu vào cuối | Vector trùng giữa các tập | Vector có cả Benign và Attack |
| --- | ---: | ---: |
| Random Forest sau clip và ép `float32` | 0 | 0 |
| MLP sau `StandardScaler` trên `float32` | 0 | 0 |

Dùng `StandardScaler.partial_fit()` theo lô tối đa 65.536 dòng trên **1.598.963 luồng train đã giới hạn giá trị và ép `float32`**. Tải lại Joblib và thử 256 dòng từ mỗi tập. Cả ba lô có kích thước `256 × 77` và toàn bộ giá trị hữu hạn.

## 5. Tệp bàn giao và cách tái lập

| Tệp | Vai trò |
| --- | --- |
| `data/cicids2017_full_scope_split.parquet` | 77 đặc trưng đã xử lý và các cột nhãn, nguồn, nhóm, phân vùng. |
| `data/mlp_preprocessing_full_scope.joblib` | Danh sách đặc trưng, `StandardScaler`, cận clip, seed, số luồng từng tập và kết quả từng lượt lọc. |
| [Ngay_03_full_scope_clipping.csv](Ngay_03_full_scope_clipping.csv) | Bảng trước/sau theo tập, tệp, nhãn và đặc trưng. |
| [prepare_full_scope.py](../experiment/prepare_full_scope.py) | Ghép dữ liệu, chia tập, clip, lọc trùng ở hai đầu vào mô hình và xác nhận kết quả. |

Môi trường chạy dùng Python 3.14.8, DuckDB 2.0.1, PyArrow 26.0.1, NumPy 2.5.4, scikit-learn 1.9.1 và Joblib 1.6.0. Chạy từ thư mục gốc của repo để tạo lại các tệp.

```powershell
python -X utf8 -u .\experiment\prepare_full_scope.py
```
