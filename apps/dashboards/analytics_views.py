from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import HttpResponse
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.academics.models import (
    CourseSection,
    Enrollment,
    LecturerProfile,
    StudentProfile,
)
from apps.accounts.models import UserRole

from .analytics_export_services import (
    EXCEL_CONTENT_TYPE,
    PDF_CONTENT_TYPE,
    build_attendance_excel,
    build_attendance_pdf,
    get_export_filename,
)
from .analytics_serializers import (
    AttendanceAnalyticsFilterSerializer,
    AttendanceAnalyticsSummarySerializer,
    AttendanceSectionAnalyticsSerializer,
    AttendanceStudentAnalyticsSerializer,
)
from .analytics_services import (
    VALID_ENROLLMENT_STATUSES,
    get_attendance_analytics,
    get_paginated_section_analytics,
    get_paginated_student_analytics,
)


def _set_export_security_headers(response):
    response["Cache-Control"] = "private, no-store, max-age=0"
    response["Pragma"] = "no-cache"
    response["X-Content-Type-Options"] = "nosniff"
    return response


class AnalyticsPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class BaseAttendanceAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    forbidden_scope_params = {
        "lecturer_profile_id",
        "student_profile_id",
    }

    def get_scope(self, request):
        user = request.user

        if not user.is_active:
            raise PermissionDenied("Tài khoản đã bị vô hiệu hóa.")

        if user.is_superuser:
            return {}

        if user.role == UserRole.LECTURER:
            try:
                profile = LecturerProfile.objects.get(user=user)
            except LecturerProfile.DoesNotExist:
                return {"lecturer_profile": None}

            return {"lecturer_profile": profile}

        if user.role == UserRole.STUDENT:
            try:
                profile = StudentProfile.objects.get(user=user)
            except StudentProfile.DoesNotExist:
                return {"student_profile": None}

            return {"student_profile": profile}

        raise PermissionDenied("Tài khoản không có quyền truy cập thống kê điểm danh.")

    def get_analytics(self, request):
        filters, scope = self.get_filters_and_scope(request)

        if ("lecturer_profile" in scope and scope["lecturer_profile"] is None) or (
            "student_profile" in scope and scope["student_profile"] is None
        ):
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

        try:
            return get_attendance_analytics(
                **filters,
                **scope,
            )
        except DjangoValidationError as exc:
            raise ValidationError({"detail": exc.messages}) from exc

    def get_filters_and_scope(self, request):
        if self.forbidden_scope_params.intersection(request.query_params.keys()):
            raise ValidationError(
                {"detail": ("Không được tự chỉ định ID hồ sơ giảng viên hoặc sinh viên.")}
            )

        filter_serializer = AttendanceAnalyticsFilterSerializer(data=request.query_params)
        filter_serializer.is_valid(raise_exception=True)

        return filter_serializer.validated_data, self.get_scope(request)


class AttendanceAnalyticsSummaryView(BaseAttendanceAnalyticsView):
    def get(self, request):
        analytics = self.get_analytics(request)

        serializer = AttendanceAnalyticsSummarySerializer(analytics["summary"])

        return Response(serializer.data)


class AttendanceSectionAnalyticsView(BaseAttendanceAnalyticsView):
    pagination_class = AnalyticsPagination

    def get(self, request):
        filters, scope = self.get_filters_and_scope(request)

        # Tài khoản chưa có hồ sơ tương ứng không có dữ liệu.
        if ("lecturer_profile" in scope and scope["lecturer_profile"] is None) or (
            "student_profile" in scope and scope["student_profile"] is None
        ):
            paginator = self.pagination_class()
            page = paginator.paginate_queryset([], request, view=self)
            return paginator.get_paginated_response(page)

        queryset = CourseSection.objects.select_related(
            "course",
            "term",
            "lecturer__user",
        )

        if filters.get("term_id") is not None:
            queryset = queryset.filter(term_id=filters["term_id"])

        if filters.get("course_section_id") is not None:
            queryset = queryset.filter(pk=filters["course_section_id"])

        if scope.get("lecturer_profile") is not None:
            queryset = queryset.filter(
                lecturer=scope["lecturer_profile"],
            )

        if scope.get("student_profile") is not None:
            queryset = queryset.filter(
                enrollments__student=scope["student_profile"],
                enrollments__status__in=VALID_ENROLLMENT_STATUSES,
            )

        queryset = queryset.distinct().order_by(
            "term__academic_year",
            "course__code",
            "section_number",
            "pk",
        )

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(
            queryset,
            request,
            view=self,
        )

        rows = get_paginated_section_analytics(
            page,
            date_from=filters.get("date_from"),
            date_to=filters.get("date_to"),
        )

        serializer = AttendanceSectionAnalyticsSerializer(
            rows,
            many=True,
        )

        return paginator.get_paginated_response(serializer.data)


