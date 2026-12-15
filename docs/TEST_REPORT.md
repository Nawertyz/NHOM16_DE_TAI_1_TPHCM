# Kết quả kiểm tra · Dự báo PM2.5 TP.HCM

**Dự báo PM2.5 TP.HCM · 15/12/2026 · qa/cloudflare-readiness**

[Nguồn main](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/20064febbbd1c82193ed98cbac8091a2548d2afd) `20064febbbd1c82193ed98cbac8091a2548d2afd`
[Mã được kiểm tra](https://github.com/Nawertyz/NHOM16_DE_TAI_1_TPHCM/commit/455cd14508aa5b937e1c69617551b147e87b95a8) `455cd14508aa5b937e1c69617551b147e87b95a8`

Chưa xác minh CI cho bản này.

Linux x64. Công cụ áp dụng theo dự án gồm Node 24.24.0, Python 3.12.16, .NET 8, PostgreSQL 17.12 và Miniflare 5.20261208.1. Mẫu riêng, không truy cập dữ liệu production.

4 nhóm kiểm tra có mã, 3 PASS, 1 FAIL, 0 BLOCKED. Tỷ lệ đạt trong nhóm đã chạy 75.0%. Tỷ lệ thực thi nhóm 100.0%. Không dùng các tỷ lệ này để suy ra độ bao phủ hệ thống.

## Chiến lược

Trên main dùng Python 3.11 trở lên chạy `python scripts/check_manifest.py`. Mã thoát 1 khi có sai lệch. Kiểm tra cấu trúc bằng `python scripts/verify_repository.py`. Trên streamlit-web chạy `python -m unittest discover -s web/tests -v` sau khi cài web/requirements.txt.

Ưu tiên các ca trong [ma trận](TRACEABILITY_MATRIX.md). Chặn phát hành nếu còn ca bắt buộc chưa đạt hoặc thiếu bằng chứng thực tế. Chưa có mutation score hay phép đo p95 production. Coverage chỉ áp dụng khi log có ghi.

## Trích log đã lọc

```text
Mismatch README.md
Mismatch data/NGUON_FILE.csv
Mismatch notebooks/Phan_A.ipynb
Mismatch notebooks/Phan_B.ipynb
Mismatch notebooks/Phan_C.ipynb
Mismatch notebooks/Phan_D.ipynb
Mismatch reproduction/evidence/ROBOTS_API.json
Mismatch scripts/check_robots_api.py
Mismatch scripts/test_openaq_limits.py
Files checked = 242, failures = 9
VERIFY: PASS
Repository: NHOM16_DE_TAI_1_TPHCM
Required checks: 12
Lưu ý: kiểm tra này xác nhận cấu trúc/tính đọc được, không xác nhận độ đúng khoa học hoặc chạy lại notebook.
PASS: minute, hour, 429 retry, exhausted 429, redirect
test_corrected_measurement_invalidates_daily_result (test_cache.CacheTests.test_corrected_measurement_invalidates_daily_result) ... streamlit/web/tests/test_cache.py:19: FutureWarning: ChainedAssignmentError: behaviour will change in pandas 3.0!
You are setting values through chained assignment. Currently this works in certain cases, but when using Copy-on-Write (which will become the default behaviour in pandas 3.0) this will never work to update the original DataFrame or Series, because the intermediate object on which we are setting values will behave as a copy.
A typical example is when you are setting values in a column of a DataFrame, like:

df["col"][row_indexer] = value

Use `df.loc[row_indexer, "col"] = values` instead, to perform the assignment in a single step and ensure this keeps updating the original `df`.

See the caveats in the documentation: https://pandas.pydata.org/pandas-docs/stable/user_guide/indexing.html#returning-a-view-versus-a-copy

  daily(frame).iloc[0, 0] = 9.
ok
test_errors_retry_and_new_batch_recomputes (test_cache.CacheTests.test_errors_retry_and_new_batch_recomputes) ... ok
test_precompute_two_dates_once (test_cache.CacheTests.test_precompute_two_dates_once) ... ok
test_bad_gap (test_forecast.ForecastTests.test_bad_gap) ... ok
test_bad_threshold (test_forecast.ForecastTests.test_bad_threshold) ... ok
test_features (test_forecast.ForecastTests.test_features) ... ok
test_live_refresh_and_recent_forecast_with_mock_sources (test_forecast.ForecastTests.test_live_refresh_and_recent_forecast_with_mock_sources) ... Phan_D.ipynb:cell-10:175: RuntimeWarning: divide by zero encountered in divide
ok
test_merge_api_and_csv_timestamps (test_forecast.ForecastTests.test_merge_api_and_csv_timestamps) ... ok
test_reference (test_forecast.ForecastTests.test_reference) ... Phan_D.ipynb:cell-10:175: RuntimeWarning: divide by zero encountered in divide
ok
test_auto_forecast_uses_selected_target (test_ui.AppSmokeTest.test_auto_forecast_uses_selected_target) ... 2026-12-15 10:24:51.510 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
ok
test_date_only_form (test_ui.AppSmokeTest.test_date_only_form) ... 2026-12-15 10:24:53.065 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
ok

----------------------------------------------------------------------
Ran 11 tests in 44.338s

OK
```

Đối chiếu lại nguồn 9 tệp với tác giả. Chưa chạy lại toàn bộ notebook hoặc gọi OpenAQ thật. Thiếu xác nhận kết quả khoa học.
