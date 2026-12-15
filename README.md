# Hồi quy tuyến tính có chính quy hóa và phân tích độ chệch – phương sai

**Ứng dụng: Dự báo nồng độ PM2.5 trung bình ngày kế tiếp tại TP. Hồ Chí Minh**

Bài tập lớn Học máy cơ bản · Đề tài 1 · Nhóm 16 · Trường Đại học Giao thông Vận tải · 2026

[ Notebook Phần D ](notebooks/Phan_D.ipynb) · [ Datasheet ](docs/DATASHEET_TPHCM.md) · [ Model Card ](docs/MODEL_CARD_PM25.md) · [ Tái lập ](docs/HUONG_DAN_TAI_LAP.md)

## Web dự báo PM2.5

**[Truy cập website dự báo PM2.5 tại TP. Hồ Chí Minh](https://pm25-hcm.streamlit.app)**

Website chính được triển khai trên Streamlit Community Cloud, sử dụng quy trình dự báo D4.8 của notebook Phần D. Người dùng chỉ cần chọn **ngày cần dự báo**; không cần nhập thông số mô hình hay API key.

### Chức năng

- Tự cập nhật dữ liệu PM2.5 từ OpenAQ và khí tượng từ Open-Meteo khi máy chủ có cấu hình API hợp lệ.
- Tự tính toán dự báo, hiển thị nồng độ PM2.5, VN_AQI và màu cảnh báo theo sáu mức chất lượng không khí.
- Hiển thị diễn biến dự báo, thông tin khí tượng, lời khuyên và đối chiếu với thực đo nếu có.
- Tải kết quả CSV; giao diện tiếng Việt, hỗ trợ điện thoại và máy tính.
- Tái sử dụng kết quả theo ngày và bộ dữ liệu được lưu tạm một giờ; chuẩn bị trước kết quả hôm nay và ngày mai khi có kết nối API.

### Nguyên lý và giới hạn

Web nhận ngày đích `t+1`, tự xác định ngày đầu vào `t`, sử dụng 37 đặc trưng và các hàm dự báo gốc D4.8. Cấu hình mặc định: Lasso, ngưỡng 12 giờ thực đo hợp lệ/ngày, tối đa 4 ngày thiếu; sáu mô hình vẫn được tính ở phía máy chủ. Nếu nguồn dữ liệu chưa đủ hoặc API lỗi, hệ thống thông báo thay vì tạo dữ liệu giả. Dữ liệu quan trắc có thể được công bố trễ; kết quả cho ngày quá khứ là dự báo hồi cứu. AQI chỉ đại diện thành phần PM2.5 tại trạm, không phải cảnh báo chính thức.

### Cách xem một dự báo

1. Mở website và chọn ngày muốn xem kết quả. Ví dụ, nếu muốn dự báo ngày 15/12, chọn **15/12** trên web. Hệ thống tự xác định ngày đầu vào là 14/12.
2. Đọc nồng độ PM2.5 và VN_AQI, sau đó xem **Diễn biến dự báo**. Chỉ so sánh với thực đo khi đã có dữ liệu quan trắc cho ngày đó.
3. Chọn **Tải kết quả CSV** để mở dữ liệu trong Excel hoặc lưu cho lần đối chiếu sau.

### Cài ứng dụng web trên máy cá nhân

Mã web nằm trên nhánh [streamlit-web](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/tree/streamlit-web/web). Nhánh nghiên cứu chứa notebook và dữ liệu. Để chạy web trong một thư mục riêng, cài Git và Python 3.12 rồi mở PowerShell.

```powershell
git clone --branch streamlit-web --single-branch https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM.git pm25-web
cd pm25-web
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r web/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run web/streamlit_app.py
```

Mở địa chỉ Streamlit in ra, thường là [http://localhost:8501](http://localhost:8501). Muốn cập nhật OpenAQ, đặt biến môi trường `OPENAQ_API_KEY` trước khi khởi động hoặc dùng Streamlit Secrets. Không lưu khóa vào Git. Nếu thiếu số giờ quan trắc, hãy kiểm tra nguồn dữ liệu và thử ngày khác.

**Khi chạy notebook D4.8**, nhập ngày đầu vào thay vì ngày đích. Với cùng ví dụ, nhập 14/12 để dự báo 15/12. Các bước tái lập nghiên cứu bên dưới áp dụng cho nhánh `main`.

## 1. Tổng quan

Nghiên cứu kết nối lý thuyết hồi quy tuyến tính, chính quy hóa và độ chệch – phương sai với bài toán dự báo chuỗi thời gian. Mục tiêu chính là ước lượng PM2.5 trung bình ngày `t+1` từ thông tin quá khứ đến ngày `t`, kiểm soát rò rỉ dữ liệu tương lai và đánh giá ngoài mẫu theo thứ tự thời gian. Địa bàn TP.HCM thay cho Hà Nội theo phạm vi nhóm đã thống nhất với giảng viên.

| Phần | Nội dung | Mã nguồn | Kết quả |
| --- | --- | --- | --- |
| A | OLS, Ridge, Lasso, Elastic Net, GD, SGD và rolling-origin | [Notebook A](notebooks/Phan_A.ipynb) | [Thực nghiệm A](results/part_A/) |
| B | Sáu chứng minh lý thuyết và kiểm chứng số | [Notebook B](notebooks/Phan_B.ipynb) | [Thực nghiệm B](results/part_B/) |
| C | Năm bài tập tính tay và mô phỏng | [Notebook C](notebooks/Phan_C.ipynb) | [Thực nghiệm C](results/part_C/) |
| D | Thu thập, tiền xử lý, 37 đặc trưng, mô hình và đánh giá | [Notebook D](notebooks/Phan_D.ipynb) | [Thực nghiệm D](results/part_D/) |

## 2. Quy trình nghiên cứu

```mermaid
flowchart LR
    A[OpenAQ / Open-Meteo / FIRMS] --> B[D1: Thu thập]
    B --> C[D2: Tiền xử lý]
    C --> D[D3: Đặc trưng]
    D --> E[D4: Mô hình và dự báo]
    E --> F[D5: Đánh giá]
```

Bốn mô hình hồi quy tự cài đặt từ Phần A được so sánh với hai mô hình cơ sở: dự báo bền vững (Persistence) và trung bình khí hậu (Climatology). Siêu tham số được chọn trên dữ liệu kiểm định theo gốc thời gian trượt. Dữ liệu hai trạm được xử lý riêng.

| Nguồn | Vai trò |
| --- | --- |
| OpenAQ v3 | PM2.5 theo giờ, trạm 7440 và 3276359 |
| Open-Meteo / ERA5 | Khí tượng lịch sử, đặc trưng trễ 7 ngày |
| NASA FIRMS và lưới đất lúa | Chỉ báo điểm cháy và giai đoạn nghi đốt rơm rạ |

Trạm 7440 có cửa sổ 36 tháng từ 07/2019 đến 06/2022, độ phủ giờ 90,15%; CMT8 là trạm bổ sung có lịch sử ngắn hơn ba năm. Xem [hồ sơ dữ liệu](docs/DATASHEET_TPHCM.md) để biết cách tính nhãn, phạm vi và giới hạn.

## 3. Kết quả đánh giá chính

**A1 — Thực nghiệm lặp:** 5 seed (42–46) × 5 mức số điều kiện, 25 bộ dữ liệu, mỗi bộ dùng cả QR và phương trình chuẩn. Tại κ = 10⁸, sai số hệ số trung bình ± SD mẫu lần lượt là 0,014337 ± 0,012015 và 1,181344 ± 0,748553. Xem [bảng thống kê A1](results/part_A/A1/a1_condition_number_mean_sd.csv) và [báo cáo bổ sung](results/part_A/A1/bao_cao_A1_5_lan.md).

RMSE (µg/m³), trung bình ± độ lệch chuẩn trên 5 khối kiểm tra ngoài:

| Mô hình | Trạm 7440 | CMT8 |
| --- | ---: | ---: |
| OLS | 7,077 ± 1,337 | 7,876 ± 1,994 |
| Ridge | 7,062 ± 1,347 | 7,501 ± 1,969 |
| Lasso | 7,083 ± 1,232 | 7,352 ± 1,808 |
| Elastic Net | 7,068 ± 1,359 | 7,377 ± 1,804 |
| Persistence | 7,864 ± 1,432 | 7,507 ± 2,146 |
| Climatology | 9,866 ± 1,674 | 10,253 ± 2,671 |

Nguồn: [D5_07 – Tổng hợp 5 khối](results/part_D/D5/D5_07_TONG_HOP_5_KHOI_MEAN_SD.csv). Ridge có RMSE trung bình thấp nhất tại 7440; Lasso thấp nhất tại CMT8, nhưng chênh lệch nhỏ không chứng minh ưu thế thống kê. Đây là kết quả dự báo một bước hồi cứu, không phải hiệu năng đã xác nhận của dự báo nhiều bước.

## 4. Chạy các notebook nghiên cứu

Để lấy đủ notebook và dữ liệu, chọn nhánh `main` trên GitHub, bấm **Code → Download ZIP** rồi giải nén. Mở thư mục chứa `notebooks` và `data`.

### Google Colab

1. Mở notebook cần chạy trong `notebooks/`.
2. Với Phần D, chuẩn bị dữ liệu FIRMS và lưới lúa từ `data/raw/` theo hướng dẫn notebook; cấp `OPENAQ_API_KEY` qua Colab Secrets hoặc biến môi trường.
3. Chạy D1–D5 theo thứ tự lần đầu. Để đổi ngày dự báo trong cùng phiên, chỉ chạy lại D4.8.
4. Nhập ngày `t` và giới hạn thiếu dữ liệu 1–7 ngày; chương trình dự báo ngày `t+1` và tự chọn nguồn đủ điều kiện. Chạy ô xuất ZIP cuối notebook để lưu kết quả.

D4.8 hỗ trợ cập nhật dữ liệu, dự báo đệ quy tối đa 8 bước, hiển thị AQI thành phần PM2.5, khí tượng tham khảo và đối chiếu thực đo. Ngưỡng vận hành mặc định 12/24 giờ chưa được chứng minh tối ưu. Cập nhật mỗi giờ chỉ hoạt động khi phiên Colab còn chạy. Xem [hướng dẫn chi tiết](docs/HUONG_DAN_TAI_LAP.md).

### Môi trường cục bộ

```bash
python -m venv .venv
# Kích hoạt môi trường: source .venv/bin/activate (Linux/macOS)
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r docs/requirements.txt
python scripts/verify_repository.py
python scripts/test_openaq_limits.py
bash scripts/reproduce.sh --check-only
```

Chạy thực nghiệm bằng `bash scripts/reproduce.sh --part A` (thay A bằng B, C hoặc D). Phần D cần khóa API và dữ liệu đầu vào; xem [môi trường tham chiếu](environment/README.md). Không lưu khóa thật vào Git.

## 5. Cấu trúc kho mã

```text
.
├── notebooks/       # Mã nguồn A–D
├── data/raw/        # Dữ liệu bổ sung, cache và nhật ký
├── results/         # Kết quả thực nghiệm đã lưu
├── docs/            # Đề bài, datasheet, model card và hồ sơ kiểm tra
├── environment/     # Hướng dẫn môi trường
├── scripts/         # Kiểm tra và tái lập
├── reproduction/    # Minh chứng kiểm thử
└── README.md
```

## 6. Tính tái lập và giới hạn

- Kết quả tái lập A–D của phiên bản trước được lưu tại [hồ sơ kiểm thử](docs/TRANG_THAI_KIEM_THU.md). Bản tích hợp D hiện tại chưa được chạy lại toàn bộ sau khi hợp nhất client API.
- D5.9 đã có mã kiểm thử ngưỡng và số bước nhưng chưa có kết quả đầy đủ. Báo cáo 40 trang phản ánh nghiên cứu gốc, chưa biên tập phần mở rộng.
- Chưa xác minh độc lập thời điểm công bố từng bản ghi lịch sử. AQI chỉ là thành phần PM2.5, không đại diện toàn bộ TP.HCM hoặc cảnh báo sức khỏe chính thức.
- Quyền chia sẻ dữ liệu từng trạm và nguồn lưới lúa còn cần xác minh. Kho này phục vụ kiểm tra nội bộ; xem [đạo đức và pháp lý](docs/DAO_DUC_PHAP_LY_DU_LIEU.md) và [kiểm tra trước công bố](docs/KIEM_TRA_TRUOC_CONG_BO.md).

## 7. Nhóm thực hiện

| Thành viên | Mã sinh viên |
| --- | --- |
| Nguyễn Hải Yến | 232601068 |
| Nguyễn Yến Ngân | 232601036 |
| Nguyễn Thị Khánh Linh | 232631024 |

**Giảng viên hướng dẫn:** TS. Phạm Văn Khánh. Phân công, tài liệu tham khảo và phạm vi sử dụng AI được trình bày trong báo cáo nộp riêng. Website demo được quản lý riêng.

## Phiên bản dữ liệu hiện hành

V6 đồng bộ bản nhóm cung cấp `20261202T112244Z-1-001.zip` (19 tệp kết quả A, 104 tệp kết quả D). Xem [nguồn cập nhật V6](docs/NGUON_CAP_NHAT_V6.md). Kết quả lưu là bản xuất của nhóm, không phải kết quả chạy lại client đã hợp nhất.

## Dữ liệu tập trung

Xem [danh mục dữ liệu](data/README.md) và [ánh xạ nguồn](data/NGUON_FILE.csv). Các bản sao D1–D3 và cache vận hành được bổ sung vào `data/`, giữ nguyên đường dẫn `results/` và notebook.

### Hồ sơ trạm quan trắc

Xem [tổng quan 20 trạm](data/stations/TONG_QUAN_CAC_TRAM.md), danh sách chọn/loại và dữ liệu giờ/ngày tách theo từng trạm trong `data/stations/`.
