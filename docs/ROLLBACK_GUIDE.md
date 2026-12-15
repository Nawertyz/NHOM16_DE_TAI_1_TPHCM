# Phục hồi · Dự báo PM2.5 TP.HCM

Không chuyển production trong đợt này. Giữ [mốc gốc](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/20064febbbd1c82193ed98cbac8091a2548d2afd) để dựng lại bản so sánh ở môi trường biệt lập. Nếu cần rút bản QA, ngừng phát hành và tạo revert theo từng commit trên nhánh riêng. Không ghi đè nhánh gốc hoặc khôi phục secret đã lộ.

Đối chiếu lại nguồn 9 tệp với tác giả. Chưa chạy lại toàn bộ notebook hoặc gọi OpenAQ thật. Thiếu xác nhận kết quả khoa học.

Trước khi đổi hệ thống, lưu cấu hình riêng, bản dữ liệu, tài nguyên và phiên bản ứng dụng. Thử phục hồi ở môi trường cách ly rồi chạy [các ca đối chiếu](TRACEABILITY_MATRIX.md). Nếu có ghi mới sau chuyển đổi, tạm khóa ghi có phê duyệt, xuất chênh lệch, đối chiếu khóa và lịch sử, nhập có kiểm soát rồi xác nhận kết quả trước khi chuyển lưu lượng về. Chưa diễn tập rollback production.
