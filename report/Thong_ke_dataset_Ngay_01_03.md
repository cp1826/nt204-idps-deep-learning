# Thống kê dữ liệu đầu vào IDPS sau Ngày 1–3

Mỗi mẫu là **một bản ghi luồng mạng**. Tám tệp CIC-IDS2017 Cleaned V3 có **2.313.810 mẫu nguồn**. Sau khi loại **566 mẫu mâu thuẫn ở dữ liệu nguồn** và **23.249 mẫu qua kiểm tra đầu vào mô hình**, còn **2.289.995 mẫu** trong Parquet đã chia. Toàn bộ **15 nhãn**, gồm Benign và 14 nhãn Attack, vẫn có mặt. [Kiểm kê Ngày 1](Ngay_01_full_scope.md) · [Kiểm tra Ngày 2](Ngay_02_full_scope.md) · [Kết quả Ngày 3](Ngay_03_full_scope.md)

## 1. Thống kê theo tệp nguồn

Tên tệp trong bảng bỏ hậu tố `-no-metadata.parquet`. Hai cột Benign và Attack tính trên dữ liệu nguồn. Cột Giữ lại tính số mẫu thực tế trong Parquet Ngày 3.

| Tệp nguồn | Tổng nguồn | Benign nguồn | Attack nguồn | Loại ở dữ liệu nguồn | Loại ở đầu vào mô hình | Giữ lại |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Benign-Monday` | 458.831 | 458.831 | 0 | 5 | 7.747 | 451.079 |
| `Botnet-Friday` | 176.038 | 174.601 | 1.437 | 37 | 2.222 | 173.779 |
| `Bruteforce-Tuesday` | 389.714 | 380.564 | 9.150 | 31 | 2.357 | 387.326 |
| `DDoS-Friday` | 221.264 | 93.250 | 128.014 | 9 | 887 | 220.368 |
| `DoS-Wednesday` | 584.991 | 391.235 | 193.756 | 189 | 3.953 | 580.849 |
| `Infiltration-Thursday` | 207.630 | 207.594 | 36 | 163 | 2.394 | 205.073 |
| `Portscan-Friday` | 119.522 | 117.566 | 1.956 | 120 | 1.651 | 117.751 |
| `WebAttacks-Thursday` | 155.820 | 153.677 | 2.143 | 12 | 2.038 | 153.770 |
| **Tổng** | **2.313.810** | **1.977.318** | **336.492** | **566** | **23.249** | **2.289.995** |

## 2. Thống kê toàn bộ 15 nhãn theo nhóm lưu lượng

`target = 0` cho Benign và `target = 1` cho mọi nhãn tấn công. Tên ba nhãn Web Attack trong bảng là tên sau chuẩn hóa. Nhóm lưu lượng là cách trình bày các nhãn có liên hệ trong báo cáo. [Log phạm vi và chuẩn hóa nhãn](Ngay_02_pham_vi.txt)

| Nhóm lưu lượng | Nhãn | Tệp nguồn | Mẫu nguồn | Mẫu loại | Mẫu giữ | Train | Validation | Test |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hợp lệ | `Benign` | Cả 8 tệp | 1.977.318 | 23.459 | 1.953.859 | 1.364.215 | 293.500 | 296.144 |
| Botnet | `Bot` | `Botnet-Friday` | 1.437 | 40 | 1.397 | 977 | 205 | 215 |
| DDoS | `DDoS` | `DDoS-Friday` | 128.014 | 3 | 128.011 | 89.207 | 19.267 | 19.537 |
| DoS | `DoS GoldenEye` | `DoS-Wednesday` | 10.286 | 6 | 10.280 | 7.151 | 1.593 | 1.536 |
| DoS | `DoS Hulk` | `DoS-Wednesday` | 172.846 | 186 | 172.660 | 120.767 | 26.007 | 25.886 |
| DoS | `DoS Slowhttptest` | `DoS-Wednesday` | 5.228 | 1 | 5.227 | 3.699 | 745 | 783 |
| DoS | `DoS slowloris` | `DoS-Wednesday` | 5.385 | 13 | 5.372 | 3.762 | 820 | 790 |
| Brute force FTP/SSH | `FTP-Patator` | `Bruteforce-Tuesday` | 5.931 | 0 | 5.931 | 4.171 | 919 | 841 |
| Brute force FTP/SSH | `SSH-Patator` | `Bruteforce-Tuesday` | 3.219 | 0 | 3.219 | 2.252 | 493 | 474 |
| Heartbleed | `Heartbleed` | `DoS-Wednesday` | 11 | 0 | 11 | 7 | 2 | 2 |
| Xâm nhập | `Infiltration` | `Infiltration-Thursday` | 36 | 0 | 36 | 31 | 3 | 2 |
| Quét cổng | `PortScan` | `Portscan-Friday` | 1.956 | 107 | 1.849 | 1.278 | 286 | 285 |
| Tấn công web | `Web Attack - Brute Force` | `WebAttacks-Thursday` | 1.470 | 0 | 1.470 | 988 | 251 | 231 |
| Tấn công web | `Web Attack - Sql Injection` | `WebAttacks-Thursday` | 21 | 0 | 21 | 15 | 3 | 3 |
| Tấn công web | `Web Attack - XSS` | `WebAttacks-Thursday` | 652 | 0 | 652 | 443 | 107 | 102 |
| **Tổng Attack** | **14 nhãn** | | **336.492** | **356** | **336.136** | **234.748** | **50.701** | **50.687** |
| **Tổng toàn bộ** | **15 nhãn** | | **2.313.810** | **23.815** | **2.289.995** | **1.598.963** | **344.201** | **346.831** |

- **Benign** cung cấp mẫu lớp 0 khi huấn luyện, mẫu số để tính tỷ lệ báo nhầm của IDS và tỷ lệ chặn nhầm của IPS.
- **Mười bốn nhãn Attack** cùng đóng góp mẫu lớp 1 cho bài toán nhị phân. Giữ nhãn chi tiết để tính recall riêng, qua đó biết mô hình bỏ sót nhiều ở loại lưu lượng nào.
- **`Heartbleed`, `Infiltration` và `Web Attack - Sql Injection`** có lần lượt **2, 2 và 3 mẫu test** trong phân vùng Ngày 3. Khi báo cáo recall, ghi số mẫu phát hiện trên tổng số mẫu của nhãn và chú thích cỡ mẫu nhỏ.
- **`Bot`, `DDoS` và `PortScan`** là ba nhãn Attack của phép thử RQ4 dự kiến giữ riêng `Botnet-Friday`, `DDoS-Friday` và `Portscan-Friday`. Ba tệp này có **516.824 mẫu nguồn** tính cả Benign. RQ4 sẽ dùng giao thức giữ riêng Friday để đo khả năng tổng quát hóa sang ngày thu thập khác. [Giao thức RQ4](Ngay_02_full_scope.md#6-giao-thức-thực-nghiệm-đã-chốt)

## 3. Mục đích sử dụng theo phân vùng

| Tập | Tổng mẫu | Benign | Attack | Vai trò theo giao thức |
| --- | ---: | ---: | ---: | --- |
| Train | 1.598.963 | 1.364.215 | 234.748 | Học cận tiền xử lý, fit `StandardScaler` cho MLP và huấn luyện MLP, Random Forest. |
| Validation | 344.201 | 293.500 | 50.701 | Theo dõi huấn luyện, chọn ngưỡng Max F1 và ngưỡng tối đa hóa recall với FPR ≤ 1%. |
| Test | 346.831 | 296.144 | 50.687 | So sánh hai mô hình bằng ngưỡng đã khóa, đo recall theo nhãn và phát lại điểm MLP để mô phỏng IDS/IPS. |
| **Tổng** | **2.289.995** | **1.953.859** | **336.136** | Phân vùng cuối đã lưu ở Ngày 3. |

`group_id` đại diện cho nhóm có cùng 77 đặc trưng trước khi giới hạn giá trị. Sau khi gán nhóm vào một phân vùng, Ngày 3 còn lọc các nhóm trùng ở đầu vào mô hình theo thứ tự ưu tiên test → validation → train. Phân vùng cuối có **0 vector trùng giữa các tập** ở cả đầu vào `float32` của Random Forest và đầu vào sau chuẩn hóa của MLP. [Kiểm tra phân vùng và độ chính xác đầu vào](Ngay_03_full_scope.md#4-kiểm-tra-tệp-chia-và-bộ-tiền-xử-lý)

## 4. Mô hình nhận những trường nào trong mỗi mẫu

| Trường | Dùng để làm gì |
| --- | --- |
| **77 đặc trưng số** | Đầu vào của MLP và Random Forest. Ví dụ gồm thời lượng, số gói, số byte, tốc độ, khoảng cách thời gian giữa các gói, độ dài header và cờ TCP. Các đặc trưng đã giới hạn giá trị được dùng chung. MLP áp dụng thêm `StandardScaler` đã học từ train. |
| `target` | Nhãn đích nhị phân dùng trong huấn luyện và đánh giá. |
| `Label` | Nhãn chi tiết phục vụ thống kê, phân tích lỗi và tính recall theo từng loại tấn công. |
| `source_file`, `source_row` | Định danh bản ghi nguồn để đối chiếu tệp, nhãn và thay đổi trước/sau. |
| `group_id`, `split` | Kiểm tra nhất quán theo nhóm và chọn đúng phân vùng ở từng bước thực nghiệm. |

Nguồn cho các bảng là tám Parquet trong `data/` và tệp chia `data/cicids2017_full_scope_split.parquet`. Số mẫu loại được tính bằng chênh lệch giữa số mẫu nguồn và số mẫu giữ lại, theo từng tệp hoặc nhãn. [Đối chiếu trước/sau tiền xử lý](Ngay_03_full_scope_clipping.csv)
