# Đánh giá chuyển đổi · Dự báo PM2.5 TP.HCM

**Dự báo PM2.5 TP.HCM · 15/12/2026 · qa/cloudflare-readiness**

[Nguồn main](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/20064febbbd1c82193ed98cbac8091a2548d2afd) `20064febbbd1c82193ed98cbac8091a2548d2afd`
[Mã được kiểm tra](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/455cd14508aa5b937e1c69617551b147e87b95a8) `455cd14508aa5b937e1c69617551b147e87b95a8`

Chưa xác minh CI cho bản này.

## Kiến trúc

Nhánh main lưu notebook, CSV, mô hình và kết quả nghiên cứu. Nhánh streamlit-web chứa web và bộ thử dự báo riêng tại ab03d761678123cad1665fc5bd24dae23ffe8d19.

## Phạm vi thử nghiệm

Streamlit cần môi trường Python và phiên phía máy chủ. Không dùng static assets thay thế tiến trình dự báo. Chưa chuyển Streamlit hoặc đổi API OpenAQ.

Trên main dùng Python 3.11 trở lên chạy `python scripts/check_manifest.py`. Mã thoát 1 khi có sai lệch. Kiểm tra cấu trúc bằng `python scripts/verify_repository.py`. Trên streamlit-web chạy `python -m unittest discover -s web/tests -v` sau khi cài web/requirements.txt.

## Điều kiện còn thiếu

Đối chiếu lại nguồn 9 tệp với tác giả. Chưa chạy lại toàn bộ notebook hoặc gọi OpenAQ thật. Thiếu xác nhận kết quả khoa học.

Chưa chuyển production. Xem [đối soát](DATA_RECONCILIATION.md) và [phục hồi](ROLLBACK_GUIDE.md).
