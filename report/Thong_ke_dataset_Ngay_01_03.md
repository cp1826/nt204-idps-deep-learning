# Thống kê dữ liệu đầu vào IDPS sau Ngày 1–3

Mỗi mẫu là **một bản ghi luồng mạng**. Tám tệp CIC-IDS2017 Cleaned V3 có **2.313.810 mẫu nguồn**. Sau khi loại **566 mẫu thuộc 270 nhóm trùng đặc trưng nhưng mâu thuẫn Benign/Attack**, còn **2.313.244 mẫu** trong Parquet đã chia. Toàn bộ **15 nhãn**, gồm Benign và 14 nhãn Attack, vẫn có mặt. [Kiểm kê Ngày 1](Ngay_01_full_scope.md) · [Kiểm tra Ngày 2](Ngay_02_full_scope.md) · [Kết quả Ngày 3](Ngay_03_full_scope.md)

## 1. Thống kê theo tệp nguồn

Tên tệp trong bảng bỏ hậu tố `-no-metadata.parquet`. Hai cột Benign và Attack tính trên dữ liệu nguồn. Cột Giữ lại tính số mẫu thực tế trong Parquet Ngày 3.

| Tệp nguồn | Tổng nguồn | Benign nguồn | Attack nguồn | Loại do mâu thuẫn | Giữ lại |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Benign-Monday` | 458.831 | 458.831 | 0 | 5 | 458.826 |
| `Botnet-Friday` | 176.038 | 174.601 | 1.437 | 37 | 176.001 |
| `Bruteforce-Tuesday` | 389.714 | 380.564 | 9.150 | 31 | 389.683 |
| `DDoS-Friday` | 221.264 | 93.250 | 128.014 | 9 | 221.255 |
| `DoS-Wednesday` | 584.991 | 391.235 | 193.756 | 189 | 584.802 |
| `Infiltration-Thursday` | 207.630 | 207.594 | 36 | 163 | 207.467 |
| `Portscan-Friday` | 119.522 | 117.566 | 1.956 | 120 | 119.402 |
| `WebAttacks-Thursday` | 155.820 | 153.677 | 2.143 | 12 | 155.808 |
| **Tổng** | **2.313.810** | **1.977.318** | **336.492** | **566** | **2.313.244** |

## 2. Thống kê toàn bộ 15 nhãn theo nhóm lưu lượng

`target = 0` cho Benign và `target = 1` cho mọi nhãn tấn công. Tên ba nhãn Web Attack trong bảng là tên sau chuẩn hóa. Nhóm lưu lượng là cách trình bày các nhãn có liên hệ trong báo cáo. [Log phạm vi và chuẩn hóa nhãn](Ngay_02_pham_vi.txt)

| Nhóm lưu lượng | Nhãn | Tệp nguồn | Mẫu nguồn | Mẫu loại | Mẫu giữ | Train | Validation | Test |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hợp lệ | `Benign` | Cả 8 tệp | 1.977.318 | 296 | 1.977.022 | 1.385.166 | 295.706 | 296.150 |
| Botnet | `Bot` | `Botnet-Friday` | 1.437 | 25 | 1.412 | 988 | 206 | 218 |
| DDoS | `DDoS` | `DDoS-Friday` | 128.014 | 3 | 128.011 | 89.207 | 19.267 | 19.537 |
| DoS | `DoS GoldenEye` | `DoS-Wednesday` | 10.286 | 0 | 10.286 | 7.157 | 1.593 | 1.536 |
| DoS | `DoS Hulk` | `DoS-Wednesday` | 172.846 | 134 | 172.712 | 120.812 | 26.009 | 25.891 |
| DoS | `DoS Slowhttptest` | `DoS-Wednesday` | 5.228 | 0 | 5.228 | 3.700 | 745 | 783 |
| DoS | `DoS slowloris` | `DoS-Wednesday` | 5.385 | 2 | 5.383 | 3.772 | 821 | 790 |
| Brute force FTP/SSH | `FTP-Patator` | `Bruteforce-Tuesday` | 5.931 | 0 | 5.931 | 4.171 | 919 | 841 |
| Brute force FTP/SSH | `SSH-Patator` | `Bruteforce-Tuesday` | 3.219 | 0 | 3.219 | 2.252 | 493 | 474 |
| Heartbleed | `Heartbleed` | `DoS-Wednesday` | 11 | 0 | 11 | 7 | 2 | 2 |
| Xâm nhập | `Infiltration` | `Infiltration-Thursday` | 36 | 0 | 36 | 31 | 3 | 2 |
| Quét cổng | `PortScan` | `Portscan-Friday` | 1.956 | 106 | 1.850 | 1.278 | 287 | 285 |
| Tấn công web | `Web Attack - Brute Force` | `WebAttacks-Thursday` | 1.470 | 0 | 1.470 | 988 | 251 | 231 |
| Tấn công web | `Web Attack - Sql Injection` | `WebAttacks-Thursday` | 21 | 0 | 21 | 15 | 3 | 3 |
| Tấn công web | `Web Attack - XSS` | `WebAttacks-Thursday` | 652 | 0 | 652 | 443 | 107 | 102 |
| **Tổng Attack** | **14 nhãn** | | **336.492** | **270** | **336.222** | **234.821** | **50.706** | **50.695** |
| **Tổng toàn bộ** | **15 nhãn** | | **2.313.810** | **566** | **2.313.244** | **1.619.987** | **346.412** | **346.845** |

- **Benign** cung cấp mẫu lớp 0 khi huấn luyện, mẫu số để tính tỷ lệ báo nhầm của IDS và tỷ lệ chặn nhầm của IPS.
- **Mười bốn nhãn Attack** cùng đóng góp mẫu lớp 1 cho bài toán nhị phân. Giữ nhãn chi tiết để tính recall riêng, qua đó biết mô hình bỏ sót nhiều ở loại lưu lượng nào.
- **`Heartbleed`, `Infiltration` và `Web Attack - Sql Injection`** có lần lượt **2, 2 và 3 mẫu test** trong phân vùng Ngày 3. Khi báo cáo recall, ghi số mẫu phát hiện trên tổng số mẫu của nhãn và chú thích cỡ mẫu nhỏ.
- **`Bot`, `DDoS` và `PortScan`** là ba nhãn Attack của phép thử RQ4 dự kiến giữ riêng `Botnet-Friday`, `DDoS-Friday` và `Portscan-Friday`. Ba tệp này có **516.824 mẫu nguồn** tính cả Benign. RQ4 sẽ dùng giao thức giữ riêng Friday để đo khả năng tổng quát hóa sang ngày thu thập khác. [Giao thức RQ4](Ngay_02_full_scope.md#6-giao-thức-thực-nghiệm-đã-chốt)

## 3. Mục đích sử dụng theo phân vùng

| Tập | Tổng mẫu | Benign | Attack | Vai trò theo giao thức |
| --- | ---: | ---: | ---: | --- |
| Train | 1.619.987 | 1.385.166 | 234.821 | Học cận tiền xử lý, fit `StandardScaler` cho MLP và huấn luyện MLP, Random Forest. |
| Validation | 346.412 | 295.706 | 50.706 | Theo dõi huấn luyện, chọn ngưỡng Max F1 và ngưỡng tối đa hóa recall với FPR ≤ 1%. |
| Test | 346.845 | 296.150 | 50.695 | So sánh hai mô hình bằng ngưỡng đã khóa, đo recall theo nhãn và phát lại điểm MLP để mô phỏng IDS/IPS. |
| **Tổng** | **2.313.244** | **1.977.022** | **336.222** | Phân vùng theo nhóm đã lưu ở Ngày 3. |

`group_id` đại diện cho nhóm có cùng 77 đặc trưng trước khi giới hạn giá trị. Nhóm được gán chung một phân vùng, phục vụ kiểm soát trùng giữa train, validation và test. Điều này khác với nhóm lưu lượng dùng để đọc bảng nhãn. Phân vùng trên là kết quả Ngày 3. Trước khi huấn luyện, cần xử lý **15.276 vector** xuất hiện ở nhiều tập khi ép sang `float32` theo cách đọc dữ liệu của script cũ. [Kiểm tra phân vùng và độ chính xác đầu vào](Ngay_03_full_scope.md#4-kiểm-tra-tệp-chia-và-bộ-tiền-xử-lý)

## 4. Mô hình nhận những trường nào trong mỗi mẫu

| Trường | Dùng để làm gì |
| --- | --- |
| **77 đặc trưng số** | Đầu vào của MLP và Random Forest. Ví dụ gồm thời lượng, số gói, số byte, tốc độ, khoảng cách thời gian giữa các gói, độ dài header và cờ TCP. Các đặc trưng đã giới hạn giá trị được dùng chung. MLP áp dụng thêm `StandardScaler` đã học từ train. |
| `target` | Nhãn đích nhị phân dùng trong huấn luyện và đánh giá. |
| `Label` | Nhãn chi tiết phục vụ thống kê, phân tích lỗi và tính recall theo từng loại tấn công. |
| `source_file`, `source_row` | Định danh bản ghi nguồn để đối chiếu tệp, nhãn và thay đổi trước/sau. |
| `group_id`, `split` | Kiểm tra nhất quán theo nhóm và chọn đúng phân vùng ở từng bước thực nghiệm. |

Nguồn cho các bảng là tám Parquet trong `data/` và tệp chia `data/cicids2017_full_scope_split.parquet`. Số mẫu loại được tính bằng chênh lệch giữa số mẫu nguồn và số mẫu giữ lại, theo từng tệp hoặc nhãn. [Đối chiếu trước/sau tiền xử lý](Ngay_03_full_scope_clipping.csv)
