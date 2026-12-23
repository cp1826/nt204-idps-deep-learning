# Ngày 2 · Chốt dữ liệu và giao thức thực nghiệm IDPS

**Đồ án NT204 · Đợt thực nghiệm trên 8 tệp**

Đã đối chiếu số luồng và phân bố nhãn của cả 8 tệp CIC-IDS2017 Cleaned V3 với kế hoạch và kết quả Ngày 1. Phạm vi đầu vào gồm **2.313.810 luồng** với 14 nhãn Attack và một nhãn Benign. Đã kiểm tra kiểu cột, giá trị không hữu hạn và một số giá trị bất thường trên toàn bộ phạm vi, đồng thời xác nhận quy tắc chuẩn hóa ba nhãn Web Attack. [Kế hoạch 10 ngày](../Ke_hoach_10_ngay_NT204_IDPS.md) · [Báo cáo Ngày 1](Ngay_01_full_scope.md)

## 1. Đối chiếu đủ 8 tệp nguồn

Dùng DuckDB đếm trực tiếp theo tên tệp và giá trị `Label` trong `data/*-no-metadata.parquet`. Cả **22 cặp tệp–nhãn** khớp với bảng kiểm kê Ngày 1. Tên tệp trong bảng được rút gọn bằng cách bỏ hậu tố `-no-metadata.parquet`. [Bảng đếm theo nhãn ở Ngày 1](Ngay_01_full_scope.md#4-kiểm-kê-tám-tệp-cic-ids2017-cleaned-v3) · [Log kiểm kê 8 tệp](Ngay_02_kiem_ke.txt)

| Tệp | Tổng luồng | Benign | Attack |
| --- | ---: | ---: | ---: |
| `Benign-Monday` | 458.831 | 458.831 | 0 |
| `Botnet-Friday` | 176.038 | 174.601 | 1.437 |
| `Bruteforce-Tuesday` | 389.714 | 380.564 | 9.150 |
| `DDoS-Friday` | 221.264 | 93.250 | 128.014 |
| `DoS-Wednesday` | 584.991 | 391.235 | 193.756 |
| `Infiltration-Thursday` | 207.630 | 207.594 | 36 |
| `Portscan-Friday` | 119.522 | 117.566 | 1.956 |
| `WebAttacks-Thursday` | 155.820 | 153.677 | 2.143 |
| **Tổng** | **2.313.810** | **1.977.318** | **336.492** |

Attack chiếm **14,54%** dữ liệu nguồn. Đợt trước dùng **1.265.075 luồng** thuộc Benign, DoS và DDoS trong ba tệp trước khi xử lý trùng. Đợt này đưa cả tám tệp và toàn bộ 15 nhãn vào phạm vi kiểm tra và làm sạch. Mã hóa `target = 0` cho Benign và `target = 1` cho Attack, đồng thời giữ nhãn theo loại để tính recall. [Phạm vi thực nghiệm trước](archive/Ngay_02.md#2-chọn-luồng-cho-thực-nghiệm)

`Heartbleed` (11 luồng), `Infiltration` (36 luồng) và `Web Attack - Sql Injection` (21 luồng) đều thuộc phạm vi. Trong bảng recall, ghi số luồng phát hiện trên tổng số luồng của nhãn trong tập đang chấm và chú thích cỡ mẫu nhỏ. Với nhãn vắng mặt, ghi `N/A (0 mẫu)`.

## 2. Chuẩn hóa nhãn Web Attack

Ba giá trị `Label` trong `WebAttacks-Thursday` chứa ký tự thay thế `U+FFFD`, hiển thị là `�`. Khi nạp dữ liệu, nhận diện nhãn bằng tiền tố `Web Attack` và một trong ba hậu tố đã xác nhận. Bảng dưới đây ghi kết quả chạy thử ánh xạ trên dữ liệu đọc từ Parquet.

| Giá trị đọc được qua `ascii()` | Nhãn chuẩn | Trước ánh xạ | Sau ánh xạ |
| --- | --- | ---: | ---: |
| `'Web Attack \ufffd Brute Force'` | `Web Attack - Brute Force` | 1.470 | 1.470 |
| `'Web Attack \ufffd Sql Injection'` | `Web Attack - Sql Injection` | 21 | 21 |
| `'Web Attack \ufffd XSS'` | `Web Attack - XSS` | 652 | 652 |
| **Tổng Attack** | | **2.143** | **2.143** |

Trước và sau ánh xạ, tệp có **153.677 Benign** và tổng cộng **155.820 luồng**. Quy tắc được kiểm tra trong bộ nhớ và sẽ áp dụng khi ghép dữ liệu ở Ngày 3. Tệp nguồn vẫn lưu giá trị nhãn gốc. [Log phạm vi và ánh xạ nhãn](Ngay_02_pham_vi.txt)

## 3. Kiểm tra cấu trúc và kiểu cột

Đọc cấu trúc Parquet của từng tệp bằng PyArrow, lấy `Benign-Monday` làm mốc. Cả 8 tệp có cùng tên và thứ tự của **78 cột**, gồm **77 đặc trưng số** và `Label`. Có 8 đặc trưng khác độ rộng kiểu số nguyên giữa các tệp.

| Đặc trưng | Kiểu trong các tệp | Kiểu dùng khi ghép |
| --- | --- | --- |
| `Fwd Seg Size Min` | `int8`, `int32` | `int32` |
| `Fwd Act Data Packets` | `int16`, `int32` | `int32` |
| `Subflow Bwd Packets` | `int16`, `int32` | `int32` |
| `Subflow Fwd Packets` | `int16`, `int32` | `int32` |
| `Total Backward Packets` | `int16`, `int32` | `int32` |
| `Total Fwd Packets` | `int16`, `int32` | `int32` |
| `Down/Up Ratio` | `int8`, `int16` | `int16` |
| `Fwd Header Length` | `int32`, `int64` | `int64` |

Hai cột bổ sung so với lần rà ba tệp là `Down/Up Ratio`, có kiểu `int16` ở `Infiltration-Thursday`, và `Fwd Header Length`, có kiểu `int64` ở `Bruteforce-Tuesday`. Giá trị nhỏ nhất của `Fwd Header Length` trong tệp Tuesday là **−32.212.234.632**, nằm ngoài miền `int32`. Giữ độ rộng `int64` khi ghép và tạo nhóm theo vector đặc trưng. [Log kiểm tra cột 8 tệp](Ngay_02_kiem_tra_cot.txt) · [Phần rà cột của đợt ba tệp](archive/Ngay_02.md#3-kiểm-tra-cột-và-kiểu-dữ-liệu)

Danh sách đầu vào của hai mô hình là 77 đặc trưng theo thứ tự cột đã đối chiếu. Lưu `Label`, `target`, tên tệp nguồn, định danh bản ghi và `group_id` để chấm kết quả hoặc truy vết.

## 4. Kiểm tra chất lượng dữ liệu theo tệp

Quét đủ 77 đặc trưng trong từng tệp bằng DuckDB để đếm `null`, `NaN` và giá trị vô hạn. Bảng cũng ghi số luồng có giá trị âm ở hai cột được rà riêng trong bước kiểm tra giá trị bất thường.

| Tệp | Cột lệch kiểu so với Monday | `null` | `NaN` | Vô hạn | `Flow Duration < 0` | `Fwd Header Length < 0` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Benign-Monday` | 0 | 0 | 0 | 0 | 15 | 23 |
| `Botnet-Friday` | 1 | 0 | 0 | 0 | 9 | 0 |
| `Bruteforce-Tuesday` | 2 | 0 | 0 | 0 | 16 | 11 |
| `DDoS-Friday` | 6 | 0 | 0 | 0 | 2 | 0 |
| `DoS-Wednesday` | 1 | 0 | 0 | 0 | 21 | 1 |
| `Infiltration-Thursday` | 5 | 0 | 0 | 0 | 4 | 0 |
| `Portscan-Friday` | 6 | 0 | 0 | 0 | 10 | 0 |
| `WebAttacks-Thursday` | 1 | 0 | 0 | 0 | 11 | 0 |
| **Tổng** | | **0** | **0** | **0** | **88** | **35** |

Tỷ lệ `null`, `NaN` và vô hạn là **0%** trên các ô đặc trưng đã kiểm tra. Hai cột đếm giá trị âm dùng điều kiện riêng và có thể đếm cùng một luồng. Giá trị âm được ghi nhận ở bước kiểm kê. Khi làm sạch, ghi rõ quy tắc xử lý nếu áp dụng và thống kê số luồng chịu ảnh hưởng theo tệp và nhãn.

## 5. Kiểm tra các nhóm trùng đặc trưng

Sau khi thống nhất kiểu cột và chuẩn hóa nhãn trong bộ nhớ, nhóm bản ghi theo đúng **77 giá trị đặc trưng**. Một nhóm mâu thuẫn có cùng vector đặc trưng nhưng chứa cả Benign và Attack. [Log kiểm tra trùng trên 8 tệp](Ngay_02_kiem_tra_trung.txt)

| Kết quả | Số lượng |
| --- | ---: |
| Luồng đã kiểm tra | 2.313.810 |
| Nhóm có từ hai luồng trở lên với cùng vector | 49.616 |
| Luồng thuộc các nhóm trùng | 131.890 |
| Nhóm trùng cùng nhãn | 49.346 |
| Nhóm mâu thuẫn Benign/Attack | 270 |
| Luồng thuộc các nhóm mâu thuẫn | 566 |
| Benign thuộc các nhóm mâu thuẫn | 296 |
| Attack thuộc các nhóm mâu thuẫn | 270 |

Nếu chỉ loại 566 luồng trong các nhóm mâu thuẫn, đầu vào trước khi chia tập dự kiến còn **2.313.244 luồng**, gồm **1.977.022 Benign** và **336.222 Attack**. Kết quả này là mốc kiểm tra cho bước làm sạch Ngày 3.

## 6. Giao thức thực nghiệm đã chốt

- **Đối chứng.** MLP và Random Forest dùng cùng các bản ghi, 77 đặc trưng và phân vùng. Cả hai dùng chung quy tắc xử lý giá trị thiếu hoặc vô hạn. MLP dùng thêm `StandardScaler`. Các tham số tiền xử lý được học từ train.
- **Chọn ngưỡng.** Với mỗi mô hình, chọn một ngưỡng **Max F1** và một ngưỡng **recall tối đa với FPR ≤ 1%** trên validation. Khóa checkpoint và ngưỡng trước khi chấm test. Báo cáo FPR thực đo của tập test tại từng ngưỡng.
- **Mô phỏng IDS/IPS.** Phát lại cùng thứ tự luồng, điểm MLP và ngưỡng đã khóa. Khi điểm đạt ngưỡng, IDS ghi cảnh báo rồi cho qua, còn IPS ghi quyết định Drop mô phỏng. Dùng nhãn thật sau quyết định để tính tỷ lệ Attack bị Drop và tỷ lệ Benign bị Drop. Hai tỷ lệ phải khớp với recall và FPR của MLP tại cùng ngưỡng.
- **Phép thử Friday cho RQ4.** Giữ riêng `DDoS-Friday`, `Botnet-Friday` và `Portscan-Friday` làm test trong một giao thức độc lập. Lấy train và validation từ Monday đến Thursday và loại khỏi hai tập này các nhóm có vector đặc trưng xuất hiện trong Friday. Huấn luyện lại và chọn ngưỡng từ validation của giao thức này trước khi chấm Friday. Báo cáo recall và số mẫu cho `DDoS`, `Bot` và `PortScan`, cùng FPR trên Benign.

## 7. Bàn giao sang Ngày 3

Bắt đầu từ **2.313.810 luồng**. Ghép dữ liệu theo kiểu cột đã chốt, áp dụng ánh xạ Web Attack, giữ định danh nguồn và tạo nhóm dựa trên cả 77 đặc trưng. Loại các nhóm mâu thuẫn Benign/Attack, đối chiếu số luồng bị loại theo tệp và nhãn với log kiểm tra trùng, rồi chia theo `group_id` với tỷ lệ mục tiêu **70% train, 15% validation, 15% test**. Lưu seed, kiểm tra giao nhau giữa các tập và báo cáo số mẫu thực tế của từng nhãn. [Kế hoạch Ngày 3](../Ke_hoach_10_ngay_NT204_IDPS.md#ngày-3--làm-sạch-chia-tập-và-xây-dựng-pipeline-tiền-xử-lý)
