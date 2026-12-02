from datetime import date, time, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.academics.models import (
    AcademicClass,
    AcademicTerm,
    Classroom,
    ClassSession,
    ClassSessionStatus,
    Course,
    CourseSection,
    Enrollment,
    EnrollmentStatus,
    Faculty,
    LecturerProfile,
    StudentProfile,
    Timetable,
    Weekday,
)
from apps.accounts.models import UserRole
from apps.attendance.services import (
    check_in_student,
    create_attendance_session,
)
from apps.dashboards.analytics_services import get_attendance_analytics
from apps.dashboards.services import (
    get_lecturer_dashboard_data,
    get_student_dashboard_data,
)

User = get_user_model()


@pytest.fixture
def dashboard_data(db):
    faculty = Faculty.objects.create(
        code="CNTT",
        name="Công nghệ thông tin",
    )

    academic_class = AcademicClass.objects.create(
        code="CNTT-K20",
        name="Công nghệ thông tin K20",
        faculty=faculty,
        academic_year="2024-2028",
    )

    lecturer_user = User.objects.create_user(
        username="dashboard_lecturer_data",
        password="TestPassword123!",
        role=UserRole.LECTURER,
    )
    lecturer_profile = LecturerProfile.objects.create(
        user=lecturer_user,
        lecturer_code="GV-DASH-01",
        faculty=faculty,
    )

    other_lecturer_user = User.objects.create_user(
        username="dashboard_other_lecturer",
        password="TestPassword123!",
        role=UserRole.LECTURER,
    )
    other_lecturer_profile = LecturerProfile.objects.create(
        user=other_lecturer_user,
        lecturer_code="GV-DASH-02",
        faculty=faculty,
    )

    student_user = User.objects.create_user(
        username="dashboard_student_data",
        password="TestPassword123!",
        role=UserRole.STUDENT,
    )
    student_profile = StudentProfile.objects.create(
        student_code="SV-DASH-01",
        user=student_user,
        academic_class=academic_class,
    )

    other_student_user = User.objects.create_user(
        username="dashboard_other_student",
        password="TestPassword123!",
        role=UserRole.STUDENT,
    )
    other_student_profile = StudentProfile.objects.create(
        student_code="SV-DASH-02",
        user=other_student_user,
        academic_class=academic_class,
    )

    course = Course.objects.create(
        code="IT-DASH-01",
        name="Lập trình Python",
        credits=3,
    )

    term = AcademicTerm.objects.create(
        code="HK-DASH-01",
        name="Học kỳ kiểm thử Dashboard",
        academic_year="2026-2027",
        semester=1,
        start_date=date(2026, 9, 1),
        end_date=date(2027, 1, 31),
    )

    section = CourseSection.objects.create(
        code="IT-DASH-01-01",
        course=course,
        term=term,
        lecturer=lecturer_profile,
        section_number=1,
        max_students=50,
        registration_open=True,
        is_active=True,
    )

    Enrollment.objects.create(
        student=student_profile,
        course_section=section,
    )

    Enrollment.objects.create(
        student=other_student_profile,
        course_section=section,
    )

    classroom = Classroom.objects.create(
        code="DASH-A101",
        name="Phòng Dashboard A101",
        building="A",
        floor=1,
        capacity=60,
        is_active=True,
    )

    today = timezone.localdate()
    days_until_monday = (0 - today.weekday()) % 7
    if days_until_monday == 0:
        days_until_monday = 7

    first_monday = today + timedelta(days=days_until_monday)

    timetable = Timetable.objects.create(
        course_section=section,
        classroom=classroom,
        weekday=Weekday.MONDAY,
        start_time=time(7, 0),
        end_time=time(9, 0),
        effective_start=term.start_date,
        effective_end=term.end_date,
        is_active=True,
    )

    sessions = []
    for week in range(3):
        session = ClassSession.objects.create(
            timetable=timetable,
            session_date=first_monday + timedelta(weeks=week),
            topic=f"Buổi học {week + 1}",
        )
        sessions.append(session)

    return {
        "faculty": faculty,
        "lecturer_user": lecturer_user,
        "lecturer_profile": lecturer_profile,
        "other_lecturer_user": other_lecturer_user,
        "other_lecturer_profile": other_lecturer_profile,
        "student_user": student_user,
        "student_profile": student_profile,
        "other_student_user": other_student_user,
        "other_student_profile": other_student_profile,
        "course": course,
        "term": term,
        "section": section,
        "classroom": classroom,
        "timetable": timetable,
        "sessions": sessions,
    }