class AttendanceStudentAnalyticsView(BaseAttendanceAnalyticsView):
    pagination_class = AnalyticsPagination

    def get(self, request):
        filters, scope = self.get_filters_and_scope(request)

        # Tài khoản chưa có hồ sơ tương ứng không có dữ liệu.
        if ("lecturer_profile" in scope and scope["lecturer_profile"] is None) or (
            "student_profile" in scope and scope["student_profile"] is None
        ):
            paginator = self.pagination_class()
            page = paginator.paginate_queryset([], request, view=self)
            return paginator.get_paginated_response(page)

        queryset = Enrollment.objects.filter(
            status__in=VALID_ENROLLMENT_STATUSES,
        ).select_related(
            "student__user",
            "course_section__course",
            "course_section__term",
            "course_section__lecturer__user",
        )

        if filters.get("term_id") is not None:
            queryset = queryset.filter(
                course_section__term_id=filters["term_id"],
            )

        if filters.get("course_section_id") is not None:
            queryset = queryset.filter(
                course_section_id=filters["course_section_id"],
            )

        if scope.get("lecturer_profile") is not None:
            queryset = queryset.filter(
                course_section__lecturer=scope["lecturer_profile"],
            )

        if scope.get("student_profile") is not None:
            queryset = queryset.filter(
                student=scope["student_profile"],
            )

        queryset = queryset.order_by(
            "course_section__term__academic_year",
            "course_section__course__code",
            "course_section__section_number",
            "student__student_code",
            "pk",
        )

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(
            queryset,
            request,
            view=self,
        )

        rows = get_paginated_student_analytics(
            page,
            date_from=filters.get("date_from"),
            date_to=filters.get("date_to"),
        )

        serializer = AttendanceStudentAnalyticsSerializer(
            rows,
            many=True,
        )

        return paginator.get_paginated_response(serializer.data)


class AttendanceAnalyticsExcelExportView(BaseAttendanceAnalyticsView):
    def get(self, request):
        analytics = self.get_analytics(request)

        filter_serializer = AttendanceAnalyticsFilterSerializer(data=request.query_params)
        filter_serializer.is_valid(raise_exception=True)

        content = build_attendance_excel(
            analytics,
            filters=filter_serializer.validated_data,
        )

        response = HttpResponse(
            content,
            content_type=EXCEL_CONTENT_TYPE,
        )
        response["Content-Disposition"] = f'attachment; filename="{get_export_filename("xlsx")}"'
        response["Content-Length"] = len(content)

        return _set_export_security_headers(response)


class AttendanceAnalyticsPDFExportView(BaseAttendanceAnalyticsView):
    def get(self, request):
        analytics = self.get_analytics(request)

        filter_serializer = AttendanceAnalyticsFilterSerializer(data=request.query_params)
        filter_serializer.is_valid(raise_exception=True)

        content = build_attendance_pdf(
            analytics,
            filters=filter_serializer.validated_data,
        )

        response = HttpResponse(
            content,
            content_type=PDF_CONTENT_TYPE,
        )
        response["Content-Disposition"] = f'attachment; filename="{get_export_filename("pdf")}"'
        response["Content-Length"] = len(content)

        return _set_export_security_headers(response)
