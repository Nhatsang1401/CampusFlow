
# CampusFlow

## Hệ thống quản lý học tập và điểm danh thông minh

CampusFlow là ứng dụng web được xây dựng bằng Python, Django và Django REST Framework, hướng tới quản lý dữ liệu đào tạo, lớp học phần, lịch học và điểm danh.

Sản phẩm được thiết kế với giao diện và tài liệu tiếng Việt, phù hợp cho mục đích học tập, nghiên cứu và triển khai các dự án quản lý đào tạo.

---

## 1. Chức năng chính

### 1.1. Quản trị viên

- Quản lý tài khoản và trạng thái hoạt động.
- Quản lý khoa và lớp hành chính.
- Quản lý hồ sơ sinh viên và giảng viên.
- Quản lý học kỳ và học phần.
- Quản lý lớp học phần và đăng ký học phần.
- Quản lý phòng học và thời khóa biểu.
- Quản lý buổi học.
- Theo dõi nhật ký hoạt động.
- Theo dõi dashboard quản trị.

### 1.2. Giảng viên

- Truy cập dashboard giảng viên.
- Theo dõi các lớp học phần được phân công.
- Thực hiện nghiệp vụ điểm danh theo quyền được cấp.
- Theo dõi dữ liệu điểm danh.
- Xem thống kê điểm danh.
- Xuất báo cáo Excel và PDF.

### 1.3. Sinh viên

- Truy cập dashboard sinh viên.
- Theo dõi thông tin học tập.
- Theo dõi lớp học phần đã đăng ký.
- Điểm danh bằng mã QR trong phiên hợp lệ.
- Xem lịch sử điểm danh cá nhân.

### 1.4. Chức năng dùng chung

- Đăng nhập và đăng xuất.
- Quản lý hồ sơ cá nhân.
- Đổi mật khẩu.
- Hệ thống thông báo.
- Nhật ký hoạt động.
- REST API.
- Health Check.

---

## 2. Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ | Python 3.13 |
| Backend | Django 5.2 |
| REST API | Django REST Framework 3.16 |
| Database | SQLite, PostgreSQL |
| Frontend | HTML, CSS, JavaScript |
| Giao diện | Bootstrap |
| Excel | openpyxl |
| PDF | ReportLab |
| QR Code | qrcode |
| Testing | Pytest, pytest-django |
| Code quality | Ruff |

---

## 3. Yêu cầu môi trường

- Windows 10/11 hoặc hệ điều hành tương thích.
- Python 3.13.x.
- Git.
- Visual Studio Code.
- PostgreSQL nếu muốn sử dụng PostgreSQL thay cho SQLite.

---

## 4. Cài đặt dự án

### Bước 1. Clone source code

```powershell
git clone <REPOSITORY_URL>
cd CampusFlow
```

Thay `<REPOSITORY_URL>` bằng địa chỉ repository được cung cấp.

### Bước 2. Tạo môi trường ảo

```powershell
py -3.13 -m venv .venv
```

Kích hoạt môi trường:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Bước 3. Cài đặt dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements/development.txt
```

### Bước 4. Tạo file môi trường

```powershell
Copy-Item .env.example .env
```

Mở file `.env`, thay `SECRET_KEY` bằng khóa bí mật riêng.

### Bước 5. Khởi tạo database

```powershell
python manage.py migrate
```

Tạo tài khoản quản trị:

```powershell
python manage.py createsuperuser
```

### Bước 6. Chạy ứng dụng

```powershell
python manage.py runserver
```

Truy cập:

```text
http://127.0.0.1:8000/
```

Lưu ý: Không cần chạy `makemigrations` khi cài đặt thông thường. Source code đã có các migration cần thiết.

---

## 5. Các đường dẫn chính

| Chức năng | Đường dẫn |
|---|---|
| Trang chủ | `/` |
| Đăng nhập | `/tai-khoan/dang-nhap/` |
| Đăng xuất | `/tai-khoan/dang-xuat/` |
| Hồ sơ cá nhân | `/tai-khoan/ho-so/` |
| Admin Panel | `/quan-tri/` |
| Dashboard | `/dashboard/` |
| Dashboard giảng viên | `/dashboard/giang-vien/` |
| Dashboard sinh viên | `/dashboard/sinh-vien/` |
| Django Admin | `/admin/` |
| Attendance API | `/api/attendance/` |
| Core API | `/api/core/` |
| Analytics API | `/api/analytics/` |
| Health Check | `/health/` |

Lưu ý:

- `/quan-tri/` là giao diện quản trị riêng của CampusFlow.
- `/admin/` là Django Admin.

---

## 6. Analytics API

Các endpoint thống kê:

| Endpoint | Chức năng |
|---|---|
| `GET /api/analytics/summary/` | Tổng quan thống kê |
| `GET /api/analytics/course-sections/` | Thống kê theo lớp học phần |
| `GET /api/analytics/students/` | Thống kê theo sinh viên |
| `GET /api/analytics/export/excel/` | Xuất Excel |
| `GET /api/analytics/export/pdf/` | Xuất PDF |

Các bộ lọc:

- `term_id`: ID học kỳ.
- `course_section_id`: ID lớp học phần.
- `date_from`: Ngày bắt đầu.
- `date_to`: Ngày kết thúc.

API có phân trang với mặc định 20 bản ghi/trang và tối đa 100 bản ghi/trang.

Phạm vi dữ liệu được xác định theo tài khoản đăng nhập. Người dùng không được tự chỉ định ID hồ sơ giảng viên hoặc sinh viên để truy cập dữ liệu ngoài quyền hạn.

### Lưu ý xuất PDF

Source hiện sử dụng font Arial từ thư mục Fonts của Windows:

```text
C:\Windows\Fonts
```

Cần có:

- `arial.ttf`
- `arialbd.ttf`

Nếu triển khai trên Linux hoặc container, cần điều chỉnh đường dẫn font trong source.

---

## 7. Kiểm thử dự án

Chạy các lệnh:

```powershell
python manage.py check

