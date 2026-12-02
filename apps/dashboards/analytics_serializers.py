from rest_framework import serializers


class AttendanceAnalyticsFilterSerializer(serializers.Serializer):
    term_id = serializers.IntegerField(required=False, min_value=1)
    course_section_id = serializers.IntegerField(required=False, min_value=1)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)

    def validate(self, attrs):
        date_from = attrs.get("date_from")
        date_to = attrs.get("date_to")

        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError(
                {"date_to": ("Ngày kết thúc không được nhỏ hơn ngày bắt đầu.")}
            )

        return attrs


class AttendanceAnalyticsSummarySerializer(serializers.Serializer):
    total_sections = serializers.IntegerField()
    total_students = serializers.IntegerField()
    total_sessions = serializers.IntegerField()
    expected_attendance = serializers.IntegerField()
    present_count = serializers.IntegerField()
    absent_count = serializers.IntegerField()
    attendance_rate = serializers.FloatField()


class AttendanceSectionAnalyticsSerializer(serializers.Serializer):
    course_section_id = serializers.IntegerField()
    section_code = serializers.CharField()
    course_code = serializers.CharField()
    course_name = serializers.CharField()
    term_name = serializers.CharField()
    lecturer_name = serializers.CharField()
    student_count = serializers.IntegerField()
    session_count = serializers.IntegerField()
    expected_attendance = serializers.IntegerField()
    present_count = serializers.IntegerField()
    absent_count = serializers.IntegerField()
    attendance_rate = serializers.FloatField()


class AttendanceStudentAnalyticsSerializer(serializers.Serializer):
    student_id = serializers.IntegerField()
    student_code = serializers.CharField()
    student_name = serializers.CharField()
    course_section_id = serializers.IntegerField()
    session_count = serializers.IntegerField()
    expected_attendance = serializers.IntegerField()
    present_count = serializers.IntegerField()
    absent_count = serializers.IntegerField()
    attendance_rate = serializers.FloatField()
