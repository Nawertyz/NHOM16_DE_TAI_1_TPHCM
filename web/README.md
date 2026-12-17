# Web dự báo PM2.5

Web sử dụng các hàm gốc trong notebook Phần D, mục D4.8, dữ liệu theo giờ và bảng FIRMS đã lưu. Không dùng kết quả dự báo hard-code. Chọn ngày cần dự báo (t+1); hệ thống tự dùng ngày t, ngưỡng 12/24 giờ, khoảng thiếu tối đa 4 ngày và hiển thị kết quả Lasso theo mặc định notebook. Sáu mô hình vẫn được tính ở backend. Giao diện hiển thị AQI, chuỗi dự báo, thực đo và khí tượng bằng tiếng Việt.

## Chạy local

Python 3.11 hoặc 3.14. Tại thư mục gốc:

```bash
python -m pip install -r web/requirements.txt
python -m streamlit run web/streamlit_app.py
```

## Streamlit Community Cloud

- Repository: Nawertyz/NHOM16_DE_TAI_1_TPHCM
- Branch: streamlit-web
- Main file path: web/streamlit_app.py
- Python: 3.11 hoặc 3.14 (đã kiểm thử cả hai).
- Secrets: OPENAQ_API_KEY nếu muốn lấy dữ liệu mới; không commit khóa.
- Chưa có key thì dùng bản chụp dữ liệu đến 02/12/2026. Khi có key, tự cập nhật dữ liệu khi ứng dụng được truy cập và bộ nhớ đệm hết hạn (TTL một giờ), chuẩn bị trước kết quả hôm nay và ngày mai, tái sử dụng tối đa 64 kết quả theo ngày trong cùng phiên bản dữ liệu. Không bảo đảm cập nhật nền khi ứng dụng không có người truy cập.

Quyền phân phối dữ liệu cần xác minh trước khi công khai. Web chính: https://pm25-hcm.streamlit.app. Web Render cũ không bị thay đổi.

## Kiểm thử

`python -m unittest discover -s web/tests -v`

Bộ kiểm thử đối chiếu PM2.5 và AQI của cả sáu mô hình với kết quả notebook đã lưu cho ngày t = 22/11/2026, ngưỡng 12 giờ, giới hạn thiếu 4 ngày. Bản tối ưu a54fb87 đã đạt 11/11 ca trên mỗi môi trường Python 3.11 và 3.14 ([CI](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/actions/runs/49208640503)); gồm kiểm thử cache, cập nhật dữ liệu mô phỏng và giao diện. Chưa dùng kết quả CI để khẳng định API thật luôn thành công. Không áp dụng giới hạn cứng về số lượt dự báo của ứng dụng. Hosting và API vẫn có giới hạn tài nguyên.

## Đợt kiểm thử cục bộ mới nhất

13/13 bài đạt sau khi kiểm tra lại bộ nhớ đệm và tệp CSV. Xem [hồ sơ QA](../QA_PORTFOLIO.md) và [kịch bản thủ công](tests/manual-test-cases.md). Số liệu CI của bản cũ được lưu phía trên để đối chiếu.
