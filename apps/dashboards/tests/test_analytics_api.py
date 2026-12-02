from datetime import date, time, timedelta
from io import BytesIO

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from openpyxl import load_workbook
from pypdf import PdfReader
from rest_framework.test import APIClient

from apps.academics.models import (
    AcademicClass,
    AcademicTerm,
    Classroom,
    ClassSession,
    ClassSessionStatus,
    Course,
    CourseSection,
    Enrollment,
    Faculty,
    LecturerProfile,
    StudentProfile,
    Timetable,
    Weekday,
)
from apps.accounts.models import UserRole
from apps.dashboards.analytics_export_services import (
    _safe_excel_text,
    build_attendance_excel,
)

User = get_user_model()

SUMMARY_URL = "/api/analytics/summary/"
SECTIONS_URL = "/api/analytics/course-sections/"
STUDENTS_URL = "/api/analytics/students/"


@pytest.fixture
def analytics_api_data(db):
    faculty = Faculty.objects.create(
        code="API-CNTT",
        name="Công nghệ thông tin API",
    )

    academic_class = AcademicClass.objects.create(
        code="API-CNTT-K20",
        name="Công nghệ thông tin K20 API",
        faculty=faculty,
        academic_year="2024-2028",
    )

    lecturer_user = User.objects.create_user(
        username="analytics_lecturer",
        password="TestPassword123!",
        role=UserRole.LECTURER,
    )
    lecturer_profile = LecturerProfile.objects.create(
        user=lecturer_user,
        lecturer_code="GV-API-01",
        faculty=faculty,
    )

    other_lecturer_user = User.objects.create_user(
        username="analytics_other_lecturer",
        password="TestPassword123!",
        role=UserRole.LECTURER,
    )
    other_lecturer_profile = LecturerProfile.objects.create(
        user=other_lecturer_user,
        lecturer_code="GV-API-02",
        faculty=faculty,
    )

    student_user = User.objects.create_user(
        username="analytics_student",
        password="TestPassword123!",
        role=UserRole.STUDENT,
    )
    student_profile = StudentProfile.objects.create(
        user=student_user,
        student_code="SV-API-01",
        academic_class=academic_class,
    )

    other_student_user = User.objects.create_user(
        username="analytics_other_student",
        password="TestPassword123!",
        role=UserRole.STUDENT,
    )
    other_student_profile = StudentProfile.objects.create(
        user=other_student_user,
        student_code="SV-API-02",
        academic_class=academic_class,
    )

    no_profile_student = User.objects.create_user(
        username="analytics_no_profile",
        password="TestPassword123!",
        role=UserRole.STUDENT,
    )

    invalid_role_user = User.objects.create_user(
        username="analytics_invalid_role",
        password="TestPassword123!",
        role="unknown",
    )

    admin_user = User.objects.create_user(
        username="analytics_admin",
        password="TestPassword123!",
    )
    admin_user.is_superuser = True
    admin_user.is_staff = True
    admin_user.save(update_fields=["is_superuser", "is_staff"])

    course = Course.objects.create(
        code="API-IT-01",
        name="Lập trình Python API",
        credits=3,
    )

    term = AcademicTerm.objects.create(
        code="API-HK-01",
        name="Học kỳ kiểm thử API",
        academic_year="2026-2027",
        semester=1,
        start_date=date(2026, 9, 1),
        end_date=date(2027, 1, 31),
    )

    section = CourseSection.objects.create(
        code="API-IT-01-01",
        course=course,
        term=term,
        lecturer=lecturer_profile,
        section_number=1,
        max_students=50,
        registration_open=True,
        is_active=True,
    )

    other_section = CourseSection.objects.create(
        code="API-IT-01-02",
        course=course,
        term=term,
        lecturer=other_lecturer_profile,
        section_number=2,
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
    Enrollment.objects.create(
        student=other_student_profile,
        course_section=other_section,
    )

    classroom = Classroom.objects.create(
        code="API-A101",
        name="Phòng kiểm thử API A101",
        building="A",
        floor=1,
        capacity=60,
        is_active=True,
    )

    today = timezone.localdate()
    days_until_monday = (Weekday.MONDAY - today.weekday()) % 7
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
            topic=f"Buổi học API {week + 1}",
            status=ClassSessionStatus.COMPLETED,
        )
        sessions.append(session)

    return {
        "admin_user": admin_user,
        "lecturer_user": lecturer_user,
        "other_lecturer_user": other_lecturer_user,
        "student_user": student_user,
        "other_student_user": other_student_user,
        "no_profile_student": no_profile_student,
        "invalid_role_user": invalid_role_user,
        "lecturer_profile": lecturer_profile,
        "student_profile": student_profile,
        "other_student_profile": other_student_profile,
        "course": course,
        "term": term,
        "section": section,
        "other_section": other_section,
        "sessions": sessions,
    }


