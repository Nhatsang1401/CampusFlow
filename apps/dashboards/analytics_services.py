from datetime import date

from django.core.exceptions import ValidationError
from django.db.models import Count

from apps.academics.models import (
    ClassSession,
    ClassSessionStatus,
    CourseSection,
    Enrollment,
    EnrollmentStatus,
)
from apps.attendance.models import AttendanceRecord

VALID_ENROLLMENT_STATUSES = (
    EnrollmentStatus.REGISTERED,
    EnrollmentStatus.COMPLETED,
)


def _percentage(present: int, expected: int) -> float:
    if expected <= 0:
        return 0.0
    return round(present / expected * 100, 2)


def get_attendance_analytics(
    *,
    term_id=None,
    course_section_id=None,
    date_from: date | None = None,
    date_to: date | None = None,
    lecturer_profile=None,
    student_profile=None,
):
    """
    Aggregate attendance statistics.

    Scope:
    - No profile: administrator scope.
    - lecturer_profile: only sections assigned to that lecturer.
    - student_profile: only sections the student is enrolled in.

    Only completed class sessions contribute to expected attendance.
    """

    if lecturer_profile is not None and student_profile is not None:
        raise ValidationError("Không thể đồng thời áp dụng phạm vi giảng viên và sinh viên.")

    if date_from and date_to and date_from > date_to:
        raise ValidationError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")

    sections = CourseSection.objects.select_related(
        "course",
        "term",
        "lecturer__user",
    )

    if term_id is not None:
        sections = sections.filter(term_id=term_id)

    if course_section_id is not None:
        sections = sections.filter(pk=course_section_id)

    if lecturer_profile is not None:
        sections = sections.filter(lecturer=lecturer_profile)

    if student_profile is not None:
        sections = sections.filter(
            enrollments__student=student_profile,
            enrollments__status__in=VALID_ENROLLMENT_STATUSES,
        )

    sections = sections.distinct().order_by(
        "term__academic_year",
        "course__code",
        "section_number",
    )

    section_ids = list(sections.values_list("pk", flat=True))

    if not section_ids:
        return {
            "summary": {
                "total_sections": 0,
                "total_students": 0,
                "total_sessions": 0,
                "expected_attendance": 0,
                "present_count": 0,
                "absent_count": 0,
                "attendance_rate": 0.0,
            },
            "section_rows": [],
            "student_rows": [],
        }

    completed_sessions = ClassSession.objects.filter(
        timetable__course_section_id__in=section_ids,
        status=ClassSessionStatus.COMPLETED,
    )

    if date_from:
        completed_sessions = completed_sessions.filter(session_date__gte=date_from)

    if date_to:
        completed_sessions = completed_sessions.filter(session_date__lte=date_to)

    # Number of completed sessions per course section.
    session_counts = dict(
        completed_sessions.values("timetable__course_section_id")
        .annotate(total=Count("pk"))
        .values_list("timetable__course_section_id", "total")
    )

    # Current valid enrollment pairs.
    enrollment_queryset = Enrollment.objects.filter(
        course_section_id__in=section_ids,
        status__in=VALID_ENROLLMENT_STATUSES,
    ).select_related("student__user")

    if student_profile is not None:
        enrollment_queryset = enrollment_queryset.filter(student=student_profile)

    enrollment_pairs = list(
        enrollment_queryset.values(
            "course_section_id",
            "student_id",
            "student__student_code",
            "student__user__first_name",
            "student__user__last_name",
        )
    )

    enrolled_count_by_section = {}
    student_ids = set()

    for enrollment in enrollment_pairs:
        section_id = enrollment["course_section_id"]
        enrolled_count_by_section[section_id] = enrolled_count_by_section.get(section_id, 0) + 1
        student_ids.add(enrollment["student_id"])

    valid_pairs = {(item["course_section_id"], item["student_id"]) for item in enrollment_pairs}

    # Attendance counts grouped by section and student.
    attendance_groups = (
        AttendanceRecord.objects.filter(
            attendance_session__class_session__in=completed_sessions,
            student_id__in=student_ids,
        )
        .values(
            "attendance_session__class_session__timetable__course_section_id",
            "student_id",
        )
        .annotate(total=Count("pk"))
    )

    attendance_by_pair = {}

    for item in attendance_groups:
        key = (
            item["attendance_session__class_session__timetable__course_section_id"],
            item["student_id"],
        )

        # Ignore records that do not belong to a currently valid enrollment.
        if key in valid_pairs:
            attendance_by_pair[key] = item["total"]

    attendance_by_section = {}
    for (section_id, _student_id), total in attendance_by_pair.items():
        attendance_by_section[section_id] = attendance_by_section.get(section_id, 0) + total

    # Section-level report.
    section_rows = []
    total_expected = 0
    total_present = 0
    total_sessions = sum(session_counts.values())

    for section in sections:
        section_id = section.pk
        sessions = session_counts.get(section_id, 0)
        students = enrolled_count_by_section.get(section_id, 0)
        expected = sessions * students
        present = attendance_by_section.get(section_id, 0)
        absent = max(expected - present, 0)

        section_rows.append(
            {
                "course_section_id": section_id,
                "section_code": section.code,
                "course_code": section.course.code,
                "course_name": section.course.name,
                "term_name": section.term.name,
                "lecturer_name": section.lecturer.user.get_full_name(),
                "student_count": students,
                "session_count": sessions,
                "expected_attendance": expected,
                "present_count": present,
                "absent_count": absent,
                "attendance_rate": _percentage(present, expected),
            }
        )

        total_expected += expected
        total_present += present

    # Student-level report, grouped by student and course section.
    student_rows = []

    for enrollment in enrollment_pairs:
        section_id = enrollment["course_section_id"]
        student_id = enrollment["student_id"]

        sessions = session_counts.get(section_id, 0)
        present = attendance_by_pair.get((section_id, student_id), 0)
        expected = sessions

        first_name = enrollment["student__user__first_name"]
        last_name = enrollment["student__user__last_name"]

        student_rows.append(
            {
                "student_id": student_id,
                "student_code": enrollment["student__student_code"],
                "student_name": f"{last_name} {first_name}".strip(),
                "course_section_id": section_id,
                "session_count": sessions,
                "expected_attendance": expected,
                "present_count": present,
                "absent_count": max(expected - present, 0),
                "attendance_rate": _percentage(present, expected),
            }
        )

    return {
        "summary": {
            "total_sections": len(section_ids),
            "total_students": len(student_ids),
            "total_sessions": total_sessions,
            "expected_attendance": total_expected,
            "present_count": total_present,
            "absent_count": max(total_expected - total_present, 0),
            "attendance_rate": _percentage(
                total_present,
                total_expected,
            ),
        },
        "section_rows": section_rows,
        "student_rows": student_rows,
    }