@pytest.mark.django_db
class TestLecturerDashboardData:
    def test_returns_only_lecturers_own_sections(self, dashboard_data):
        data = dashboard_data

        result = get_lecturer_dashboard_data(data["lecturer_user"])

        assert result["has_profile"] is True
        assert result["total_sections"] == 1
        assert list(result["sections"].values_list("pk", flat=True)) == [data["section"].pk]

    def test_counts_distinct_registered_students(self, dashboard_data):
        data = dashboard_data

        result = get_lecturer_dashboard_data(data["lecturer_user"])

        assert result["total_students"] == 2

    def test_returns_only_upcoming_sessions(self, dashboard_data):
        data = dashboard_data

        result = get_lecturer_dashboard_data(data["lecturer_user"])

        assert result["upcoming_session_count"] == 3
        assert len(result["upcoming_sessions"]) == 3

    def test_excludes_inactive_timetable(self, dashboard_data):
        data = dashboard_data
        data["timetable"].is_active = False
        data["timetable"].save(update_fields=["is_active"])

        result = get_lecturer_dashboard_data(data["lecturer_user"])

        assert result["upcoming_session_count"] == 0
        assert result["upcoming_sessions"] == []

    def test_excludes_inactive_course_section(self, dashboard_data):
        data = dashboard_data
        data["section"].is_active = False
        data["section"].save(update_fields=["is_active"])

        result = get_lecturer_dashboard_data(data["lecturer_user"])

        assert result["total_sections"] == 0
        assert result["upcoming_session_count"] == 0

    def test_shows_attendance_count_for_upcoming_sessions(self, dashboard_data):
        data = dashboard_data
        class_session = data["sessions"][0]

        attendance_session, token = create_attendance_session(
            class_session_id=class_session.pk,
            user=data["lecturer_user"],
            duration_minutes=30,
        )

        check_in_student(
            token=token,
            user=data["student_user"],
        )

        result = get_lecturer_dashboard_data(data["lecturer_user"])

        session = next(item for item in result["upcoming_sessions"] if item.pk == class_session.pk)

        assert session.attendance_count == 1
        assert result["total_attendance_records"] == 1


@pytest.mark.django_db
class TestStudentDashboardData:
    def test_returns_registered_active_sections(self, dashboard_data):
        data = dashboard_data

        result = get_student_dashboard_data(data["student_user"])

        assert result["has_profile"] is True
        assert result["total_sections"] == 1
        assert result["enrollments"].get().course_section == data["section"]

    def test_returns_upcoming_sessions(self, dashboard_data):
        data = dashboard_data

        result = get_student_dashboard_data(data["student_user"])

        assert result["upcoming_session_count"] == 3
        assert len(result["upcoming_sessions"]) == 3

    def test_excludes_inactive_timetable(self, dashboard_data):
        data = dashboard_data
        data["timetable"].is_active = False
        data["timetable"].save(update_fields=["is_active"])

        result = get_student_dashboard_data(data["student_user"])

        assert result["upcoming_session_count"] == 0
        assert result["upcoming_sessions"] == []

    def test_excludes_inactive_course_section(self, dashboard_data):
        data = dashboard_data
        data["section"].is_active = False
        data["section"].save(update_fields=["is_active"])

        result = get_student_dashboard_data(data["student_user"])

        assert result["total_sections"] == 0
        assert result["upcoming_session_count"] == 0
        assert result["upcoming_sessions"] == []

    def test_does_not_show_data_without_own_enrollment(self, dashboard_data):
        data = dashboard_data

        isolated_user = User.objects.create_user(
            username="dashboard_isolated_student",
            password="TestPassword123!",
            role=UserRole.STUDENT,
        )

        StudentProfile.objects.create(
            student_code="SV-DASH-03",
            user=isolated_user,
            academic_class=data["student_profile"].academic_class,
        )

        result = get_student_dashboard_data(isolated_user)

        assert result["total_sections"] == 0
        assert result["upcoming_session_count"] == 0
        assert result["upcoming_sessions"] == []

    def test_shows_own_attendance_records(self, dashboard_data):
        data = dashboard_data
        class_session = data["sessions"][0]

        _, token = create_attendance_session(
            class_session_id=class_session.pk,
            user=data["lecturer_user"],
            duration_minutes=30,
        )

        check_in_student(
            token=token,
            user=data["student_user"],
        )

        result = get_student_dashboard_data(data["student_user"])

        assert result["total_attendance_records"] == 1
        assert result["recent_attendance"].count() == 1


