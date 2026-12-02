import os
from datetime import date, time, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import OuterRef, Q, Subquery
from django.utils import timezone

from apps.academics.models import (
    AcademicClass,
    AcademicTerm,
    Classroom,
    ClassroomType,
    ClassSession,
    ClassSessionStatus,
    Course,
    CourseSection,
    Enrollment,
    EnrollmentStatus,
    Faculty,
    Gender,
    LecturerProfile,
    Semester,
    StudentProfile,
    Timetable,
)
from apps.accounts.models import User, UserRole
from apps.attendance import services as attendance_services
from apps.attendance.models import (
    AttendanceRecord,
    AttendanceSession,
    AttendanceSessionStatus,
)
from apps.core.models import AuditLog, Notification

DEMO_PASSWORD = "CampusFlowDemo@2026"


class Command(BaseCommand):
    help = "Tạo dữ liệu mẫu CampusFlow để demo và kiểm thử."

    def add_arguments(self, parser):
        parser.add_argument(
            "--open-qr",
            action="store_true",
            help=("Mở thêm một phiên QR ngắn hạn cho buổi học sắp tới và in token một lần."),
        )

    def handle(self, *args, **options):
        settings_module = os.environ.get("DJANGO_SETTINGS_MODULE", "")

        if not settings.DEBUG or settings_module.endswith(".production"):
            raise CommandError("Từ chối tạo dữ liệu demo trong môi trường production.")

        self.stdout.write(self.style.WARNING("Bắt đầu tạo dữ liệu demo CampusFlow..."))

        try:
            with transaction.atomic():
                self.seed_faculties()
                self.seed_academic_classes()
                self.seed_lecturers()
                self.seed_students()
                self.seed_courses()
                self.seed_term()
                self.seed_course_sections()
                self.seed_enrollments()
                self.seed_classrooms()
                self.seed_timetables()
                self.seed_class_sessions()
                self.seed_attendance_demo()
                if options.get("open_qr"):
                    self.seed_open_qr_session()

        except Exception as exc:
            raise CommandError(
                f"Tạo dữ liệu demo thất bại. Toàn bộ thay đổi đã được rollback.\nChi tiết: {exc}"
            ) from exc

        self.show_summary()

        self.stdout.write(self.style.SUCCESS("\nĐã tạo dữ liệu demo thành công!"))

        self.stdout.write(f"\nMật khẩu chung cho các tài khoản demo mới: {DEMO_PASSWORD}")
        self.stdout.write(
            self.style.WARNING("Chỉ sử dụng tài khoản demo trong môi trường phát triển.")
        )

    def upsert(self, model, lookup, defaults):
        """
        Tạo hoặc cập nhật bản ghi theo khóa định danh ổn định.
        full_clean() được gọi để kiểm tra quy tắc của model.
        """
        instance, created = model.objects.update_or_create(
            **lookup,
            defaults=defaults,
        )
        instance.full_clean()
        return instance, created

    def get_or_create_demo_user(
        self,
        username,
        email,
        first_name,
        last_name,
        role,
        phone_number,
    ):
        """
        Chỉ đặt mật khẩu khi tạo tài khoản mới.
        Không reset mật khẩu hoặc ghi đè tài khoản không thuộc demo.
        """
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "role": role,
                "phone_number": phone_number,
                "is_active": True,
            },
        )

        # Bảo vệ tài khoản có username trùng nhưng không thuộc demo.
        if not created and user.email != email:
            raise CommandError(
                f"Tài khoản {username} đã tồn tại nhưng không phải tài khoản demo. "
                "Đã dừng để tránh ghi đè dữ liệu."
            )

        if created:
            user.set_password(DEMO_PASSWORD)
            user.save()
        else:
            user.first_name = first_name
            user.last_name = last_name
            user.role = role
            user.phone_number = phone_number
            user.is_active = True
            user.save(
                update_fields=[
                    "first_name",
                    "last_name",
                    "role",
                    "phone_number",
                    "is_active",
                ]
            )

        return user

    def seed_faculties(self):
        self.faculties = []

        data = [
            (
                "CFDEMO-KCNTT",
                "Khoa Công nghệ thông tin",
                "Đào tạo công nghệ phần mềm, hệ thống thông tin và trí tuệ nhân tạo.",
            ),
            (
                "CFDEMO-KKT",
                "Khoa Kinh tế",
                "Đào tạo kinh tế, quản trị và phân tích kinh doanh.",
            ),
            (
                "CFDEMO-KCK",
                "Khoa Cơ khí",
                "Đào tạo cơ khí, kỹ thuật và tự động hóa.",
            ),
        ]

        for code, name, description in data:
            faculty, _ = self.upsert(
                Faculty,
                {"code": code},
                {
                    "name": name,
                    "description": description,
                    "is_active": True,
                },
            )
            self.faculties.append(faculty)

        self.stdout.write("  [OK] 3 khoa")

    def seed_academic_classes(self):
        self.academic_classes = []

        data = [
            (
                "CFDEMO-IT01",
                "Công nghệ thông tin 01",
                "2024-2028",
                0,
            ),
            (
                "CFDEMO-IT02",
                "Công nghệ thông tin 02",
                "2024-2028",
                0,
            ),
            (
                "CFDEMO-KT01",
                "Kinh tế 01",
                "2024-2028",
                1,
            ),
        ]

        for code, name, academic_year, faculty_index in data:
            academic_class, _ = self.upsert(
                AcademicClass,
                {"code": code},
                {
                    "name": name,
                    "academic_year": academic_year,
                    "faculty": self.faculties[faculty_index],
                    "is_active": True,
                },
            )
            self.academic_classes.append(academic_class)

        self.stdout.write("  [OK] 3 lớp hành chính")

    def seed_lecturers(self):
        self.lecturers = []

        data = [
            ("01", "Nguyễn", "Minh Anh", 0, "Thạc sĩ", "A101"),
            ("02", "Trần", "Quang Huy", 1, "Tiến sĩ", "B201"),
            ("03", "Lê", "Thu Hà", 2, "Thạc sĩ", "C301"),
            ("04", "Phạm", "Hoàng Nam", 0, "Thạc sĩ", "A102"),
            ("05", "Vũ", "Ngọc Mai", 1, "Tiến sĩ", "B202"),
            ("06", "Đỗ", "Tuấn Kiệt", 2, "Thạc sĩ", "C302"),
        ]

        for number, last_name, first_name, faculty_index, title, office in data:
            username = f"demo.gv{number}"

            user = self.get_or_create_demo_user(
                username=username,
                email=f"{username}@campusflow.local",
                first_name=first_name,
                last_name=last_name,
                role=UserRole.LECTURER,
                phone_number=f"0900000{number.zfill(4)}",
            )

            lecturer, _ = self.upsert(
                LecturerProfile,
                {"lecturer_code": f"CFDEMO-GV{number}"},
                {
                    "user": user,
                    "faculty": self.faculties[faculty_index],
                    "academic_title": title,
                    "office_room": office,
                },
            )

            self.lecturers.append(lecturer)

        self.stdout.write("  [OK] 6 giảng viên")

    def seed_students(self):
        self.students = []

        names = [
            ("Nguyễn", "Văn An"),
            ("Trần", "Thị Bình"),
            ("Lê", "Hoàng Cường"),
            ("Phạm", "Minh Đức"),
            ("Hoàng", "Thu Giang"),
            ("Vũ", "Quốc Hưng"),
            ("Đặng", "Ngọc Lan"),
            ("Bùi", "Tuấn Minh"),
            ("Đỗ", "Thị Nga"),
            ("Ngô", "Quang Phúc"),
            ("Dương", "Hải Quân"),
            ("Lý", "Thanh Sơn"),
            ("Mai", "Thu Trang"),
            ("Phan", "Đức Trung"),
            ("Trịnh", "Ngọc Uyên"),
            ("Đinh", "Minh Việt"),
            ("Cao", "Hoàng Yến"),
            ("Tạ", "Anh Tú"),
        ]

        for index, (last_name, first_name) in enumerate(names, start=1):
            number = f"{index:02d}"
            username = f"demo.sv{number}"

            user = self.get_or_create_demo_user(
                username=username,
                email=f"{username}@campusflow.local",
                first_name=first_name,
                last_name=last_name,
                role=UserRole.STUDENT,
                phone_number=f"0910000{number.zfill(4)}",
            )

            class_index = (index - 1) // 6

            student, _ = self.upsert(
                StudentProfile,
                {"student_code": f"CFDEMO-SV{number}"},
                {
                    "user": user,
                    "academic_class": self.academic_classes[class_index],
                    "date_of_birth": date(
                        2004 + (index % 2),
                        (index % 12) + 1,
                        (index % 27) + 1,
                    ),
                    "gender": (Gender.FEMALE if index % 2 == 0 else Gender.MALE),
                    "address": "Hà Nội",
                },
            )

            self.students.append(student)

        self.stdout.write("  [OK] 18 sinh viên")

    def seed_courses(self):
        self.courses = []

        data = [
            ("CFDEMO-HP01", "Lập trình Python", 3),
            ("CFDEMO-HP02", "Cơ sở dữ liệu", 3),
            ("CFDEMO-HP03", "Phân tích thiết kế hệ thống", 3),
            ("CFDEMO-HP04", "Phát triển ứng dụng Web", 4),
            ("CFDEMO-HP05", "Trí tuệ nhân tạo", 3),
            ("CFDEMO-HP06", "Phân tích dữ liệu", 3),
        ]

        for code, name, credits in data:
            course, _ = self.upsert(
                Course,
                {"code": code},
                {
                    "name": name,
                    "credits": credits,
                    "description": (f"Học phần demo CampusFlow: {name}."),
                    "is_active": True,
                },
            )
            self.courses.append(course)

        self.stdout.write("  [OK] 6 học phần")

    def seed_term(self):
        self.term, _ = self.upsert(
            AcademicTerm,
            {"code": "CFDEMO-HK1-2026-2027"},
            {
                "name": "Học kỳ 1 năm học 2026-2027",
                "academic_year": "2026-2027",
                "semester": Semester.FIRST,
                "start_date": date(2026, 9, 1),
                "end_date": date(2027, 1, 31),
                "registration_start": date(2026, 8, 15),
                "registration_end": date(2026, 8, 25),
                "is_active": True,
            },
        )

        self.stdout.write("  [OK] 1 học kỳ")

    def seed_course_sections(self):
        self.course_sections = []

        for index, course in enumerate(self.courses):
            lecturer = self.lecturers[index]

            section, _ = self.upsert(
                CourseSection,
                {"code": f"CFDEMO-LHP{index + 1:02d}"},
                {
                    "course": course,
                    "term": self.term,
                    "lecturer": lecturer,
                    "section_number": 1,
                    "max_students": 30,
                    "registration_open": True,
                    "is_active": True,
                },
            )

            self.course_sections.append(section)

        self.stdout.write("  [OK] 6 lớp học phần")

    def seed_enrollments(self):
        created_count = 0
        updated_count = 0

        for student_index, student in enumerate(self.students):
            # Mỗi sinh viên đăng ký hai lớp học phần khác nhau.
            section_indexes = {
                student_index % len(self.course_sections),
                (student_index + 2) % len(self.course_sections),
            }

            for section_index in section_indexes:
                enrollment, created = self.upsert(
                    Enrollment,
                    {
                        "student": student,
                        "course_section": self.course_sections[section_index],
                    },
                    {
                        "status": EnrollmentStatus.REGISTERED,
                    },
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            f"  [OK] Đăng ký học phần: {created_count} tạo mới, {updated_count} cập nhật"
        )

    def seed_classrooms(self):
        self.classrooms = []
        data = [
            (
                "CFDEMO-P101",
                "Phòng học P101",
                "Nhà A",
                1,
                40,
                ClassroomType.LECTURE,
            ),
            (
                "CFDEMO-P202",
                "Phòng thực hành P202",
                "Nhà A",
                2,
                40,
                ClassroomType.LAB,
            ),
            (
                "CFDEMO-P301",
                "Phòng học P301",
                "Nhà B",
                3,
                50,
                ClassroomType.LECTURE,
            ),
            (
                "CFDEMO-P401",
                "Phòng hội thảo P401",
                "Nhà C",
                4,
                40,
                ClassroomType.MEETING,
            ),
        ]

        for code, name, building, floor, capacity, classroom_type in data:
            classroom, _ = self.upsert(
                Classroom,
                {"code": code},
                {
                    "name": name,
                    "building": building,
                    "floor": floor,
                    "capacity": capacity,
                    "classroom_type": classroom_type,
                    "is_active": True,
                    "description": "Phòng học dữ liệu demo CampusFlow.",
                },
            )
            self.classrooms.append(classroom)

        self.stdout.write("  [OK] 4 phòng học")

    def seed_timetables(self):
        self.timetables = []

        # weekday: 0 = Thứ 2, 1 = Thứ 3, ..., 5 = Thứ 7.
        schedules = [
            (0, time(8, 0), time(10, 0), 0),
            (1, time(8, 0), time(10, 0), 1),
            (2, time(13, 0), time(15, 0), 2),
            (3, time(13, 0), time(15, 0), 3),
            (4, time(8, 0), time(10, 0), 0),
            (5, time(13, 0), time(15, 0), 1),
        ]

        for index, (weekday, start_time, end_time, room_index) in enumerate(schedules):
            section = self.course_sections[index]
            classroom = self.classrooms[room_index]

            timetable, _ = self.upsert(
                Timetable,
                {"course_section": section},
                {
                    "classroom": classroom,
                    "weekday": weekday,
                    "start_time": start_time,
                    "end_time": end_time,
                    "effective_start": self.term.start_date,
                    "effective_end": self.term.end_date,
                    "is_active": True,
                    "note": "Thời khóa biểu demo CampusFlow.",
                },
            )

            self.timetables.append(timetable)

        self.stdout.write("  [OK] 6 thời khóa biểu")

    def seed_class_sessions(self):
        today = timezone.localdate()
        created_count = 0
        updated_count = 0

        for timetable in self.timetables:
            session_date = timetable.effective_start
            session_number = 0

            # Tìm ngày đầu tiên đúng thứ của thời khóa biểu.
            days_until_weekday = (timetable.weekday - session_date.weekday()) % 7
            session_date += timedelta(days=days_until_weekday)

            while session_date <= timetable.effective_end:
                session_number += 1

                status = (
                    ClassSessionStatus.COMPLETED
                    if session_date < today
                    else ClassSessionStatus.UPCOMING
                )

                session, created = self.upsert(
                    ClassSession,
                    {
                        "timetable": timetable,
                        "session_date": session_date,
                    },
                    {
                        "status": status,
                        "topic": (
                            f"{timetable.course_section.course.name} - Buổi {session_number:02d}"
                        ),
                        "note": "Buổi học demo CampusFlow.",
                    },
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

                session_date += timedelta(days=7)

        self.stdout.write(f"  [OK] Buổi học: {created_count} tạo mới, {updated_count} cập nhật")

    def seed_attendance_demo(self):
        """
        Tạo một kịch bản điểm danh lịch sử bằng service nghiệp vụ.
        Nếu phiên đã tồn tại, không tạo lại hoặc ghi trùng check-in.
        """
        today = timezone.localdate()

        class_session = (
            ClassSession.objects.filter(
                timetable__course_section__code__startswith="CFDEMO-",
                status=ClassSessionStatus.COMPLETED,
                session_date__lt=today,
            )
            .select_related(
                "timetable__course_section__lecturer__user",
                "timetable__course_section__course",
            )
            .order_by("-session_date", "pk")
            .first()
        )

        if class_session is None:
            self.stdout.write(
                self.style.WARNING(
                    "  [SKIP] Chưa có buổi học demo đã hoàn thành để tạo "
                    "kịch bản điểm danh lịch sử."
                )
            )
            return

        existing_session = AttendanceSession.objects.filter(class_session=class_session).first()

        if existing_session:
            self.stdout.write(
                "  [OK] Kịch bản điểm danh lịch sử đã tồn tại "
                f"(phiên #{existing_session.pk}); giữ nguyên dữ liệu."
            )
            return

        course_section = class_session.timetable.course_section
        lecturer_user = course_section.lecturer.user

        enrollments = list(
            Enrollment.objects.filter(
                course_section=course_section,
                status=EnrollmentStatus.REGISTERED,
                student__user__is_active=True,
            )
            .select_related("student__user")
            .order_by("student__student_code")[:3]
        )

        if len(enrollments) < 3:
            raise CommandError("Không đủ 3 sinh viên đăng ký hợp lệ để tạo dữ liệu điểm danh demo.")

        session, token = attendance_services.create_attendance_session(
            class_session_id=class_session.pk,
            user=lecturer_user,
            duration_minutes=5,
        )

        for enrollment in enrollments:
            attendance_services.check_in_student(
                token=token,
                user=enrollment.student.user,
            )

        attendance_services.close_attendance_session(
            session_id=session.pk,
            user=lecturer_user,
        )

        self.stdout.write(
            "  [OK] Kịch bản điểm danh lịch sử: 1 phiên đã đóng, 3 sinh viên đã điểm danh."
        )

    def seed_open_qr_session(self):
        """
        Tạo hoặc xoay vòng phiên QR dùng thử ngắn hạn theo yêu cầu tường minh.
        Token chỉ được in một lần, không lưu token thô.
        """
        now = timezone.now()
        today = timezone.localdate()

        existing_attendance = AttendanceSession.objects.filter(class_session_id=OuterRef("pk"))

        class_session = (
            ClassSession.objects.filter(
                timetable__course_section__code__startswith="CFDEMO-",
                status=ClassSessionStatus.UPCOMING,
                session_date__gte=today,
                timetable__is_active=True,
            )
            .annotate(
                demo_attendance_status=Subquery(existing_attendance.values("status")[:1]),
                demo_attendance_expires_at=Subquery(existing_attendance.values("expires_at")[:1]),
            )
            .filter(
                Q(demo_attendance_status__isnull=True)
                | Q(
                    demo_attendance_status=AttendanceSessionStatus.OPEN,
                    demo_attendance_expires_at__lte=now,
                )
            )
            .select_related("timetable__course_section__lecturer__user")
            .order_by("session_date", "pk")
            .first()
        )

        if class_session is None:
            self.stdout.write(
                self.style.WARNING(
                    "  [SKIP] Không tìm thấy buổi học demo phù hợp "
                    "(chưa có phiên QR hoặc có phiên OPEN đã hết hạn)."
                )
            )
            return

        lecturer_user = class_session.timetable.course_section.lecturer.user

        session, token = attendance_services.create_attendance_session(
            class_session_id=class_session.pk,
            user=lecturer_user,
            duration_minutes=5,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"  [OK] Đã tạo/xoay vòng phiên QR cho buổi học "
                f"{class_session.session_date} (phiên #{session.pk})."
            )
        )
        self.stdout.write(
            self.style.WARNING("TOKEN QR (chỉ hiển thị lần này, hết hạn sau 5 phút):")
        )
        self.stdout.write(token)
        self.stdout.write("Không chia sẻ token này công khai và không ghi token vào source code.")

    def show_summary(self):
        self.stdout.write("\n========== TỔNG KẾT DỮ LIỆU DEMO ==========")

        summary = [
            ("Khoa", Faculty),
            ("Lớp hành chính", AcademicClass),
            ("Giảng viên", LecturerProfile),
            ("Sinh viên", StudentProfile),
            ("Học phần", Course),
            ("Học kỳ", AcademicTerm),
            ("Lớp học phần", CourseSection),
            ("Đăng ký học phần", Enrollment),
            ("Phòng học", Classroom),
            ("Thời khóa biểu", Timetable),
            ("Buổi học", ClassSession),
            ("Phiên điểm danh", AttendanceSession),
            ("Lượt điểm danh", AttendanceRecord),
            ("Thông báo demo", Notification),
            ("Nhật ký hoạt động demo", AuditLog),
        ]

        for label, model in summary:
            count = model.objects.filter(**self.demo_filter_for(model)).count()

            self.stdout.write(f"{label}: {count}")

    @staticmethod
    def demo_filter_for(model):
        """
        Lọc riêng dữ liệu do seed command quản lý.
        Không đếm nhầm dữ liệu thật của người dùng.
        """
        if model is Faculty:
            return {"code__startswith": "CFDEMO-"}

        if model is AcademicClass:
            return {"code__startswith": "CFDEMO-"}

        if model is LecturerProfile:
            return {"lecturer_code__startswith": "CFDEMO-"}

        if model is StudentProfile:
            return {"student_code__startswith": "CFDEMO-"}

        if model is Course:
            return {"code__startswith": "CFDEMO-"}

        if model is AcademicTerm:
            return {"code__startswith": "CFDEMO-"}

        if model is CourseSection:
            return {"code__startswith": "CFDEMO-"}

        if model is Enrollment:
            return {
                "course_section__code__startswith": "CFDEMO-",
                "student__student_code__startswith": "CFDEMO-",
            }

        if model is Classroom:
            return {"code__startswith": "CFDEMO-"}

        if model is Timetable:
            return {
                "course_section__code__startswith": "CFDEMO-",
            }

        if model is ClassSession:
            return {
                "timetable__course_section__code__startswith": "CFDEMO-",
            }

        if model is AttendanceSession:
            return {
                "class_session__timetable__course_section__code__startswith": "CFDEMO-",
            }

        if model is AttendanceRecord:
            return {
                "attendance_session__class_session__timetable__course_section__code__startswith": "CFDEMO-",
            }

        if model is Notification:
            return {"recipient__username__startswith": "demo."}

        if model is AuditLog:
            return {"actor__username__startswith": "demo."}

        return {}
