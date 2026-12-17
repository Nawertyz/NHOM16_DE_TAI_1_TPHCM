# PM2.5 TP.HCM | Kiểm thử dự báo và giao diện

## Chạy lại phần web

Từ thư mục NHOM16, tạo môi trường Python riêng cho web và kích hoạt theo hệ điều hành. Không dùng chung phiên bản thư viện với notebook nếu yêu cầu khác nhau.

```sh
python -m pip install -r web/requirements.txt
python -m unittest discover -s web/tests -v
python -m streamlit run web/streamlit_app.py
```

| Tình huống | Cách kiểm tra | Điều kiện đạt |
|---|---|---|
| Dự báo thay đổi ngoài dự kiến | test_forecast.py so sánh sáu mô hình với mốc 23/11/2026 | PM2.5 trong dung sai tuyệt đối 0,01 và AQI khớp tham chiếu |
| Giá trị đo được sửa | test_cache.py thay đổi dữ liệu cùng ngày | Tính lại kết quả thay vì dùng giá trị cũ |
| Nguồn dữ liệu lỗi tạm thời | test_cache.py gọi lại sau lỗi | Cho phép thử lại |
| Người dùng đổi ngày | test_ui.py chạy Streamlit AppTest | Kết quả ứng với ngày đã chọn |

Đợt ban đầu có 11/11 bài kiểm thử web đạt. Các bài có nguồn dữ liệu mô phỏng chưa xác thực kết nối OpenAQ trực tiếp. Kiểm tra hồi quy xác nhận tính nhất quán với phiên bản tham chiếu. Đánh giá độ chính xác dự báo cần số đo thực tế độc lập.

## Tái lập các phần A, B, C

Xem [lần mặc định](docs/qa-20261217/abc.csv) và [lần tham chiếu](docs/qa-20261217/abc-ref.csv). Lần chạy mặc định có sáu tệp vượt dung sai. Khi dùng OpenBLAS Haswell với một luồng trên CPU tương thích theo README, 18 tệp khớp từng ô và 4 tệp khớp trong dung sai (tương đối 1e-9, tuyệt đối 1e-12). Giữ cả hai kết quả để người đọc thấy ảnh hưởng của môi trường. Chưa tái lập toàn bộ phần D.

## Yêu cầu và tiêu chí nghiệm thu bổ sung

Người dùng cần chọn ngày để đọc dự báo và tải dữ liệu đối chiếu. Người kiểm thử cần nhận diện ngày đích, mô hình và nguồn dữ liệu ngay trong tệp đã xuất. Phạm vi gồm kiểm thử đơn vị, Streamlit AppTest, dữ liệu tham chiếu và [9 kịch bản thủ công](web/tests/manual-test-cases.md).

| Yêu cầu | Tiêu chí | Kiểm thử trong web/tests/test_ui.py |
|---|---|---|
| PM-01 | Chỉ chọn ngày, tự suy ra ngày đầu vào | test_date_only_form, test_auto_forecast_uses_selected_target |
| PM-02 | Tệp UTF-8 có tên mô hình và giữ trống số đo còn thiếu | test_export_preserves_model_and_missing_actual |
| PM-03 | Không chấp nhận kết quả sai ngày, cho phép thử lại | test_wrong_day_is_rejected_and_can_retry |

## Báo cáo lỗi và kiểm thử lại

- PM-02. Trước khi sửa, tệp CSV thiếu tên mô hình. Đã thêm cột Mô hình cuối bảng để giữ vị trí các cột cũ. Mở CSV trong bài kiểm thử và đối chiếu ngày, AQI, tên mô hình, ô trống. Đạt.
- PM-03. Mô phỏng hàm dự báo trả 21/11 khi yêu cầu 24/11. Giao diện chặn kết quả sai nhưng bấm Thử lại chỉ gọi hàm dự báo một lần tính cả lần đầu. Đã kiểm tra ngày trước khi lưu vào bộ nhớ đệm. Kiểm thử lại ghi nhận hai lần gọi và không xuất tệp sai ngày. Đây là tình huống mô phỏng ở ranh giới bộ nhớ đệm. Hàm dự báo thực cũng kiểm tra ngày riêng.

Đợt kiểm tra sau sửa đạt 13/13 bài, gồm 11 bài trước và 2 bài mới. Còn cần thử Safari trên thiết bị và xác minh nguồn OpenAQ trực tiếp.

## Luồng dữ liệu

Dữ liệu theo giờ và dữ liệu thời tiết → tổng hợp theo trạm và ngày → dự báo từng mô hình → chọn Lasso → giao diện và CSV. Một trạm có nhiều quan trắc theo thời điểm. Một ngày đích có nhiều kết quả theo mô hình. Ứng dụng dùng bảng dữ liệu và bộ nhớ đệm trong tiến trình, không cần máy chủ SQL riêng.

## Kiểm tra số học và trình duyệt

Khi ma trận thiếu hạng, biểu thức np.where cũ vẫn tính nghịch đảo tại giá trị kỳ dị bằng 0 trước khi chọn nhánh. Khi nạp các hàm Phần D, ứng dụng web giữ nguyên tệp notebook và chuyển phép chia sang np.divide với mặt nạ và giá trị mặc định bằng 0. Giữ nguyên ngưỡng cắt. Đã chạy 13 bài với `python -W error::RuntimeWarning -m unittest discover -s web/tests -v`. Kết quả tham chiếu vẫn đạt.

Trên Chromium cục bộ, chọn 23/11/2026 từ bản chụp dữ liệu. Tệp tải về có mô hình Lasso, PM2.5 làm tròn 30,63 µg/m³ và AQI 61. Đây là bài thử hồi cứu. [Ảnh 390 px](docs/qa-20261217/mobile.png) · [Ảnh 1.280 px](docs/qa-20261217/desktop.png) · [Kết quả tự động](docs/qa-20261217/tests.txt)
