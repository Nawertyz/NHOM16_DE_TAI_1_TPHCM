# Nghiệm thu kỹ thuật · Dự báo PM2.5 TP.HCM

**REJECTED — chưa đủ điều kiện phát hành.** Không có release SHA hoặc phê duyệt chuyển production.

**Dự báo PM2.5 TP.HCM · 15/12/2026 · qa/cloudflare-readiness**

[Nguồn main](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/20064febbbd1c82193ed98cbac8091a2548d2afd) `20064febbbd1c82193ed98cbac8091a2548d2afd`
[Mã được kiểm tra](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/455cd14508aa5b937e1c69617551b147e87b95a8) `455cd14508aa5b937e1c69617551b147e87b95a8`

Chưa xác minh CI cho bản này.

## Hiện trạng và thay đổi

Nhánh main lưu notebook, CSV, mô hình và kết quả nghiên cứu. Nhánh streamlit-web chứa web và bộ thử dự báo riêng tại ab03d761678123cad1665fc5bd24dae23ffe8d19.

Thêm kiểm tra SHA-256, kích thước, tệp thiếu và đường dẫn không hợp lệ. Giữ nguyên notebook, dữ liệu, manifest, giao diện và nhánh web.

[Danh sách diff theo tệp](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/compare/20064febbbd1c82193ed98cbac8091a2548d2afd...455cd14508aa5b937e1c69617551b147e87b95a8)

- `scripts/check_manifest.py`

## Kiểm tra và dữ liệu

4 nhóm kiểm tra có mã, 3 PASS, 1 FAIL, 0 BLOCKED. Tỷ lệ đạt trong nhóm đã chạy 75.0%. Tỷ lệ thực thi nhóm 100.0%. Không dùng các tỷ lệ này để suy ra độ bao phủ hệ thống.

| Phạm vi | Kết quả | Trạng thái |
| --- | --- | --- |
| Cấu trúc | VERIFY PASS | PASS |
| API | Script PASS | PASS |
| Web | 11 đạt, gồm nguồn giả lập | PASS |
| SHA | 9 tệp khác | FAIL |

Manifest khác bản lưu. Chưa xác định thay đổi nào được duyệt. Không tự cập nhật checksum.

Đối chiếu lại nguồn 9 tệp với tác giả. Chưa chạy lại toàn bộ notebook hoặc gọi OpenAQ thật. Thiếu xác nhận kết quả khoa học.

Không có kết luận an toàn toàn hệ thống hoặc hiệu năng production. Không ngừng dịch vụ cũ.

[Kiểm thử](TEST_REPORT.md) · [Truy vết](TRACEABILITY_MATRIX.md) · [Lỗi](DEFECT_REPORT.md) · [Migration](MIGRATION_REPORT.md) · [Đối soát](DATA_RECONCILIATION.md) · [Rollback](ROLLBACK_GUIDE.md)
