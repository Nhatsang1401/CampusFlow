
# HƯỚNG DẪN CẤU HÌNH CAMPUSFLOW

## 1. Giới thiệu

Tài liệu này hướng dẫn cấu hình CampusFlow sau khi cài đặt source code.

Các nội dung chính:

- Cấu hình biến môi trường `.env`.
- Cấu hình Django Development và Production.
- Cấu hình SQLite.
- Cấu hình PostgreSQL.
- Bảo mật thông tin và kiểm tra cấu hình.

## 2. Cấu hình file môi trường

CampusFlow sử dụng file `.env` để quản lý các thông tin cấu hình môi trường.

Tại thư mục gốc dự án, sao chép file mẫu:

```powershell
Copy-Item .env.example .env
```

Mở file `.env` bằng VS Code.

### 2.1. Các biến môi trường

Các biến dưới đây là những cấu hình cần kiểm tra trong file `.env.example` thực tế của dự án.

| Biến | Ý nghĩa |
|---|---|
| `APP_VERSION` | Phiên bản ứng dụng |
| `APP_ENV` | Môi trường chạy |
| `DEBUG` | Bật/tắt chế độ debug |
| `SECRET_KEY` | Khóa bí mật Django |
| `ALLOWED_HOSTS` | Danh sách hostname được phép |
| `DB_ENGINE` | Loại database được sử dụng |

Không tự ý thêm các biến database khác nếu chúng không được khai báo và hỗ trợ trong `config/settings/base.py`.

### 2.2. Cấu hình Development

Môi trường Development dùng trong quá trình phát triển và kiểm thử.

Ví dụ:

```dotenv
APP_ENV=development
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=sqlite
```

Giữ các biến khác theo cấu trúc của `.env.example` và thay `SECRET_KEY` bằng khóa riêng.

### 2.3. Cấu hình Production

Khi triển khai ứng dụng lên máy chủ, cần sử dụng cấu hình Production.

Các nguyên tắc:

- `DEBUG=False`.
- Sử dụng `SECRET_KEY` riêng, có độ bảo mật cao.
- Chỉ khai báo hostname thực tế trong `ALLOWED_HOSTS`.
- Không sử dụng mật khẩu database mặc định.
- Không đưa file `.env` lên GitHub.
- Sử dụng HTTPS khi triển khai công khai.

Ví dụ giá trị cần điều chỉnh:

```dotenv
APP_ENV=production
DEBUG=False
ALLOWED_HOSTS=your-domain.com
```

Thay `your-domain.com` bằng domain thực tế.

Lưu ý: cấu hình Production cần được đối chiếu với `config/settings/production.py` trước khi triển khai.

## 3. Cấu hình Django Settings

CampusFlow tổ chức cấu hình Django trong thư mục:

```text
config/settings/
├── base.py
├── development.py
└── production.py
```

### 3.1. base.py

Chứa cấu hình dùng chung:

- Ứng dụng Django.
- Middleware.
- Database mặc định.
- Authentication.
- Ngôn ngữ và múi giờ.
- Cấu hình REST Framework.
- Các thiết lập dùng chung khác.

### 3.2. development.py

Dùng cho môi trường phát triển local.

Khởi chạy:

```powershell
python manage.py runserver
```

### 3.3. production.py

Dùng cho môi trường triển khai thực tế.

Không nên sử dụng cấu hình Development cho máy chủ Production.

## 4. Cấu hình SQLite

SQLite là database mặc định của CampusFlow.

Để sử dụng SQLite:

```dotenv
DB_ENGINE=sqlite
```

Sau đó chạy:

```powershell
python manage.py migrate
```

SQLite phù hợp với:

- Chạy thử source code.
- Phát triển local.
- Demo và kiểm thử.
- Các hệ thống có quy mô dữ liệu nhỏ hoặc vừa, tùy tải thực tế.

Không cần cài đặt database server riêng khi sử dụng SQLite.

## 5. Cấu hình PostgreSQL

CampusFlow hỗ trợ PostgreSQL thông qua dependency `psycopg[binary]`.