def _get_completed_session_queryset(section_ids, *, date_from=None, date_to=None):
    """Lấy các buổi học đã hoàn thành theo danh sách lớp học phần."""
    queryset = ClassSession.objects.filter(
        timetable__course_section_id__in=section_ids,
        status=ClassSessionStatus.COMPLETED,
    )

    if date_from:
        queryset = queryset.filter(session_date__gte=date_from)

    if date_to:
        queryset = queryset.filter(session_date__lte=date_to)

    return queryset


def get_paginated_section_analytics(
    sections,
    *,
    date_from=None,
    date_to=None,
):
    """
    Tính thống kê cho các lớp học phần đã được phân trang ở database.

    Chỉ truy vấn dữ liệu của những lớp học phần trong trang hiện tại.
    """
    sections = list(sections)
    if not sections:
        return []

    section_ids = [section.pk for section in sections]

    completed_sessions = _get_completed_session_queryset(
        section_ids,
        date_from=date_from,
        date_to=date_to,
    )

    session_counts = dict(
        completed_sessions.values("timetable__course_section_id")
        .annotate(total=Count("pk"))
        .values_list("timetable__course_section_id", "total")
    )

    enrollment_pairs = list(
        Enrollment.objects.filter(
            course_section_id__in=section_ids,
            status__in=VALID_ENROLLMENT_STATUSES,
        ).values("course_section_id", "student_id")
    )

    enrolled_count_by_section = {}
    student_ids = set()
    valid_pairs = set()

    for enrollment in enrollment_pairs:
        section_id = enrollment["course_section_id"]
        student_id = enrollment["student_id"]

        enrolled_count_by_section[section_id] = enrolled_count_by_section.get(section_id, 0) + 1
        student_ids.add(student_id)
        valid_pairs.add((section_id, student_id))

    attendance_groups = (
        AttendanceRecord.objects.filter(
            attendance_session__class_session__in=completed_sessions,
            student_id__in=student_ids,
        )
        .values(
            "attendance_session__class_session__timetable__course_section_id",
            "student_id",
        )
        .annotate(total=Count("pk"))
    )

    attendance_by_section = {}

    for item in attendance_groups:
        key = (
            item["attendance_session__class_session__timetable__course_section_id"],
            item["student_id"],
        )

        if key not in valid_pairs:
            continue

        section_id = key[0]
        attendance_by_section[section_id] = attendance_by_section.get(section_id, 0) + item["total"]

    rows = []

    for section in sections:
        section_id = section.pk
        session_count = session_counts.get(section_id, 0)
        student_count = enrolled_count_by_section.get(section_id, 0)
        expected = session_count * student_count
        present = attendance_by_section.get(section_id, 0)

        rows.append(
            {
                "course_section_id": section_id,
                "section_code": section.code,
                "course_code": section.course.code,
                "course_name": section.course.name,
                "term_name": section.term.name,
                "lecturer_name": section.lecturer.user.get_full_name(),
                "student_count": student_count,
                "session_count": session_count,
                "expected_attendance": expected,
                "present_count": present,
                "absent_count": max(expected - present, 0),
                "attendance_rate": _percentage(present, expected),
            }
        )

    return rows


