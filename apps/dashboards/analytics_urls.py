from django.urls import path

from .analytics_views import (
    AttendanceAnalyticsExcelExportView,
    AttendanceAnalyticsPDFExportView,
    AttendanceAnalyticsSummaryView,
    AttendanceSectionAnalyticsView,
    AttendanceStudentAnalyticsView,
)

app_name = "analytics"

urlpatterns = [
    path(
        "summary/",
        AttendanceAnalyticsSummaryView.as_view(),
        name="summary",
    ),
    path(
        "course-sections/",
        AttendanceSectionAnalyticsView.as_view(),
        name="course-sections",
    ),
    path(
        "students/",
        AttendanceStudentAnalyticsView.as_view(),
        name="students",
    ),
    path(
        "export/excel/",
        AttendanceAnalyticsExcelExportView.as_view(),
        name="export-excel",
    ),
    path(
        "export/pdf/",
        AttendanceAnalyticsPDFExportView.as_view(),
        name="export-pdf",
    ),
]
