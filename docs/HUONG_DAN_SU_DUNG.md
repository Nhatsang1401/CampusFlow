
# HƯỚNG DẪN SỬ DỤNG CAMPUSFLOW

## 1. Giới thiệu

CampusFlow là hệ thống quản lý hoạt động học tập dành cho môi trường đại học và cao đẳng.

Hệ thống hỗ trợ quản lý thông tin học tập, lớp học, học phần, lịch học, điểm danh và thống kê dữ liệu.

Tài liệu này hướng dẫn các nhóm người dùng sử dụng những chức năng chính của CampusFlow.

## 2. Truy cập hệ thống

Sau khi khởi động ứng dụng thành công, truy cập:

- Địa chỉ local: http://127.0.0.1:8000/
- Trang đăng nhập: http://127.0.0.1:8000/tai-khoan/dang-nhap/
- Trang quản trị Django: http://127.0.0.1:8000/admin/

Người dùng cần có tài khoản hợp lệ để đăng nhập và sử dụng các chức năng tương ứng với quyền được cấp.

## 3. Các nhóm người dùng

CampusFlow hỗ trợ các nhóm quyền chính:

| Nhóm người dùng | Vai trò |
|---|---|
| Quản trị viên | Quản lý và giám sát hệ thống |
| Giảng viên | Quản lý hoạt động giảng dạy và điểm danh |
| Sinh viên | Theo dõi thông tin học tập và điểm danh |

Tài khoản superuser có quyền quản trị hệ thống.

## 4. Hướng dẫn dành cho quản trị viên

### 4.1. Đăng nhập

1. Truy cập trang đăng nhập.
2. Nhập thông tin tài khoản quản trị.
3. Nhấn nút đăng nhập.
4. Sau khi xác thực thành công, truy cập khu vực quản trị.

### 4.2. Trang quản trị

Đường dẫn:

```text
/quan-tri/
```

Khu vực quản trị cung cấp các nhóm chức năng quản lý dữ liệu:

- Tài khoản người dùng.
- Khoa.
- Lớp học.
- Sinh viên.
- Giảng viên.
- Trạng thái học tập.
- Học kỳ.
- Học phần.
- Lớp học phần.
- Đăng ký học phần.
- Phòng học.
- Thời khóa biểu.
- Buổi học.
- Nhật ký hoạt động.

Quản trị viên cần kiểm tra dữ liệu trước khi tạo, chỉnh sửa hoặc xóa để tránh ảnh hưởng đến các dữ liệu liên quan.

### 4.3. Quản lý tài khoản

Quản trị viên có thể quản lý tài khoản theo quyền được cấp trong hệ thống.

Các thông tin tài khoản cần được kiểm tra trước khi lưu:

- Thông tin định danh.
- Thông tin liên hệ.
- Vai trò người dùng.
- Trạng thái tài khoản.
- Hồ sơ sinh viên hoặc giảng viên tương ứng.

Không sử dụng chung tài khoản quản trị cho nhiều người.

### 4.4. Quản lý dữ liệu đào tạo

Quản trị viên thực hiện quản lý các dữ liệu nền tảng:

1. Khoa.
2. Lớp học.
3. Sinh viên.
4. Giảng viên.
5. Học kỳ.
6. Học phần.
7. Lớp học phần.
8. Đăng ký học phần.
9. Phòng học.
10. Thời khóa biểu.

Nên tạo dữ liệu theo thứ tự phù hợp với các mối quan hệ giữa những đối tượng.

### 4.5. Theo dõi nhật ký hoạt động

Nhật ký hoạt động giúp theo dõi các thao tác được hệ thống ghi nhận.

Quản trị viên có thể sử dụng chức năng này để hỗ trợ kiểm tra và truy vết hoạt động khi cần thiết.

## 5. Hướng dẫn dành cho giảng viên

### 5.1. Đăng nhập

1. Truy cập trang đăng nhập.
2. Nhập tài khoản giảng viên.
3. Nhấn đăng nhập.
4. Truy cập trang dành cho giảng viên.

Đường dẫn dashboard:

```text
/dashboard/giang-vien/
```

### 5.2. Theo dõi thông tin giảng dạy

Giảng viên sử dụng dashboard để theo dõi thông tin liên quan đến hoạt động giảng dạy được hệ thống cung cấp.

Thông tin hiển thị phụ thuộc vào dữ liệu và quyền truy cập của tài khoản.

### 5.3. Quản lý điểm danh

CampusFlow cung cấp các chức năng liên quan đến phiên điểm danh:

- Danh sách phiên điểm danh.
- Tạo phiên điểm danh.
- Xem chi tiết phiên điểm danh.
- Đóng phiên điểm danh.

Các chức năng API điểm danh được tổ chức tại:

```text
/api/attendance/
```

Giảng viên cần kiểm tra đúng lớp học phần và buổi học trước khi tạo phiên điểm danh.

### 5.4. Theo dõi thống kê

Hệ thống có API thống kê dành cho các nghiệp vụ phân tích dữ liệu.

Các endpoint:

```text
/api/analytics/summary/
/api/analytics/course-sections/
/api/analytics/students/
/api/analytics/export/excel/
/api/analytics/export/pdf/
```

Phạm vi dữ liệu phụ thuộc vào quyền của tài khoản giảng viên.

