import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
from datetime import date
import pandas as pd
import streamlit as st
from forecast_engine import MODELS, forecast, prepare_data, refresh_data

st.set_page_config(page_title='Dự báo PM2.5 tại TP.HCM', layout='wide')
st.title('Dự báo PM2.5 tại TP. Hồ Chí Minh')
st.caption('Dự báo ngày t+1 theo notebook Phần D, mục D4.8. AQI thành phần PM2.5, không phải cảnh báo chính thức.')

@st.cache_resource
def snapshot():
    return prepare_data()

@st.cache_data(ttl=3600, max_entries=1, show_spinner=False)
def updated_snapshot(_key):
    return refresh_data(snapshot(), _key)

key = os.environ.get('OPENAQ_API_KEY', '')
try:
    key = key or st.secrets.get('OPENAQ_API_KEY', '')
except FileNotFoundError:
    pass
raw, _, _, stations, _ = snapshot()
latest = pd.to_datetime(raw.datetime_utc, utc=True).max().tz_convert('Asia/Ho_Chi_Minh')
st.caption(f'Bản dữ liệu lưu sẵn đến {latest:%d/%m/%Y %H:%M} (giờ Việt Nam).')
if not key:
    st.info('Chưa cấu hình OpenAQ API key trên máy chủ. Chỉ dự báo từ bản dữ liệu đã lưu; không phải dữ liệu trực tuyến.')

with st.form('forecast'):
    c1,c2,c3 = st.columns(3)
    with c1:
        day = st.date_input('Ngày t', value=date(2026,11,22), min_value=date(2016,1,1), max_value=date.today(), format='DD/MM/YYYY')
    with c2:
        threshold = st.slider('Ngưỡng giờ thực đo hợp lệ', 1, 24, 12)
    with c3:
        gap = st.number_input('Số ngày thiếu tối đa', min_value=1,max_value=7,value=4,step=1)
    refresh = st.checkbox('Cập nhật dữ liệu trước dự báo', value=bool(key), disabled=not bool(key))
    run = st.form_submit_button('Dự báo / Tính toán lại', type='primary')

if run:
    st.session_state.pop('prediction', None)
    with st.spinner('Đang lọc dữ liệu, chọn lambda và huấn luyện sáu mô hình theo D4.8...'):
        try:
            data, status = updated_snapshot(key) if refresh else (snapshot(), None)
            result, weather, _ = forecast(day, threshold, gap, data=data)
            st.session_state.prediction = (result, weather, status, day, threshold, gap)
        except (ValueError, RuntimeError) as e:
            st.error(str(e))
        except Exception:
            st.error('Không thể hoàn tất dự báo. Kiểm tra nhật ký máy chủ và dữ liệu đầu vào.')

