
# KIẾN TRÚC HỆ THỐNG CAMPUSFLOW

## 1. Tổng quan

CampusFlow là hệ thống quản lý hoạt động học tập được phát triển bằng Python và Django.

Hệ thống được thiết kế theo hướng phân chia chức năng thành các Django applications độc lập, giúp mã nguồn dễ bảo trì, mở rộng và kiểm thử.

Các chức năng nghiệp vụ chính:

- Quản lý tài khoản và phân quyền.
- Quản lý dữ liệu đào tạo.
- Quản lý điểm danh.
- Quản lý thông báo và nhật ký hoạt động.
- Dashboard theo vai trò.
- Thống kê và xuất báo cáo.

## 2. Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ lập trình | Python 3.13 |
| Backend Framework | Django 5.2 |
| REST API | Django REST Framework |
| Database mặc định | SQLite |
| Database hỗ trợ | PostgreSQL |
| Database driver | psycopg |
| Kiểm thử | pytest, pytest-django |
| Code quality | Ruff |
| Xuất Excel | openpyxl |
| Xuất PDF | ReportLab |
| Mã QR | qrcode |
| Quản lý cấu hình | python-dotenv |

Phiên bản thư viện cụ thể được quản lý trong các file requirements của dự án.

## 3. Kiến trúc tổng thể

CampusFlow được tổ chức theo mô hình Django modular monolith.

Các module nghiệp vụ được tách thành những Django applications nhưng cùng hoạt động trong một dự án Django.

```text
                    NGƯỜI DÙNG
                         |
                         v
                 GIAO DIỆN HỆ THỐNG
                         |
                         v
                  DJANGO URL ROUTING
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
         Accounts     Dashboards    Admin Panel
             |           |           |
             +-----------+-----------+
                         |
                         v
                 NGHIỆP VỤ HỆ THỐNG
                         |
       +-----------------+------------------+
       |                 |                  |
       v                 v                  v
   Academics         Attendance            Core
       |                 |                  |
       +-----------------+------------------+
                         |
                         v
                 ANALYTICS / REPORTS
                         |
                         v
                    DATABASE
                         |
                 +-------+-------+
                 |               |
                 v               v
               SQLite        PostgreSQL
```

Sơ đồ trên mô tả các nhóm thành phần ở mức tổng quan, không phải sơ đồ triển khai hạ tầng thực tế.

## 4. Cấu trúc source code

Cấu trúc chính của dự án:

```text
CampusFlow/
│
├── apps/
│   ├── accounts/
│   ├── academics/
│   ├── attendance/
│   ├── core/
│   └── dashboards/
│
├── config/
│   └── settings/
│       ├── base.py
│       ├── development.py
│       └── production.py
│
├── docs/
│
├── requirements/
│   ├── base.txt
│   └── development.txt
│
├── tests/
│
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

Cấu trúc chi tiết của từng ứng dụng có thể được mở rộng theo source code thực tế.

## 5. Các Django applications

### 5.1. Accounts

Ứng dụng `accounts` quản lý tài khoản và xác thực người dùng.

Các chức năng chính:

- Đăng nhập.
- Đăng xuất.
- Quản lý hồ sơ cá nhân.
- Chỉnh sửa hồ sơ.
- Đổi mật khẩu.
- Quản lý vai trò người dùng.

Hệ thống sử dụng custom user model:

```python
apps.accounts.models.User
```

Các vai trò nghiệp vụ:

- Student.
- Lecturer.

Superuser được sử dụng cho hoạt động quản trị hệ thống.

### 5.2. Academics

Ứng dụng `academics` quản lý dữ liệu đào tạo.

Các nhóm dữ liệu nghiệp vụ:

- Faculty: Khoa.
- Class: Lớp học.
- Student: Hồ sơ sinh viên.
- Lecturer: Hồ sơ giảng viên.
- Academic Status: Trạng thái học tập.
- Term: Học kỳ.
- Course: Học phần.
- Course Section: Lớp học phần.
- Enrollment: Đăng ký học phần.
- Classroom: Phòng học.
- Timetable: Thời khóa biểu.
- Class Session: Buổi học.

Ứng dụng này cung cấp dữ liệu nền tảng cho các chức năng điểm danh và thống kê.

### 5.3. Attendance

Ứng dụng `attendance` quản lý nghiệp vụ điểm danh.

Các chức năng chính:

- Tạo phiên điểm danh.
- Xem danh sách phiên điểm danh.
- Xem chi tiết phiên điểm danh.
- Đóng phiên điểm danh.
- Thực hiện check-in.
- Theo dõi lịch sử điểm danh cá nhân.

Các endpoint được tổ chức dưới:

```text
/api/attendance/
```

Nghiệp vụ điểm danh cần kiểm tra quyền người dùng, trạng thái phiên và điều kiện tham gia trước khi ghi nhận dữ liệu.

### 5.4. Core

Ứng dụng `core` chứa các chức năng dùng chung.

Các nhóm chức năng:

- Thông báo.
- Theo dõi số lượng thông báo chưa đọc.
- Đánh dấu thông báo đã đọc.
- Nhật ký hoạt động.
- Các thành phần hỗ trợ nghiệp vụ chung.

Các API được tổ chức dưới:

```text
/api/core/
```

### 5.5. Dashboards

Ứng dụng `dashboards` cung cấp các trang tổng quan theo vai trò.

Các dashboard chính:

| Dashboard | Đối tượng |
|---|---|
| Admin | Quản trị viên |
| Lecturer | Giảng viên |
| Student | Sinh viên |

Các đường dẫn:

```text
/dashboard/
/dashboard/admin/
/dashboard/giang-vien/
/dashboard/sinh-vien/
```

Thông tin hiển thị được giới hạn theo vai trò và phạm vi dữ liệu được phép truy cập.

## 6. Kiến trúc API

Các nhóm API chính:

| Nhóm API | Prefix |
|---|---|
| Attendance | `/api/attendance/` |
| Core | `/api/core/` |
| Analytics | `/api/analytics/` |

### 6.1. Analytics API

Các endpoint thống kê:

```text
GET /api/analytics/summary/
GET /api/analytics/course-sections/
GET /api/analytics/students/
GET /api/analytics/export/excel/
GET /api/analytics/export/pdf/
```

Các bộ lọc được hỗ trợ:

- `term_id`
- `course_section_id`
- `date_from`
- `date_to`

API có phân trang đối với những kết quả dạng danh sách.

Phạm vi dữ liệu được xác định theo quyền người dùng trên server. Không sử dụng dữ liệu ID do client gửi lên để thay thế việc kiểm tra quyền truy cập.

### 6.2. Quy trình xử lý API

Quy trình tổng quát:

1. Client gửi HTTP request.
2. Django URL routing xác định endpoint.
3. Authentication xác định người dùng.
4. Permission kiểm tra quyền truy cập.
5. View hoặc service xử lý nghiệp vụ.
6. ORM truy vấn hoặc cập nhật database.
7. Serializer định dạng dữ liệu nếu endpoint sử dụng DRF.
8. Server trả HTTP response.

## 7. Kiến trúc dữ liệu

CampusFlow sử dụng Django ORM để quản lý dữ liệu.

Các nhóm dữ liệu chính:

```text
USER
 |
 +---- STUDENT PROFILE
 |
 +---- LECTURER PROFILE

FACULTY
 |
 +---- CLASS
 |
 +---- STUDENT

TERM
 |
 +---- COURSE SECTION
          |
          +---- COURSE
          |
          +---- ENROLLMENT
          |
          +---- TIMETABLE
          |
          +---- CLASS SESSION
                       |
                       +---- ATTENDANCE SESSION
                                  |
                                  +---- ATTENDANCE RECORD