### 5.1. Cài đặt PostgreSQL

Cài đặt PostgreSQL phù hợp với hệ điều hành.

Trong quá trình cài đặt, ghi nhớ:

- Tên database.
- Username.
- Password.
- Port.
- Host.

Giá trị port mặc định thường là `5432`, trừ khi người quản trị thay đổi.

### 5.2. Cài Python dependencies

Trong môi trường ảo của dự án:

```powershell
python -m pip install "psycopg[binary]"
```

Hoặc cài toàn bộ dependencies:

```powershell
python -m pip install -r requirements/base.txt
```

### 5.3. Cấu hình database

Trước khi sử dụng PostgreSQL, kiểm tra cách `config/settings/base.py` đọc biến môi trường và xây dựng `DATABASES`.

Chỉ sử dụng các tên biến môi trường mà source code hiện tại thực sự hỗ trợ.

Không tự đặt các biến như `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` hoặc `DB_PORT` nếu code chưa đọc chúng.

### 5.4. Khởi tạo database

Sau khi cấu hình PostgreSQL đúng trong settings:

```powershell
python manage.py check
python manage.py migrate
```

Nếu migration thành công, Django đã tạo các bảng cần thiết trong database được cấu hình.

### 5.5. Lưu ý khi chuyển database

SQLite và PostgreSQL là hai database độc lập.

Chạy migration trên PostgreSQL không tự động chuyển dữ liệu từ SQLite sang PostgreSQL.

Nếu cần chuyển dữ liệu, hãy thực hiện quy trình backup, export và import phù hợp. Luôn sao lưu dữ liệu trước khi chuyển đổi.

## 6. Cấu hình tài khoản và phân quyền

CampusFlow sử dụng custom user model:

```text
accounts.User
```

Các vai trò nghiệp vụ:

- Student: sinh viên.
- Lecturer: giảng viên.
- Superuser: tài khoản quản trị hệ thống.

Tạo tài khoản quản trị:

```powershell
python manage.py createsuperuser
```

Không tự gán quyền quản trị cho tài khoản người dùng thông thường.

## 7. Cấu hình môi trường chạy

### Development

Dùng trong quá trình phát triển:

```powershell
python manage.py runserver
```

### Production

Khi triển khai Production:

1. Thiết lập biến môi trường an toàn.
2. Đặt `DEBUG=False`.
3. Cấu hình domain hợp lệ.
4. Cấu hình database Production.
5. Chạy migration.
6. Chạy kiểm tra Django.
7. Cấu hình static files và web server theo môi trường triển khai.

Không sử dụng Django development server làm máy chủ Production.

## 8. Kiểm tra cấu hình

Sau khi chỉnh sửa `.env`, chạy:

```powershell
python manage.py check
```

Kiểm tra migration:

```powershell
python manage.py makemigrations --check --dry-run
```

Kiểm tra dependencies:

```powershell
python -m pip check
```

Nếu các lệnh hoàn thành mà không có lỗi, cấu hình cơ bản đã sẵn sàng.

## 9. Bảo mật

Các nguyên tắc bắt buộc:

- Không commit file `.env`.
- Không chia sẻ `SECRET_KEY`.
- Không đưa mật khẩu database lên repository.
- Không bật `DEBUG=True` trên Production.
- Giới hạn `ALLOWED_HOSTS`.
- Sử dụng tài khoản database có quyền tối thiểu cần thiết.
- Sao lưu database định kỳ.
- Không đưa dữ liệu cá nhân thật vào môi trường demo công khai.

## 10. Tài liệu liên quan

- `README.md`
- `docs/HUONG_DAN_CAI_DAT.md`
- `docs/HUONG_DAN_SU_DUNG.md`
- `docs/KIEN_TRUC_HE_THONG.md`

---

**Lưu ý:** Tên biến môi trường và hành vi cấu hình phải khớp với source code thực tế. Khi tùy chỉnh cấu hình, hãy kiểm tra `config/settings/base.py`, `development.py`, `production.py` và `.env.example`.