## 6. Hướng dẫn dành cho sinh viên

### 6.1. Đăng nhập

1. Truy cập trang đăng nhập.
2. Nhập thông tin tài khoản sinh viên.
3. Nhấn đăng nhập.
4. Truy cập dashboard sinh viên.

Đường dẫn dashboard:

```text
/dashboard/sinh-vien/
```

### 6.2. Theo dõi thông tin học tập

Sinh viên sử dụng dashboard để theo dõi thông tin học tập được hệ thống cung cấp.

Thông tin hiển thị phụ thuộc vào hồ sơ sinh viên, dữ liệu đăng ký học phần và các dữ liệu liên quan.

### 6.3. Điểm danh

Sinh viên có thể sử dụng chức năng điểm danh theo quy trình của phiên điểm danh được giảng viên mở.

API điểm danh:

```text
/api/attendance/
```

Sinh viên cần:

1. Đăng nhập bằng tài khoản cá nhân.
2. Truy cập chức năng điểm danh.
3. Thực hiện thao tác theo hướng dẫn trên giao diện.
4. Kiểm tra kết quả điểm danh.

Không sử dụng tài khoản của người khác để thực hiện điểm danh.

### 6.4. Theo dõi lịch sử điểm danh

Sinh viên có thể truy cập chức năng lịch sử điểm danh theo giao diện và quyền được cấp.

API liên quan:

```text
/api/attendance/my-records/
```

## 7. Hồ sơ cá nhân và tài khoản

Các chức năng tài khoản được tổ chức tại:

```text
/tai-khoan/
```

Các đường dẫn:

| Chức năng | Đường dẫn |
|---|---|
| Đăng nhập | `/tai-khoan/dang-nhap/` |
| Đăng xuất | `/tai-khoan/dang-xuat/` |
| Hồ sơ | `/tai-khoan/ho-so/` |
| Chỉnh sửa hồ sơ | `/tai-khoan/ho-so/chinh-sua/` |
| Đổi mật khẩu | `/tai-khoan/doi-mat-khau/` |

Người dùng nên:

- Sử dụng mật khẩu có độ an toàn cao.
- Không chia sẻ thông tin đăng nhập.
- Cập nhật thông tin cá nhân khi cần thiết.
- Đăng xuất sau khi sử dụng trên thiết bị dùng chung.

## 8. Thông báo

CampusFlow có các API hỗ trợ quản lý thông báo:

```text
/api/core/notifications/
/api/core/notifications/unread-count/
/api/core/notifications/read-all/
```

Các chức năng liên quan:

- Xem danh sách thông báo.
- Kiểm tra số lượng thông báo chưa đọc.
- Đánh dấu thông báo đã đọc.
- Đánh dấu tất cả thông báo đã đọc.

## 9. Xuất dữ liệu thống kê

CampusFlow hỗ trợ xuất dữ liệu thống kê theo các định dạng:

- Excel.
- PDF.

Endpoint:

```text
/api/analytics/export/excel/
/api/analytics/export/pdf/
```

Một số bộ lọc hỗ trợ:

- `term_id`: học kỳ.
- `course_section_id`: lớp học phần.
- `date_from`: ngày bắt đầu.
- `date_to`: ngày kết thúc.

Phạm vi dữ liệu xuất phụ thuộc vào quyền truy cập của tài khoản.

## 10. Lưu ý khi sử dụng

- Không chia sẻ tài khoản giữa nhiều người.
- Không tự ý sửa dữ liệu trực tiếp trong database.
- Kiểm tra dữ liệu trước khi thực hiện thao tác quản trị.
- Không xóa các dữ liệu đang được đối tượng khác tham chiếu nếu chưa đánh giá ảnh hưởng.
- Sao lưu database trước khi thực hiện thay đổi dữ liệu quan trọng.
- Chỉ truy cập các chức năng được cấp quyền.

## 11. Xử lý một số vấn đề thường gặp

### Không đăng nhập được

Kiểm tra:

- Username và password.
- Trạng thái tài khoản.
- Kết nối database.
- Tài khoản đã được tạo hay chưa.

### Không truy cập được dashboard

Kiểm tra:

- Người dùng đã đăng nhập chưa.
- Vai trò tài khoản.
- Hồ sơ sinh viên hoặc giảng viên liên kết.
- Quyền truy cập tương ứng.

### Không thể thực hiện điểm danh

Kiểm tra:

- Phiên điểm danh có tồn tại không.
- Phiên điểm danh còn mở không.
- Tài khoản có quyền thực hiện không.
- Sinh viên có thuộc lớp học phần tương ứng không.
- Thông tin buổi học có hợp lệ không.

### Không xuất được Excel hoặc PDF

Kiểm tra:

- Quyền truy cập.
- Bộ lọc được truyền lên.
- Dữ liệu thống kê.
- Các thư viện xuất file đã được cài đặt.

## 12. Tài liệu liên quan

- `README.md`
- `docs/HUONG_DAN_CAI_DAT.md`
- `docs/HUONG_DAN_CAU_HINH.md`
- `docs/KIEN_TRUC_HE_THONG.md`
- `docs/KIEM_THU_CHAP_NHAN.md`

---

**CampusFlow – Hệ thống quản lý hoạt động học tập.**