```

Sơ đồ trên mô tả quan hệ nghiệp vụ ở mức khái quát. Tên bảng, khóa ngoại và cardinality chính xác cần đối chiếu với các model và migration thực tế.

## 8. Phân quyền và bảo mật

CampusFlow áp dụng xác thực và phân quyền ở phía server.

### 8.1. Authentication

Xác định người dùng đã đăng nhập và danh tính tài khoản.

### 8.2. Authorization

Kiểm tra người dùng có quyền thực hiện chức năng được yêu cầu hay không.

Các nhóm quyền:

| Nhóm | Phạm vi |
|---|---|
| Superuser | Quản trị hệ thống |
| Lecturer | Nghiệp vụ giảng viên theo phạm vi được phép |
| Student | Nghiệp vụ sinh viên theo phạm vi được phép |

### 8.3. Nguyên tắc bảo mật

- Kiểm tra quyền tại server.
- Không tin tưởng ID hoặc dữ liệu phân quyền do client cung cấp.
- Giới hạn dữ liệu trả về theo người dùng.
- Không để lộ SECRET_KEY và thông tin database.
- Sử dụng CSRF protection phù hợp với các request dùng session authentication.
- Kiểm tra dữ liệu đầu vào.
- Hạn chế quyền truy cập vào các chức năng quản trị.

## 9. Quy trình điểm danh tổng quát

Quy trình nghiệp vụ điểm danh:

```text
Giảng viên
    |
    v
Tạo phiên điểm danh
    |
    v
Phiên điểm danh được mở
    |
    v
Sinh viên thực hiện check-in
    |
    v
Server kiểm tra điều kiện
    |
    v
Ghi nhận kết quả điểm danh
    |
    v
Giảng viên đóng phiên
    |
    v
Theo dõi dữ liệu điểm danh
```

Các bước kiểm tra thực tế phụ thuộc vào logic nghiệp vụ được triển khai trong ứng dụng `attendance`.

## 10. Kiểm thử và chất lượng mã nguồn

CampusFlow sử dụng:

- pytest.
- pytest-django.
- Ruff.

Các lệnh kiểm thử:

```powershell
python -m pytest
```

Kiểm tra Django:

```powershell
python manage.py check
```

Kiểm tra migration:

```powershell
python manage.py makemigrations --check --dry-run
```

Kiểm tra code:

```powershell
ruff check .
ruff format --check .
```

Kiểm tra dependencies:

```powershell
python -m pip check
```

## 11. Cấu hình và triển khai

Cấu hình dự án được quản lý trong:

```text
config/settings/
```

Các môi trường:

- Development.
- Production.

Biến môi trường được cấu hình thông qua `.env`.

Database:

- SQLite.
- PostgreSQL.

Các bước cài đặt và cấu hình chi tiết được trình bày trong:

- `docs/HUONG_DAN_CAI_DAT.md`
- `docs/HUONG_DAN_CAU_HINH.md`

## 12. Khả năng mở rộng

Kiến trúc modular monolith cho phép bổ sung chức năng theo từng Django application.

Một số hướng mở rộng có thể xem xét:

- Tích hợp dịch vụ gửi email.
- Tích hợp thông báo thời gian thực.
- Mở rộng báo cáo và phân tích dữ liệu.
- Bổ sung API cho ứng dụng mobile.
- Tích hợp dịch vụ lưu trữ file.
- Mở rộng khả năng triển khai trên máy chủ.

Các chức năng trên là định hướng phát triển, không mặc định đã có trong phiên bản hiện tại.

## 13. Kết luận

CampusFlow được tổ chức thành các module Django có trách nhiệm riêng biệt.

Kiến trúc này hướng đến:

- Dễ đọc và bảo trì.
- Tách biệt nghiệp vụ.
- Có khả năng kiểm thử.
- Kiểm soát quyền truy cập.
- Thuận lợi cho việc mở rộng.

Khi phát triển thêm chức năng, cần duy trì nguyên tắc phân tách trách nhiệm và kiểm thử các nghiệp vụ liên quan.

---

**CampusFlow – Kiến trúc hệ thống và tài liệu kỹ thuật.**
