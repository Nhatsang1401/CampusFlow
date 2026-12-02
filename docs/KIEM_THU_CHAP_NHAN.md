
# KIỂM THỬ VÀ NGHIỆM THU CAMPUSFLOW

## 1. Mục đích

Tài liệu mô tả quy trình kiểm thử và các tiêu chí nghiệm thu hệ thống CampusFlow.

Mục tiêu:

- Kiểm tra khả năng cài đặt và khởi chạy.
- Kiểm tra các chức năng nghiệp vụ.
- Kiểm tra xác thực và phân quyền.
- Kiểm tra API.
- Kiểm tra chức năng điểm danh.
- Kiểm tra thống kê và xuất báo cáo.
- Đánh giá chất lượng mã nguồn trước khi phát hành.

## 2. Môi trường kiểm thử

Môi trường phát triển và kiểm thử tham chiếu:

| Thành phần | Phiên bản |
|---|---|
| Python | 3.13.x |
| Django | 5.2.x |
| Django REST Framework | 3.16.x |
| Database mặc định | SQLite |
| Database hỗ trợ | PostgreSQL |
| Test framework | pytest |
| Code quality | Ruff |

Phiên bản thực tế được xác định từ môi trường cài đặt và các file requirements của dự án.

## 3. Chuẩn bị môi trường

### 3.1. Kích hoạt môi trường ảo

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3.2. Cài đặt dependencies

```powershell
python -m pip install -r requirements/development.txt
```

### 3.3. Kiểm tra Django

```powershell
python manage.py check
```

### 3.4. Kiểm tra database migration

```powershell
python manage.py makemigrations --check --dry-run
```

## 4. Kiểm thử tự động

CampusFlow sử dụng pytest và pytest-django.

### 4.1. Chạy toàn bộ test

```powershell
python -m pytest
```

### 4.2. Chạy test theo ứng dụng

```powershell
python -m pytest apps/accounts/
python -m pytest apps/academics/
python -m pytest apps/attendance/
python -m pytest apps/core/
python -m pytest apps/dashboards/
```

Lưu ý: Đường dẫn test cần được đối chiếu với cấu trúc test thực tế của repository. Nếu dự án sử dụng thư mục `tests/` riêng, hãy chạy theo đường dẫn tương ứng.

### 4.3. Kiểm tra coverage

```powershell
python -m pytest --cov=apps --cov-report=term-missing
```

Lệnh này tạo báo cáo coverage cho mã nguồn trong thư mục `apps`.

## 5. Kiểm tra chất lượng mã nguồn

### 5.1. Ruff lint

```powershell
ruff check .
```

Tiêu chí:

- Không có lỗi lint chưa xử lý.
- Không có import không sử dụng.
- Không có lỗi định dạng hoặc quy tắc code được cấu hình.

### 5.2. Ruff format

```powershell
ruff format --check .
```

Tiêu chí:

- Các file Python tuân thủ định dạng Ruff.
- Không còn file cần format.

### 5.3. Kiểm tra dependencies

```powershell
python -m pip check
```

Tiêu chí:

- Không có dependency conflict.
- Các thư viện cần thiết được cài đặt đầy đủ.

## 6. Kiểm thử chức năng

### 6.1. Authentication

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-AUTH-01 | Đăng nhập với tài khoản hợp lệ | Đăng nhập thành công |
| TC-AUTH-02 | Đăng nhập với mật khẩu sai | Từ chối đăng nhập |
| TC-AUTH-03 | Đăng xuất | Kết thúc phiên đăng nhập |
| TC-AUTH-04 | Xem hồ sơ cá nhân | Hiển thị hồ sơ đúng tài khoản |
| TC-AUTH-05 | Chỉnh sửa hồ sơ | Cập nhật dữ liệu hợp lệ |
| TC-AUTH-06 | Đổi mật khẩu | Đổi mật khẩu theo quy tắc hệ thống |

