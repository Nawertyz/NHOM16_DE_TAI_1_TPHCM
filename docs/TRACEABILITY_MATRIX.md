# Test cases và truy vết · Dự báo PM2.5 TP.HCM

Các mục là tiêu chí kỹ thuật suy ra từ mã và phạm vi kiểm tra. Mã yêu cầu chỉ dùng trong hồ sơ này. Minh chứng tại [Test Report](TEST_REPORT.md).

| ID | Chức năng | Nguồn | Ca | Thao tác | Kỳ vọng | Thực tế | Trạng thái | Lỗi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R7-1 | Cấu trúc | scripts/verify_repository.py | T7-1 | Đọc bộ tệp yêu cầu | 12 kiểm tra đạt | VERIFY PASS | PASS | — |
| R7-2 | API | scripts/test_openaq_limits.py | T7-2 | Thử giới hạn và xử lý 429 | Retry và dừng hợp lệ | Script PASS | PASS | — |
| R7-3 | Web | streamlit-web/web/tests | T7-3 | unittest discover | 11 đạt | 11 đạt, gồm nguồn giả lập | PASS | — |
| R7-4 | SHA | scripts/check_manifest.py | T7-4 | Đối chiếu manifest | Không sai lệch | 9 tệp khác | FAIL | D1 |