python -m pip check

python -m pytest -q

ruff check .

ruff format --check .

python manage.py makemigrations --check --dry-run
```

Nếu không kích hoạt môi trường ảo, sử dụng:

```powershell
.\.venv\Scripts\python.exe
```

thay cho `python`.

---

## 8. Cấu trúc dự án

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
│
├── docs/
│
├── requirements/
│
├── static/
│
├── templates/
│
├── tests/
│
├── .env.example
├── manage.py
├── requirements.txt
├── requirements-lock.txt
├── pyproject.toml
└── README.md
```

---

## 9. Dữ liệu demo

CampusFlow cung cấp management command để tạo dữ liệu mẫu phục vụ kiểm thử và trình diễn.

### 9.1. Tạo dữ liệu demo

Chạy lệnh:

```powershell
python manage.py seed_demo_data
```

Command tạo dữ liệu mẫu cho các nhóm:

- Khoa và lớp hành chính.
- Tài khoản, hồ sơ giảng viên và sinh viên.
- Học kỳ, học phần và lớp học phần.
- Đăng ký học phần.
- Phòng học, thời khóa biểu và buổi học.
- Dữ liệu điểm danh lịch sử.
- Thông báo và nhật ký hoạt động.

### 9.2. Chạy lại command

Command hỗ trợ chạy lại để bổ sung hoặc cập nhật dữ liệu demo mà không tạo trùng các bản ghi đã được quản lý.

```powershell
python manage.py seed_demo_data
```

Không sử dụng dữ liệu demo để thay thế dữ liệu nghiệp vụ thực tế.

### 9.3. Tạo phiên QR demo

Có thể sử dụng tùy chọn `--open-qr` để tạo một phiên điểm danh QR ngắn hạn:

```powershell
python manage.py seed_demo_data --open-qr
```

Command hiển thị token QR trong kết quả thực thi. Token chỉ được hiển thị tại thời điểm tạo và không thể khôi phục từ database.

Không chia sẻ token này công khai. Không sử dụng phiên QR demo trong môi trường production.

### 9.4. Tài khoản demo

Command tạo tài khoản demo theo cấu hình trong source code. Mật khẩu demo chỉ được thiết lập khi tài khoản mới được tạo.

Nếu tài khoản đã tồn tại, command không tự động thay đổi mật khẩu của tài khoản đó.

Chỉ sử dụng tài khoản demo trên môi trường development hoặc môi trường trình diễn riêng biệt.

### 9.5. Lưu ý

- Không chạy command trên production.
- Không sử dụng dữ liệu cá nhân thật làm dữ liệu demo.
- Có thể xóa database development và tạo lại dữ liệu khi cần, nhưng phải sao lưu trước nếu database có dữ liệu cần giữ lại.
- Command kiểm tra môi trường trước khi thực hiện để hạn chế việc chạy nhầm trên production.

## 10. Bảo mật

- Không commit file `.env`.
- Không công khai SECRET_KEY.
- Không đưa database cá nhân vào repository.
- Không sử dụng `DEBUG=True` trên production.
- Cấu hình `ALLOWED_HOSTS` phù hợp.
- Sử dụng HTTPS khi triển khai public.
- Sao lưu database định kỳ.
- Kiểm tra quyền truy cập trước khi triển khai.

---

## 11. Giấy phép

Điều khoản sử dụng source code được quy định trong file `LICENSE` đi kèm.

Người sử dụng cần đọc kỹ quyền sử dụng, chỉnh sửa và giới hạn phân phối lại source code.

---

## 12. Tài liệu dự án

| Tài liệu | Đường dẫn |
|---|---|
| Hướng dẫn cài đặt | `docs/HUONG_DAN_CAI_DAT.md` |
| Hướng dẫn cấu hình | `docs/HUONG_DAN_CAU_HINH.md` |
| Hướng dẫn sử dụng | `docs/HUONG_DAN_SU_DUNG.md` |
| Kiến trúc hệ thống | `docs/KIEN_TRUC_HE_THONG.md` |
| Kiểm thử nghiệm thu | `docs/KIEM_THU_CHAP_NHAN.md` |
| Lịch sử thay đổi | `CHANGELOG.md` |
| Giấy phép | `LICENSE` |

---

## 13. Trạng thái dự án

**Tên dự án:** CampusFlow

**Phiên bản mục tiêu:** 1.0.0

**Nền tảng:** Python / Django

**Ngôn ngữ giao diện:** Tiếng Việt

**Trạng thái:** Chuẩn bị hoàn thiện tài liệu và nghiệm thu phát hành.
