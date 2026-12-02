
# CHANGELOG – CAMPUSFLOW

Tài liệu ghi lại những thay đổi đáng chú ý trong quá trình phát triển CampusFlow.

Định dạng phiên bản dựa trên Semantic Versioning:

- MAJOR: Thay đổi lớn, có thể không tương thích ngược.
- MINOR: Bổ sung chức năng mới nhưng vẫn tương thích ngược.
- PATCH: Sửa lỗi và cải thiện nhỏ.

---

## [Unreleased]

### Planned

Các thay đổi dự kiến cho phiên bản tiếp theo sẽ được cập nhật tại đây.

---

## [0.10.1] - 2026-11-29

### Quality Assurance

- Hoàn thiện và rà soát các chức năng quản trị.
- Cải thiện xử lý dữ liệu hồ sơ giảng viên.
- Cải thiện kiểm soát dữ liệu liên kết với lớp học và khoa.
- Cải thiện kiểm soát thay đổi vai trò tài khoản.
- Tăng tính nhất quán khi ghi nhật ký hoạt động.
- Bổ sung và hoàn thiện các kiểm thử liên quan đến quản trị.

### Testing

- Kiểm tra Django system checks.
- Kiểm tra migration.
- Kiểm tra Ruff lint và format.
- Chạy kiểm thử tự động toàn dự án.

### Documentation

- Bổ sung tài liệu hướng dẫn cài đặt.
- Bổ sung tài liệu hướng dẫn cấu hình.
- Bổ sung tài liệu hướng dẫn sử dụng.
- Bổ sung tài liệu kiến trúc hệ thống.
- Bổ sung tài liệu kiểm thử và nghiệm thu.

---

## [0.10.0]

### Added

- Bổ sung nhóm chức năng Analytics.
- Bổ sung API thống kê tổng quan.
- Bổ sung API thống kê lớp học phần.
- Bổ sung API thống kê sinh viên.
- Bổ sung chức năng xuất báo cáo Excel.
- Bổ sung chức năng xuất báo cáo PDF.
- Hỗ trợ các bộ lọc dữ liệu thống kê.

### Security

- Kiểm soát phạm vi dữ liệu thống kê theo người dùng.
- Không cho phép client tự xác định phạm vi dữ liệu của giảng viên và sinh viên thông qua các tham số không được phép.

### Testing

- Bổ sung kiểm thử cho Analytics API và chức năng xuất báo cáo.

---

## [0.9.0]

### Added

- Phát triển các chức năng quản lý đào tạo và dữ liệu học tập.
- Bổ sung các chức năng quản trị học kỳ, học phần và lớp học phần.
- Bổ sung quản lý đăng ký học phần.
- Bổ sung quản lý phòng học và thời khóa biểu.
- Bổ sung quản lý buổi học.

### Testing

- Bổ sung kiểm thử cho các nghiệp vụ quản lý đào tạo.

---

## [0.8.0]

### Added

- Phát triển và hoàn thiện các chức năng quản lý điểm danh.
- Bổ sung quản lý phiên điểm danh.
- Bổ sung chức năng check-in.
- Bổ sung theo dõi lịch sử điểm danh.
- Cải thiện kiểm soát trạng thái phiên điểm danh và quyền thao tác.

### Testing

- Bổ sung kiểm thử các nghiệp vụ điểm danh.

---

## [0.7.0]

### Added

- Xây dựng nền tảng xác thực người dùng.
- Phát triển custom user model.
- Bổ sung phân quyền theo vai trò.
- Bổ sung hồ sơ sinh viên và giảng viên.
- Bổ sung các chức năng tài khoản và quản lý hồ sơ.
- Xây dựng nền tảng dashboard theo vai trò.

### Testing

- Bổ sung kiểm thử tài khoản và xác thực.
- Kiểm tra các luồng phân quyền cơ bản.

---

## Quy ước cập nhật CHANGELOG

Khi phát hành phiên bản mới, cần cập nhật:

1. Số phiên bản.
2. Ngày phát hành.
3. Chức năng mới.
4. Những thay đổi quan trọng.
5. Các lỗi đã sửa.
6. Những thay đổi có ảnh hưởng đến cấu hình hoặc database.
7. Các vấn đề còn tồn tại nếu có.

Không ghi một chức năng là đã hoàn thành nếu chưa được triển khai và xác nhận trong source code.

Không ghi kết quả kiểm thử dự kiến như kết quả đã chạy thực tế.

---

**CampusFlow – Version History**
