# Kiểm thử thủ công

| ID | Dữ liệu / thao tác | Mong đợi | Kết quả thực tế |
| --- | --- | --- | --- |
| M01 | Mở web không đăng nhập | Có biểu mẫu ngày t, ngưỡng và khoảng thiếu | NOT RUN |
| M02 | 22/11/2026, 12 giờ, thiếu tối đa 4 ngày, không cập nhật | Ngày đích 23/11; đủ 6 mô hình; kết quả khớp notebook | NOT RUN (UI) |
| M03 | Chọn Lasso rồi chuyển Ridge | Đúng mô hình và chuỗi dự báo; không cần huấn luyện lại chỉ để đổi mô hình hiển thị | NOT RUN |
| M04 | Ngày ngoài dữ liệu, thiếu quá 7 ngày, không cập nhật | Thông báo thiếu dữ liệu, không trả kết quả cũ | NOT RUN |
| M05 | Dự báo hai lần cho cùng ngày | Tính toán lại thật, không báo hết lượt do ứng dụng | NOT RUN |
| M06 | Dự báo ngày mới với key hợp lệ | Dữ liệu cập nhật, hiển thị tình trạng nguồn; nếu lỗi thì báo rõ | NOT RUN |
| M07 | Ngày chưa có thực đo t+1 | Không tạo giá trị thực đo hoặc sai số giả | NOT RUN |
| M08 | Tải CSV | Có đầy đủ ngày, mô hình, nồng độ và AQI | NOT RUN |
| M09 | Mở trên iPhone/Safari | Biểu mẫu và bảng có thể thao tác | NOT RUN |

Các ca trên chưa được chạy trên web đã triển khai. Test tự động không được dùng thay kết quả manual.