def get_paginated_student_analytics(
    enrollments,
    *,
    date_from=None,
    date_to=None,
):
    """
    Tính thống kê cho các đăng ký đã được phân trang ở database.

    Mỗi dòng kết quả tương ứng một sinh viên trong một lớp học phần.
    """
    enrollments = list(enrollments)
    if not enrollments:
        return []

    section_ids = {enrollment.course_section_id for enrollment in enrollments}

    completed_sessions = _get_completed_session_queryset(
        section_ids,
        date_from=date_from,
        date_to=date_to,
    )

    session_counts = dict(
        completed_sessions.values("timetable__course_section_id")
        .annotate(total=Count("pk"))
        .values_list("timetable__course_section_id", "total")
    )

    student_ids = {enrollment.student_id for enrollment in enrollments}

    attendance_groups = (
        AttendanceRecord.objects.filter(
            attendance_session__class_session__in=completed_sessions,
            student_id__in=student_ids,
        )
        .values(
            "attendance_session__class_session__timetable__course_section_id",
            "student_id",
        )
        .annotate(total=Count("pk"))
    )

    attendance_by_pair = {
        (
            item["attendance_session__class_session__timetable__course_section_id"],
            item["student_id"],
        ): item["total"]
        for item in attendance_groups
    }

    rows = []

    for enrollment in enrollments:
        section = enrollment.course_section
        student = enrollment.student
        key = (section.pk, student.pk)

        session_count = session_counts.get(section.pk, 0)
        present = attendance_by_pair.get(key, 0)
        expected = session_count

        rows.append(
            {
                "student_id": student.pk,
                "student_code": student.student_code,
                "student_name": (f"{student.user.last_name} {student.user.first_name}".strip()),
                "course_section_id": section.pk,
                "session_count": session_count,
                "expected_attendance": expected,
                "present_count": present,
                "absent_count": max(expected - present, 0),
                "attendance_rate": _percentage(present, expected),
            }
        )

    return rows
