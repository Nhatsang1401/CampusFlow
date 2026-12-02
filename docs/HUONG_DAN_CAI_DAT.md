
# HƯỚNG DẪN CÀI ĐẶT CAMPUSFLOW

## 1. Giới thiệu

Tài liệu này hướng dẫn cài đặt và khởi chạy CampusFlow trên Windows 10/11.

CampusFlow được phát triển bằng Python và Django, sử dụng SQLite mặc định và hỗ trợ PostgreSQL.

## 2. Yêu cầu hệ thống

| Thành phần | Yêu cầu |
|---|---|
| Hệ điều hành | Windows 10/11 |
| Python | 3.13.x |
| Django | 5.2.x |
| Git | Phiên bản phù hợp |
| IDE | Visual Studio Code |
| Database | SQLite hoặc PostgreSQL |

Khuyến nghị sử dụng Python 3.13 để tương thích với môi trường phát triển của dự án.

## 3. Chuẩn bị source code

### 3.1. Clone repository

Mở PowerShell và chạy:

```powershell
git clone <REPOSITORY_URL>
```

Di chuyển vào thư mục dự án:

```powershell
cd CampusFlow
```

Thay `<REPOSITORY_URL>` bằng địa chỉ repository được cung cấp.

Nếu nhận source code dưới dạng ZIP, giải nén và mở terminal tại thư mục chứa file `manage.py`.

### 3.2. Kiểm tra Python

```powershell
py --version
```

Kết quả mong đợi:

```text
Python 3.13.x
```

Nếu chưa có Python, cài đặt Python 3.13 trước khi tiếp tục.

## 4. Tạo môi trường ảo

Môi trường ảo giúp tách biệt dependencies của CampusFlow khỏi Python toàn hệ thống.

Tạo môi trường:

```powershell
py -3.13 -m venv .venv
```

Kích hoạt:

```powershell
.\.venv\Scripts\Activate.ps1
```

Sau khi kích hoạt thành công, terminal sẽ hiển thị tiền tố:

```text
(.venv)
```

Kiểm tra Python đang sử dụng:

```powershell
python --version
```

### Lưu ý

Nếu PowerShell không cho phép kích hoạt môi trường ảo, có thể sử dụng trực tiếp Python bên trong `.venv`:

```powershell
.\.venv\Scripts\python.exe --version
```

Không cần cài Django vào Python toàn hệ thống.

## 5. Cài đặt dependencies

### 5.1. Nâng cấp pip

```powershell
python -m pip install --upgrade pip
```

### 5.2. Cài dependencies phục vụ phát triển

```powershell
python -m pip install -r requirements/development.txt
```

File `development.txt` bao gồm dependencies chính và các công cụ phục vụ kiểm thử, kiểm tra chất lượng mã nguồn.

### 5.3. Cài dependencies chỉ để chạy ứng dụng

Nếu không có nhu cầu chạy test hoặc kiểm tra code:

```powershell
python -m pip install -r requirements/base.txt
```

### 5.4. Kiểm tra dependencies

```powershell
python -m pip check
```

Kết quả mong đợi:

```text
No broken requirements found.
```

## 6. Cấu hình môi trường

Tại thư mục gốc dự án, tạo file `.env` từ file mẫu:

```powershell
Copy-Item .env.example .env
```

Mở file `.env` bằng VS Code.

Tìm dòng:

```dotenv
SECRET_KEY=replace-this-with-a-generated-secret-key
```

Thay bằng SECRET_KEY riêng.

Không chia sẻ SECRET_KEY và không đưa file `.env` lên GitHub.

Các cấu hình database và môi trường được trình bày chi tiết trong:

`docs/HUONG_DAN_CAU_HINH.md`

## 7. Khởi tạo database

CampusFlow sử dụng SQLite mặc định.

Tại thư mục gốc dự án, chạy:

```powershell
python manage.py migrate
```

Django sẽ áp dụng các migration đã có để tạo cấu trúc database.

### Lưu ý

Không cần chạy:

```powershell
python manage.py makemigrations
```

khi cài đặt source code thông thường.

Chỉ tạo migration khi có thay đổi model và thực hiện trong quá trình phát triển.

## 8. Tạo tài khoản quản trị

Chạy lệnh:

```powershell
python manage.py createsuperuser
```

Nhập lần lượt:

- Username.
- Email.
- Password.
- Xác nhận password.

Tài khoản superuser có quyền quản trị Django và có thể truy cập các chức năng quản trị được giới hạn cho superuser trong CampusFlow.

Bảo mật thông tin đăng nhập và không sử dụng mật khẩu mặc định.

## 9. Kiểm tra hệ thống

Chạy:

```powershell
python manage.py check
```

Kết quả mong đợi:

```text
System check identified no issues (0 silenced).
```

Kiểm tra dependencies:

```powershell
python -m pip check
```

## 10. Khởi chạy CampusFlow

Chạy server:

```powershell
python manage.py runserver
```

Nếu khởi động thành công, terminal hiển thị địa chỉ local server.

Mở trình duyệt:

```text
http://127.0.0.1:8000/
```

## 11. Các đường dẫn quan trọng

| Chức năng | Đường dẫn |
|---|---|
| Trang chủ | `/` |
| Đăng nhập | `/tai-khoan/dang-nhap/` |
| Admin Panel | `/quan-tri/` |
| Django Admin | `/admin/` |
| Dashboard | `/dashboard/` |
| Dashboard giảng viên | `/dashboard/giang-vien/` |
| Dashboard sinh viên | `/dashboard/sinh-vien/` |
| Health Check | `/health/` |

## 12. Dừng server

Trong terminal đang chạy Django, nhấn:

```text
Ctrl + C
```

Để thoát môi trường ảo:

```powershell
deactivate
```

## 13. Xử lý lỗi thường gặp

### Lỗi 1: No module named django

Nguyên nhân thường gặp: đang sử dụng Python toàn hệ thống thay vì Python trong môi trường ảo.

Kiểm tra:

```powershell
.\.venv\Scripts\python.exe -m django --version
```

Nếu chưa có Django, cài dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements/development.txt
```

### Lỗi 2: Could not open requirements file

Kiểm tra terminal đang đứng tại thư mục gốc CampusFlow.

```powershell
Get-Location
Get-ChildItem
```

Phải nhìn thấy file `manage.py` và thư mục `requirements`.

### Lỗi 3: Database migration error

Kiểm tra cấu hình database trong `.env`.

Sau đó:

```powershell
python manage.py migrate
```

Không xóa database đang có dữ liệu quan trọng để xử lý lỗi.

### Lỗi 4: Port 8000 đã được sử dụng

Có thể chạy Django bằng port khác:

```powershell
python manage.py runserver 8001
```

Truy cập:

```text
http://127.0.0.1:8001/
```

## 14. Hoàn tất cài đặt

Sau khi hoàn thành các bước trên, CampusFlow đã sẵn sàng chạy trong môi trường local.

Các bước tiếp theo:

1. Đăng nhập bằng tài khoản được cấp.
2. Thiết lập dữ liệu đào tạo.
3. Tạo tài khoản giảng viên và sinh viên.
4. Thiết lập học kỳ, học phần và lịch học.
5. Kiểm tra các chức năng điểm danh.

Tham khảo thêm:

- `README.md`
- `docs/HUONG_DAN_CAU_HINH.md`
- `docs/HUONG_DAN_SU_DUNG.md`