if 'prediction' in st.session_state:
    result, weather, status, submitted, th, gp = st.session_state.prediction
    target = pd.Timestamp(submitted)+pd.Timedelta(days=1)
    sid = int(result.station_id.iloc[0])
    name = stations.loc[stations.station_id.eq(sid),'station_name'].iloc[0]
    st.subheader(f'Dự báo ngày {target:%d/%m/%Y}')
    st.caption(f'Trạm {name} ({sid}) · Ngày nhập {submitted:%d/%m/%Y} · Ngưỡng {th}/24 giờ · Giới hạn thiếu {gp} ngày · {int(result.training_rows.iloc[0])} mẫu huấn luyện')
    if (day,threshold,gap)!=(submitted,th,gp):
        st.warning('Thông số đang chọn đã thay đổi. Kết quả dưới đây thuộc lần dự báo trước; bấm Dự báo để tính lại.')
    if status:
        for entry in status.get('results', []):
            st.write(f"{entry.get('kind')}: " + ('cập nhật không thành công; sử dụng dữ liệu lưu sẵn nếu đủ điều kiện.' if entry.get('error') else f"đã nhận {entry.get('records',0)} bản ghi." + (' Còn đoạn thiếu.' if entry.get('incomplete') else '')))
    if target.date() <= date.today():
        st.caption('Kết quả hồi cứu: ngày đích đã bắt đầu hoặc đã qua. Không phải dự báo được phát hành trước ngày đích.')
    model = st.selectbox('Mô hình hiển thị', MODELS, index=2)
    path = result[result.model.eq(model)].sort_values('step')
    r = path.iloc[-1]
    c1,c2,c3 = st.columns(3)
    c1.metric('PM2.5 (µg/m³)', f'{r.pm25:.2f}')
    c2.metric('VN_AQI (PM2.5)', int(r.aqi))
    c3.metric('Mức độ',r.level)
    st.write(f'Ngày đo hợp lệ gần nhất: {path.date.iloc[0]:%d/%m/%Y}; thiếu {int(r.gap)} ngày; dự báo {int(r.step)} bước.')
    advice = {'Tốt':'Sinh hoạt bình thường.','Trung bình':'Nhóm nhạy cảm theo dõi triệu chứng, giảm gắng sức nếu khó chịu.','Kém':'Nhóm nhạy cảm giảm hoạt động ngoài trời kéo dài.','Xấu':'Mọi người giảm gắng sức ngoài trời; nhóm nhạy cảm hạn chế ra ngoài.','Rất xấu':'Hạn chế hoạt động ngoài trời; ưu tiên không khí trong nhà sạch.','Nguy hại':'Tránh hoạt động ngoài trời; tìm hỗ trợ y tế nếu khó thở nghiêm trọng hoặc đau ngực.'}
    st.write(advice.get(r.level, 'Chưa có khuyến nghị.'))
    st.subheader('Quá trình dự báo từng ngày')
    st.dataframe(path[['date','step','source','pm25','aqi','level','actual','actual_hours','abs_error']], hide_index=True, use_container_width=True)
    st.line_chart(path.set_index('date')[['pm25','actual']])
    st.subheader('So sánh sáu mô hình')
    end = result[result.date.eq(target)]
    st.dataframe(end[['model','pm25','aqi','level','actual','abs_error','relative_error_pct']], hide_index=True, use_container_width=True)
    st.caption('Mô hình hiển thị do người dùng chọn; không khẳng định là mô hình chính xác nhất trong tương lai.')
    st.subheader('Đối chiếu với thực đo')
    if pd.isna(r.actual):
        st.info('Chưa có thực đo đủ điều kiện; không tính sai số.')
    else:
        st.write(f'Thực đo {r.actual:.2f} µg/m³ ({r.actual_hours:.0f}/24 giờ); sai số tuyệt đối {r.abs_error:.2f} µg/m³.')
        st.write('Sai số tương đối: ' + ('Không xác định' if pd.isna(r.relative_error_pct) else f'{r.relative_error_pct:.2f}%'))
        st.write(f'AQI thực đo: {r.actual_aqi:.0f}; chênh AQI: {r.aqi_diff:.0f}.')
    st.subheader('Thông tin khí tượng')
    for item in weather:
        with st.expander(f"{item['Vai_tro']} · {item['Ngày']}", expanded=item['Vai_tro']=='Ngày t+1'):
            st.dataframe(pd.DataFrame([(k, str(v)) for k,v in item.items() if k not in ('Vai_tro','Ngày')], columns=['Thông số','Giá trị']), hide_index=True, use_container_width=True)
    st.caption('Khí tượng hiển thị chỉ để tham khảo; đặc trưng ERA5 dùng trong mô hình trễ 7 ngày. FIRMS thiếu thời điểm công bố được thay bằng trung vị tập huấn luyện khi suy luận.')
    st.download_button('Tải kết quả dự báo CSV', result.to_csv(index=False).encode('utf-8-sig'), file_name=f'pm25_{target:%Y-%m-%d}.csv', mime='text/csv')
