# Kiểm thử thủ công ứng dụng dự báo

Dùng dữ liệu mẫu trên máy cá nhân, múi giờ Việt Nam. Cột cuối dành cho người trực tiếp thao tác. Kết quả tự động được ghi riêng trong [hồ sơ QA](../../QA_PORTFOLIO.md).

| ID | Thao tác | Mong đợi | Thủ công |
|---|---|---|---|
| M01 | Mở trang trong phiên mới | Chỉ có ô chọn ngày. Chưa hiển thị kết quả và nút tải | Chưa chạy |
| M02 | Chọn 23/11/2026 | Dự báo tự chạy với đầu vào 22/11. Ngày kết quả là 23/11 | Chưa chạy |
| M03 | Đổi từ ngày có kết quả sang ngày vượt phạm vi dữ liệu khi ngoại tuyến | Khi xử lý xong, có thông báo thiếu dữ liệu, không tải được kết quả ngày cũ | Chưa chạy |
| M04 | Xóa ngày rồi chọn lại | Giao diện trống khi chưa chọn, hiển thị đúng ngày khi chọn lại | Chưa chạy |
| M05 | Chọn lại ngày đã tính mà dữ liệu không đổi | Giá trị nhất quán, được phép dùng bộ nhớ đệm | Chưa chạy |
| M06 | Cấu hình OpenAQ trong secrets của môi trường thử và tải dữ liệu mới | Hiển thị kết quả hoặc thông báo tình trạng nguồn, không lộ khóa | Chưa chạy |
| M07 | Chọn ngày có dự báo nhưng thiếu thực đo | Không tự điền số đo hay sai số bằng 0 | Chưa chạy |
| M08 | Tải CSV và mở bằng Excel | Tên tệp theo ngày đích, có cột Mô hình, dòng cuối đúng ngày và AQI trên trang | Chưa chạy |
| M09 | Mở Safari trên iPhone | Chọn được ngày, đọc đầy đủ thẻ AQI, tải được CSV | Chưa chạy |