@pytest.mark.django_db
class TestAttendanceAnalytics:
    @staticmethod
    def mark_completed(class_session):
        class_session.status = ClassSessionStatus.COMPLETED
        class_session.save(update_fields=["status"])

    @staticmethod
    def create_check_in(class_session, lecturer_user, student_user):
        _, token = create_attendance_session(
            class_session_id=class_session.pk,
            user=lecturer_user,
            duration_minutes=30,
        )

        return check_in_student(
            token=token,
            user=student_user,
        )

    def test_counts_only_completed_sessions(self, dashboard_data):
        data = dashboard_data
        first, second, third = data["sessions"]

        self.mark_completed(first)
        third.status = ClassSessionStatus.CANCELLED
        third.save(update_fields=["status"])

        self.create_check_in(
            first,
            data["lecturer_user"],
            data["student_user"],
        )

        result = get_attendance_analytics(
            term_id=data["term"].pk,
        )

        summary = result["summary"]

        # One completed session x two valid enrollments.
        assert summary["total_sessions"] == 1
        assert summary["total_students"] == 2
        assert summary["expected_attendance"] == 2
        assert summary["present_count"] == 1
        assert summary["absent_count"] == 1
        assert summary["attendance_rate"] == 50.0

    def test_does_not_count_cancelled_enrollment(self, dashboard_data):
        data = dashboard_data
        class_session = data["sessions"][0]

        self.mark_completed(class_session)

        Enrollment.objects.filter(
            student=data["other_student_profile"],
            course_section=data["section"],
        ).update(status=EnrollmentStatus.CANCELLED)

        result = get_attendance_analytics(
            term_id=data["term"].pk,
        )

        summary = result["summary"]

        assert summary["total_students"] == 1
        assert summary["expected_attendance"] == 1
        assert summary["absent_count"] == 1

    def test_counts_unique_students_across_sections(self, dashboard_data):
        data = dashboard_data

        second_section = CourseSection.objects.create(
            code="IT-DASH-01-02",
            course=data["course"],
            term=data["term"],
            lecturer=data["lecturer_profile"],
            section_number=2,
            max_students=50,
            registration_open=True,
            is_active=True,
        )

        Enrollment.objects.create(
            student=data["student_profile"],
            course_section=second_section,
        )

        result = get_attendance_analytics(
            term_id=data["term"].pk,
        )

        summary = result["summary"]

        assert summary["total_sections"] == 2
        assert summary["total_students"] == 2

    def test_lecturer_only_sees_own_sections(self, dashboard_data):
        data = dashboard_data

        other_section = CourseSection.objects.create(
            code="IT-DASH-01-02",
            course=data["course"],
            term=data["term"],
            lecturer=data["other_lecturer_profile"],
            section_number=2,
            max_students=50,
            registration_open=True,
            is_active=True,
        )

        result = get_attendance_analytics(
            lecturer_profile=data["lecturer_profile"],
        )

        section_ids = {row["course_section_id"] for row in result["section_rows"]}

        assert section_ids == {data["section"].pk}
        assert other_section.pk not in section_ids

    def test_student_only_sees_own_enrolled_sections(self, dashboard_data):
        data = dashboard_data

        other_section = CourseSection.objects.create(
            code="IT-DASH-01-02",
            course=data["course"],
            term=data["term"],
            lecturer=data["lecturer_profile"],
            section_number=2,
            max_students=50,
            registration_open=True,
            is_active=True,
        )

        Enrollment.objects.create(
            student=data["other_student_profile"],
            course_section=other_section,
        )

        result = get_attendance_analytics(
            student_profile=data["student_profile"],
        )

        section_ids = {row["course_section_id"] for row in result["section_rows"]}

        assert section_ids == {data["section"].pk}
        assert other_section.pk not in section_ids

        assert len(result["student_rows"]) == 1
        assert result["student_rows"][0]["student_id"] == (data["student_profile"].pk)

    def test_rejects_invalid_date_range(self, dashboard_data):
        data = dashboard_data

        with pytest.raises(ValidationError):
            get_attendance_analytics(
                term_id=data["term"].pk,
                date_from=date(2027, 1, 20),
                date_to=date(2026, 9, 1),
            )

    def test_rejects_simultaneous_lecturer_and_student_scope(
        self,
        dashboard_data,
    ):
        data = dashboard_data

        with pytest.raises(ValidationError):
            get_attendance_analytics(
                lecturer_profile=data["lecturer_profile"],
                student_profile=data["student_profile"],
            )

    def test_student_does_not_see_sections_with_only_cancelled_enrollment(
        self,
        dashboard_data,
    ):
        data = dashboard_data

        Enrollment.objects.filter(
            student=data["student_profile"],
            course_section=data["section"],
        ).update(status=EnrollmentStatus.CANCELLED)

        result = get_attendance_analytics(
            student_profile=data["student_profile"],
        )

        assert result["summary"]["total_sections"] == 0
        assert result["summary"]["total_students"] == 0
        assert result["section_rows"] == []
        assert result["student_rows"] == []