### 6.2. Phân quyền

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-PERM-01 | Sinh viên truy cập chức năng quản trị | Bị từ chối nếu không có quyền |
| TC-PERM-02 | Giảng viên truy cập dữ liệu ngoài phạm vi | Không được xem dữ liệu trái quyền |
| TC-PERM-03 | Người chưa đăng nhập truy cập trang cần xác thực | Yêu cầu đăng nhập |
| TC-PERM-04 | Superuser truy cập chức năng quản trị | Được phép theo quyền hệ thống |

### 6.3. Quản lý đào tạo

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-ACA-01 | Tạo khoa | Lưu dữ liệu hợp lệ |
| TC-ACA-02 | Tạo lớp học | Lưu dữ liệu hợp lệ |
| TC-ACA-03 | Quản lý sinh viên | Dữ liệu được cập nhật đúng |
| TC-ACA-04 | Quản lý giảng viên | Dữ liệu được cập nhật đúng |
| TC-ACA-05 | Tạo học kỳ | Lưu dữ liệu hợp lệ |
| TC-ACA-06 | Quản lý học phần | Lưu dữ liệu hợp lệ |
| TC-ACA-07 | Tạo lớp học phần | Liên kết đúng dữ liệu |
| TC-ACA-08 | Đăng ký học phần | Ghi nhận đăng ký hợp lệ |
| TC-ACA-09 | Quản lý phòng học và lịch học | Lưu dữ liệu hợp lệ |

### 6.4. Điểm danh

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-ATT-01 | Giảng viên tạo phiên điểm danh | Tạo phiên hợp lệ |
| TC-ATT-02 | Xem danh sách phiên | Hiển thị phiên theo quyền |
| TC-ATT-03 | Xem chi tiết phiên | Hiển thị thông tin hợp lệ |
| TC-ATT-04 | Sinh viên check-in hợp lệ | Ghi nhận kết quả |
| TC-ATT-05 | Check-in trùng | Không ghi nhận trùng |
| TC-ATT-06 | Check-in khi phiên đã đóng | Từ chối thao tác |
| TC-ATT-07 | Người không có quyền check-in | Từ chối thao tác |
| TC-ATT-08 | Đóng phiên điểm danh | Cập nhật trạng thái phiên |

### 6.5. Thông báo và nhật ký hoạt động

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-CORE-01 | Xem danh sách thông báo | Hiển thị dữ liệu đúng quyền |
| TC-CORE-02 | Kiểm tra thông báo chưa đọc | Trả về số lượng chính xác |
| TC-CORE-03 | Đánh dấu thông báo đã đọc | Cập nhật trạng thái |
| TC-CORE-04 | Xem nhật ký hoạt động | Chỉ người có quyền được truy cập |

### 6.6. Dashboard

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-DASH-01 | Truy cập dashboard quản trị | Hiển thị dữ liệu phù hợp |
| TC-DASH-02 | Truy cập dashboard giảng viên | Hiển thị dữ liệu theo phạm vi |
| TC-DASH-03 | Truy cập dashboard sinh viên | Hiển thị dữ liệu cá nhân phù hợp |

### 6.7. Analytics và xuất báo cáo

| Mã | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-ANA-01 | Truy vấn tổng quan | Trả về dữ liệu thống kê |
| TC-ANA-02 | Lọc theo học kỳ | Trả về dữ liệu phù hợp |
| TC-ANA-03 | Lọc theo lớp học phần | Trả về dữ liệu phù hợp |
| TC-ANA-04 | Lọc theo khoảng ngày | Trả về dữ liệu phù hợp |
| TC-ANA-05 | Phân trang danh sách | Trả về kết quả đúng |
| TC-ANA-06 | Xuất Excel | Tạo file Excel hợp lệ |
| TC-ANA-07 | Xuất PDF | Tạo file PDF hợp lệ |
| TC-ANA-08 | Truy cập dữ liệu ngoài phạm vi | Không làm lộ dữ liệu trái quyền |

Các kịch bản trên là danh sách kiểm thử chức năng đề xuất. Chỉ đánh dấu PASS sau khi thực hiện và xác nhận kết quả thực tế.

## 7. Kiểm thử API