@pytest.fixture
def authenticated_client():
    return APIClient()


@pytest.mark.django_db
class TestAnalyticsAuthentication:
    def test_anonymous_user_cannot_access_summary(self):
        response = APIClient().get(SUMMARY_URL)

        assert response.status_code in (401, 403)

    def test_anonymous_user_cannot_access_sections(self):
        response = APIClient().get(SECTIONS_URL)

        assert response.status_code in (401, 403)

    def test_anonymous_user_cannot_access_students(self):
        response = APIClient().get(STUDENTS_URL)

        assert response.status_code in (401, 403)


@pytest.mark.django_db
class TestAnalyticsAdminAccess:
    def test_admin_can_view_system_summary(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(SUMMARY_URL)

        assert response.status_code == 200
        assert response.data["total_sections"] == 2
        assert response.data["total_students"] == 2
        assert response.data["total_sessions"] == 3
        assert response.data["expected_attendance"] == 6

    def test_admin_can_view_all_course_sections(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(SECTIONS_URL)

        assert response.status_code == 200

        section_ids = {item["course_section_id"] for item in response.data["results"]}

        assert section_ids == {
            data["section"].pk,
            data["other_section"].pk,
        }


@pytest.mark.django_db
class TestAnalyticsLecturerAccess:
    def test_lecturer_only_sees_own_sections(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["lecturer_user"])

        response = authenticated_client.get(SECTIONS_URL)

        assert response.status_code == 200

        section_ids = {item["course_section_id"] for item in response.data["results"]}

        assert section_ids == {data["section"].pk}

    def test_lecturer_summary_only_counts_own_sections(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["lecturer_user"])

        response = authenticated_client.get(SUMMARY_URL)

        assert response.status_code == 200
        assert response.data["total_sections"] == 1
        assert response.data["total_students"] == 2
        assert response.data["total_sessions"] == 3

    def test_lecturer_cannot_choose_another_profile(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["lecturer_user"])

        response = authenticated_client.get(
            f"{SECTIONS_URL}?lecturer_profile_id={data['lecturer_profile'].pk}"
        )

        assert response.status_code == 400


@pytest.mark.django_db
class TestAnalyticsStudentAccess:
    def test_student_only_sees_own_enrolled_sections(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["student_user"])

        response = authenticated_client.get(SECTIONS_URL)

        assert response.status_code == 200

        section_ids = {item["course_section_id"] for item in response.data["results"]}

        assert section_ids == {data["section"].pk}

    def test_student_cannot_view_another_student_records(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["student_user"])

        response = authenticated_client.get(STUDENTS_URL)

        assert response.status_code == 200

        student_ids = {item["student_id"] for item in response.data["results"]}

        assert student_ids == {data["student_profile"].pk}

    def test_student_cannot_choose_another_profile(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["student_user"])

        response = authenticated_client.get(
            f"{STUDENTS_URL}?student_profile_id={data['other_student_profile'].pk}"
        )

        assert response.status_code == 400

    def test_student_without_profile_receives_empty_data(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["no_profile_student"])

        response = authenticated_client.get(SUMMARY_URL)

        assert response.status_code == 200
        assert response.data["total_sections"] == 0
        assert response.data["total_students"] == 0
        assert response.data["total_sessions"] == 0


@pytest.mark.django_db
class TestAnalyticsValidationAndFilters:
    def test_invalid_date_range_returns_400(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(
            f"{SUMMARY_URL}?date_from=2026-12-31&date_to=2026-09-01"
        )

        assert response.status_code == 400

    def test_filters_by_term(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(f"{SECTIONS_URL}?term_id={data['term'].pk}")

        assert response.status_code == 200
        assert response.data["count"] == 2

    def test_filters_by_course_section(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(
            f"{SECTIONS_URL}?course_section_id={data['section'].pk}"
        )

        assert response.status_code == 200

        section_ids = {item["course_section_id"] for item in response.data["results"]}

        assert section_ids == {data["section"].pk}

    def test_rejects_invalid_date_format(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(f"{SUMMARY_URL}?date_from=invalid-date")

        assert response.status_code == 400

    def test_pagination_returns_expected_structure(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(f"{SECTIONS_URL}?page=1&page_size=1")

        assert response.status_code == 200
        assert response.data["count"] == 2
        assert len(response.data["results"]) == 1
        assert "next" in response.data
        assert "previous" in response.data

    def test_pagination_page_size_is_limited_to_100(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(f"{STUDENTS_URL}?page_size=500")

        assert response.status_code == 200
        assert len(response.data["results"]) <= 100

    def test_unknown_role_is_denied(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["invalid_role_user"])

        response = authenticated_client.get(SUMMARY_URL)

        assert response.status_code == 403


@pytest.mark.django_db
class TestAnalyticsExcelExport:
    def test_admin_can_download_excel(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get("/api/analytics/export/excel/")

        assert response.status_code == 200
        assert (
            response["Content-Type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        assert ".xlsx" in response["Content-Disposition"]

        workbook = load_workbook(
            BytesIO(response.content),
            read_only=True,
            data_only=True,
        )

        assert workbook.sheetnames == [
            "Tong quan",
            "Theo lop hoc phan",
            "Theo sinh vien",
        ]

        summary_sheet = workbook["Tong quan"]

        assert summary_sheet["B2"].value == 2
        assert summary_sheet["B3"].value == 2
        assert summary_sheet["B4"].value == 3
        assert summary_sheet["B5"].value == 6

        workbook.close()

    def test_lecturer_excel_contains_only_own_sections(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["lecturer_user"])

        response = authenticated_client.get("/api/analytics/export/excel/")

        assert response.status_code == 200

        workbook = load_workbook(
            BytesIO(response.content),
            read_only=True,
            data_only=True,
        )

        worksheet = workbook["Theo lop hoc phan"]

        section_codes = {
            row[0]
            for row in worksheet.iter_rows(
                min_row=2,
                values_only=True,
            )
            if row[0]
        }

        assert section_codes == {data["section"].code}

        workbook.close()

    def test_excel_export_rejects_invalid_filters(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get(
            "/api/analytics/export/excel/?date_from=2026-12-31&date_to=2026-09-01"
        )

        assert response.status_code == 400

    @pytest.mark.parametrize(
        "value",
        [
            "=1+1",
            "+1+1",
            "-1+1",
            "@SUM(A1:A2)",
            "  =1+1",
            "\t=1+1",
        ],
    )
    def test_excel_text_is_safe_from_formula_injection(self, value):
        result = _safe_excel_text(value)

        assert result.startswith("'")
        assert result.endswith(value.lstrip(" \t\r\n"))

    def test_excel_text_preserves_normal_values(self):
        assert _safe_excel_text("Nguyễn Văn An") == "Nguyễn Văn An"
        assert _safe_excel_text(100) == 100
        assert _safe_excel_text(12.5) == 12.5

    def test_excel_workbook_sanitizes_untrusted_text(self):
        malicious_text = '=HYPERLINK("https://example.com","Click")'

        analytics = {
            "summary": {
                "total_sections": 1,
                "total_students": 1,
                "total_sessions": 1,
                "expected_attendance": 1,
                "present_count": 1,
                "absent_count": 0,
                "attendance_rate": 100.0,
            },
            "section_rows": [
                {
                    "section_code": malicious_text,
                    "course_code": "API-IT-01",
                    "course_name": malicious_text,
                    "term_name": "Học kỳ kiểm thử",
                    "lecturer_name": "Nguyễn Văn An",
                    "student_count": 1,
                    "session_count": 1,
                    "expected_attendance": 1,
                    "present_count": 1,
                    "absent_count": 0,
                    "attendance_rate": 100.0,
                }
            ],
            "student_rows": [
                {
                    "student_code": "SV-001",
                    "student_name": malicious_text,
                    "course_section_id": 1,
                    "session_count": 1,
                    "expected_attendance": 1,
                    "present_count": 1,
                    "absent_count": 0,
                    "attendance_rate": 100.0,
                }
            ],
        }

        content = build_attendance_excel(
            analytics,
            filters={"date_from": malicious_text},
        )

        workbook = load_workbook(
            BytesIO(content),
            read_only=False,
            data_only=False,
        )

        summary_sheet = workbook["Tong quan"]
        section_sheet = workbook["Theo lop hoc phan"]
        student_sheet = workbook["Theo sinh vien"]

        # Bộ lọc trong sheet tổng quan.
        assert summary_sheet["B11"].value == f"'{malicious_text}"
        assert summary_sheet["B11"].data_type != "f"

        # Dữ liệu trong sheet lớp học phần.
        assert section_sheet["A2"].value == f"'{malicious_text}"
        assert section_sheet["C2"].value == f"'{malicious_text}"
        assert section_sheet["A2"].data_type != "f"
        assert section_sheet["C2"].data_type != "f"

        # Dữ liệu trong sheet sinh viên.
        assert student_sheet["B2"].value == f"'{malicious_text}"
        assert student_sheet["B2"].data_type != "f"

        # Dữ liệu bình thường vẫn được giữ nguyên.
        assert section_sheet["E2"].value == "Nguyễn Văn An"

        workbook.close()

    def test_excel_export_has_private_security_headers(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get("/api/analytics/export/excel/")

        assert response.status_code == 200
        assert response["Cache-Control"] == "private, no-store, max-age=0"
        assert response["Pragma"] == "no-cache"
        assert response["X-Content-Type-Options"] == "nosniff"

    def test_summary_is_consistent_across_api_excel_and_pdf(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        query = f"?course_section_id={data['section'].pk}"

        # API summary
        api_response = authenticated_client.get(f"{SUMMARY_URL}{query}")
        assert api_response.status_code == 200
        api_summary = api_response.data

        # Excel export
        excel_response = authenticated_client.get(f"/api/analytics/export/excel/{query}")
        assert excel_response.status_code == 200

        workbook = load_workbook(
            BytesIO(excel_response.content),
            read_only=True,
            data_only=True,
        )
        excel_summary = workbook["Tong quan"]

        summary_cells = {
            "total_sections": "B2",
            "total_students": "B3",
            "total_sessions": "B4",
            "expected_attendance": "B5",
            "present_count": "B6",
            "absent_count": "B7",
            "attendance_rate": "B8",
        }

        for key, cell in summary_cells.items():
            assert excel_summary[cell].value == api_summary[key]

        workbook.close()

        # PDF export
        pdf_response = authenticated_client.get(f"/api/analytics/export/pdf/{query}")
        assert pdf_response.status_code == 200

        reader = PdfReader(BytesIO(pdf_response.content))
        pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)

        for key in (
            "total_sections",
            "total_students",
            "total_sessions",
            "expected_attendance",
            "present_count",
            "absent_count",
        ):
            assert str(api_summary[key]) in pdf_text

        assert f"{api_summary['attendance_rate']:.2f}%" in pdf_text


@pytest.mark.django_db
class TestAnalyticsPDFExport:
    def test_admin_can_download_pdf(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get("/api/analytics/export/pdf/")

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"
        assert ".pdf" in response["Content-Disposition"]
        assert response.content.startswith(b"%PDF-")

        reader = PdfReader(BytesIO(response.content))
        extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)

        assert "BÁO CÁO THỐNG KÊ ĐIỂM DANH" in extracted_text
        assert "API-IT-01-01" in extracted_text
        assert "API-IT-01-02" in extracted_text
        assert "SV-API-01" in extracted_text
        assert "SV-API-02" in extracted_text
        assert "Lập trình Python API" in extracted_text

    def test_student_pdf_contains_only_own_data(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["student_user"])

        response = authenticated_client.get("/api/analytics/export/pdf/")

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"

        reader = PdfReader(BytesIO(response.content))
        extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)

        assert "SV-API-01" in extracted_text
        assert "SV-API-02" not in extracted_text
        assert "API-IT-01-01" in extracted_text
        assert "API-IT-01-02" not in extracted_text

    def test_pdf_export_rejects_forbidden_scope_parameter(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["student_user"])

        response = authenticated_client.get(
            f"/api/analytics/export/pdf/?student_profile_id={data['other_student_profile'].pk}"
        )

        assert response.status_code == 400

    def test_pdf_export_has_private_security_headers(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        response = authenticated_client.get("/api/analytics/export/pdf/")

        assert response.status_code == 200
        assert response["Cache-Control"] == "private, no-store, max-age=0"
        assert response["Pragma"] == "no-cache"
        assert response["X-Content-Type-Options"] == "nosniff"


@pytest.mark.django_db
class TestAnalyticsDatabasePagination:
    def test_section_analytics_paginates_before_aggregation(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        first_page = authenticated_client.get(f"{SECTIONS_URL}?page=1&page_size=1")

        assert first_page.status_code == 200
        assert first_page.data["count"] == 2
        assert len(first_page.data["results"]) == 1

        first_row = first_page.data["results"][0]

        assert first_row["course_section_id"] == data["section"].pk
        assert first_row["student_count"] == 2
        assert first_row["session_count"] == 3
        assert first_row["expected_attendance"] == 6

        second_page = authenticated_client.get(f"{SECTIONS_URL}?page=2&page_size=1")

        assert second_page.status_code == 200
        assert second_page.data["count"] == 2
        assert len(second_page.data["results"]) == 1

        second_row = second_page.data["results"][0]

        assert second_row["course_section_id"] == data["other_section"].pk
        assert second_row["student_count"] == 1
        assert second_row["session_count"] == 0
        assert second_row["expected_attendance"] == 0

    def test_student_analytics_paginates_enrollments_before_aggregation(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["admin_user"])

        first_page = authenticated_client.get(f"{STUDENTS_URL}?page=1&page_size=1")

        assert first_page.status_code == 200
        assert first_page.data["count"] == 3
        assert len(first_page.data["results"]) == 1

        first_row = first_page.data["results"][0]

        assert first_row["course_section_id"] == data["section"].pk
        assert first_row["session_count"] == 3
        assert first_row["expected_attendance"] == 3

        second_page = authenticated_client.get(f"{STUDENTS_URL}?page=2&page_size=1")

        assert second_page.status_code == 200
        assert second_page.data["count"] == 3
        assert len(second_page.data["results"]) == 1

        assert second_page.data["results"][0]["course_section_id"] == data["section"].pk

    def test_student_scope_is_preserved_with_database_pagination(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["student_user"])

        response = authenticated_client.get(f"{STUDENTS_URL}?page=1&page_size=1")

        assert response.status_code == 200
        assert response.data["count"] == 1
        assert len(response.data["results"]) == 1

        row = response.data["results"][0]

        assert row["student_id"] == data["student_profile"].pk
        assert row["course_section_id"] == data["section"].pk

    def test_lecturer_scope_is_preserved_with_database_pagination(
        self,
        analytics_api_data,
        authenticated_client,
    ):
        data = analytics_api_data
        authenticated_client.force_authenticate(user=data["lecturer_user"])

        response = authenticated_client.get(f"{SECTIONS_URL}?page=1&page_size=1")

        assert response.status_code == 200
        assert response.data["count"] == 1
        assert len(response.data["results"]) == 1

        assert response.data["results"][0]["course_section_id"] == data["section"].pk
