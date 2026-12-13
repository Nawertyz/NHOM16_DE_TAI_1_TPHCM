# Web dự báo PM2.5

Web sử dụng các hàm gốc trong notebook Phần D, mục D4.8, dữ liệu theo giờ và bảng FIRMS đã lưu. Không dùng kết quả dự báo hard-code. Chọn ngày t, ngưỡng giờ và số ngày thiếu; xem sáu mô hình, AQI, chuỗi dự báo, thực đo và khí tượng.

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
- Chưa có key thì dùng bản chụp dữ liệu đến 02/12/2026. Chỉ cập nhật trước dự báo khi được yêu cầu, chưa có lịch cập nhật nền mỗi giờ như notebook.

Quyền phân phối dữ liệu cần xác minh trước khi công khai. Web Render cũ không bị thay đổi; link chính chỉ chuyển khi web mới đã chạy và được kiểm tra.

## Kiểm thử

`python -m unittest discover -s web/tests -v`

Bộ kiểm thử đối chiếu PM2.5 và AQI của cả sáu mô hình với kết quả notebook đã lưu cho ngày t = 22/11/2026, ngưỡng 12 giờ, giới hạn thiếu 4 ngày. Không áp dụng giới hạn cứng về số lượt dự báo của ứng dụng. Hosting và API vẫn có giới hạn tài nguyên.