Các nhóm API cần kiểm tra:

- `/api/attendance/`
- `/api/core/`
- `/api/analytics/`

Các nội dung cần xác minh:

1. HTTP method được hỗ trợ.
2. Authentication.
3. Permission.
4. Validation dữ liệu đầu vào.
5. Cấu trúc response.
6. HTTP status code.
7. Phân trang.
8. Giới hạn phạm vi dữ liệu.
9. Xử lý lỗi.
10. Tính toàn vẹn dữ liệu.

## 8. Kiểm thử cơ sở dữ liệu

Các nội dung cần kiểm tra:

- Migration được áp dụng thành công.
- Khóa ngoại và quan hệ dữ liệu hợp lệ.
- Không tạo dữ liệu tham chiếu không hợp lệ.
- Ràng buộc duy nhất được thực thi.
- Các thao tác cập nhật dữ liệu quan trọng đảm bảo tính nhất quán.
- Dữ liệu được lưu và truy vấn chính xác.

## 9. Kiểm thử cài đặt và khởi chạy

Thực hiện trên môi trường cài đặt mới:

1. Clone hoặc giải nén source code.
2. Tạo môi trường ảo.
3. Cài đặt dependencies.
4. Tạo file `.env`.
5. Chạy migration.
6. Tạo superuser.
7. Khởi chạy server.
8. Truy cập trang đăng nhập.
9. Kiểm tra trang quản trị.
10. Kiểm tra các chức năng chính.

Tiêu chí:

- Cài đặt không gặp lỗi chưa xử lý.
- Database được khởi tạo thành công.
- Server khởi động được.
- Các URL chính hoạt động.
- Người dùng có thể đăng nhập và truy cập chức năng theo quyền.

## 10. Tiêu chí nghiệm thu

Một bản phát hành chỉ được xem là đạt nghiệm thu khi đáp ứng các tiêu chí:

| Hạng mục | Tiêu chí |
|---|---|
| Cài đặt | Cài đặt thành công trên môi trường sạch |
| Django | `manage.py check` không có lỗi |
| Migration | Không có migration chưa được tạo |
| Automated tests | Tất cả test bắt buộc PASS |
| Ruff | Lint và format PASS |
| Dependencies | `pip check` không có lỗi |
| Authentication | Các luồng xác thực hoạt động đúng |
| Authorization | Không phát hiện lỗi truy cập trái quyền |
| Attendance | Nghiệp vụ điểm danh hoạt động đúng |
| Analytics | Thống kê và xuất báo cáo hoạt động đúng |
| Documentation | Tài liệu được cập nhật và nhất quán |

Không phát hành nếu còn lỗi nghiêm trọng ảnh hưởng đến bảo mật, dữ liệu hoặc chức năng cốt lõi.

## 11. Báo cáo kiểm thử

Mỗi lần nghiệm thu nên ghi nhận:

| Thông tin | Giá trị |
|---|---|
| Phiên bản | Điền phiên bản kiểm thử |
| Ngày kiểm thử | Điền ngày thực hiện |
| Người kiểm thử | Điền tên người thực hiện |
| Môi trường | Development / Production |
| Tổng số test | Điền kết quả thực tế |
| Số test PASS | Điền kết quả thực tế |
| Số test FAIL | Điền kết quả thực tế |
| Kết luận | PASS / FAIL |

### Lịch sử kiểm thử

Chỉ cập nhật số liệu sau khi chạy test thực tế.

| Ngày | Phiên bản | Kết quả | Ghi chú |
|---|---|---|---|
| Chưa cập nhật | Chưa cập nhật | Chưa cập nhật | Chưa có báo cáo nghiệm thu chính thức |

## 12. Kết luận

Tài liệu này là cơ sở tham khảo để kiểm tra chất lượng CampusFlow trước khi triển khai hoặc bàn giao source code.

Việc nghiệm thu cần dựa trên kết quả kiểm thử thực tế, không chỉ dựa trên việc các chức năng đã được lập trình.

---

**CampusFlow – Kiểm thử và nghiệm thu hệ thống.**
