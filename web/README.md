# Web dự báo PM2.5

Web sử dụng các hàm gốc trong notebook Phần D, mục D4.8, dữ liệu theo giờ và bảng FIRMS đã lưu. Không dùng kết quả dự báo hard-code. Chọn ngày cần dự báo (t+1); hệ thống tự dùng ngày t, ngưỡng 12/24 giờ, khoảng thiếu tối đa 4 ngày và hiển thị kết quả Lasso theo mặc định notebook. Sáu mô hình vẫn được tính ở backend. Giao diện hiển thị AQI, chuỗi dự báo, thực đo và khí tượng bằng tiếng Việt.

## Chạy local

Python 3.11. Tại thư mục gốc:

```bash
python -m pip install -r web/requirements.txt
python -m streamlit run web/streamlit_app.py
```

## Streamlit Community Cloud

- Repository: Nawertyz1405/NHOM16_DE_TAI_1_TPHCM
- Branch: streamlit-web
- Main file path: web/streamlit_app.py
- Python: 3.11.
- Secrets: OPENAQ_API_KEY nếu muốn lấy dữ liệu mới; không commit khóa.
- Chưa có key thì dùng bản chụp dữ liệu đến 02/12/2026. Khi có key, tự cập nhật trước dự báo với cache một giờ, chưa có lịch cập nhật nền mỗi giờ như notebook.

Quyền phân phối dữ liệu cần xác minh trước khi công khai. Web chính: https://pm25-hcm.streamlit.app. Web Render cũ không bị thay đổi.

## Kiểm thử

`python -m unittest discover -s web/tests -v`

Bộ kiểm thử đối chiếu PM2.5 và AQI của cả sáu mô hình với kết quả notebook đã lưu cho ngày t = 22/11/2026, ngưỡng 12 giờ, giới hạn thiếu 4 ngày. Không áp dụng giới hạn cứng về số lượt dự báo của ứng dụng. Hosting và API vẫn có giới hạn tài nguyên.
