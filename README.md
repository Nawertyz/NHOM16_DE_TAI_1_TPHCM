# Dự báo PM2.5 ngày kế tiếp tại TP.HCM

Nhập ngày t, website dự báo nồng độ PM2.5 trung bình ngày t+1, mức VN_AQI và lời khuyên, kèm so sánh với số đo thực tế.

**Demo:** https://pm25-hcm.pages.dev (không cần đăng nhập)

## Dự án dùng để làm gì

Người dân TP.HCM muốn biết ngày mai không khí có ô nhiễm không để chủ động đeo khẩu trang, hạn chế ra ngoài. Website này:

- Dự báo nồng độ bụi mịn PM2.5 ngày kế tiếp từ dữ liệu trạm quan trắc và thời tiết, bằng mô hình học máy của đề tài NHOM16.
- Quy đổi sang mức VN_AQI có màu và lời khuyên cho từng nhóm người.
- So sánh dự báo với số đo thực tế để thấy độ chính xác của mô hình.

## Cài và chạy

Cần Python 3.10 trở lên.

```bash
python -m pip install -r requirements.txt
python app.py
```

Mở http://127.0.0.1:8000.

## Cách dùng

1. Chọn **Ngày dữ liệu đầu vào (t)** (có dữ liệu từ 10/11/2016 đến 30/11/2026).
2. Bấm **Xem dự báo**.
3. Xem giá trị dự báo, mức AQI, sai số so với thực đo và biểu đồ 30 ngày.

Dữ liệu là bản chụp cố định, không cập nhật trực tuyến; không phải cảnh báo chính thức.

Tài liệu chi tiết (bản Cloudflare, đối chiếu kết quả, nguồn dữ liệu): [docs/CHI_TIET.md](docs/CHI_TIET.md)

## Kiến trúc và triển khai

`app.py` phục vụ giao diện Flask và gọi `core.py` để tính dự báo. Dữ liệu nằm trong các tệp `.csv.gz.b64`, không cần máy chủ cơ sở dữ liệu. Chạy `python -m unittest discover -s tests -v` để kiểm thử. Quy trình `.github/workflows/cloudflare.yml` tính trước dự báo, đối chiếu kết quả và triển khai tài nguyên trong `cloudflare/` khi đã cấu hình quyền.
