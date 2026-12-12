# NT204 — IDPS sử dụng Deep Learning

Đồ án khảo sát các kiến trúc Deep Learning cho hệ thống phát hiện và ngăn chặn xâm nhập mạng. Phần thực nghiệm dùng CIC-IDS2017 Cleaned để đánh giá mô hình phát hiện và mô phỏng quyết định cảnh báo hoặc chặn theo ngưỡng.

| Tài liệu | Nội dung |
| --- | --- |
| [Kế hoạch 10 ngày](Ke_hoach_10_ngay_NT204_IDPS.md) | Lịch thực hiện hiện tại, đầu ra từng ngày và tiêu chí bàn giao. |
| [Kế hoạch 5 tuần](Ke_hoach_IDPS_Deep_Learning.md) | Bản tham khảo ban đầu, với thiết kế thực nghiệm trên UNSW-NB15. |

## Làm việc từ máy khác

```sh
git clone https://github.com/cp1826/nt204-idps-deep-learning.git
cd nt204-idps-deep-learning
```

Dùng `git pull --ff-only` để cập nhật trước khi làm việc. Sau khi lưu các thay đổi vào một commit, dùng `git push` để đồng bộ lên GitHub. Tải dữ liệu thực nghiệm vào thư mục `data/` trên từng máy. [CIC-IDS2017 Cleaned](https://www.kaggle.com/datasets/dhoogla/cicids2017)
