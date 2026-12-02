import pytest
from django.core.cache import cache
from rest_framework import status

from apps.attendance.models import AttendanceSession


@pytest.mark.django_db
class TestAttendanceSessionAPI:
    def test_anonymous_user_cannot_list_sessions(self, api_client):
        response = api_client.get("/api/attendance/sessions/")

        assert response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN,
        )

    def test_student_cannot_create_session(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["student_user"])

        response = api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 5,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_lecturer_can_create_session(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        response = api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 5,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert "token" in response.data
        assert "qr_code" in response.data
        assert AttendanceSession.objects.filter(
            class_session=attendance_data["class_session"]
        ).exists()

    def test_invalid_duration_returns_400(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        response = api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 121,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_lecturer_can_list_own_sessions(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 5,
            },
            format="json",
        )

        response = api_client.get("/api/attendance/sessions/")

        assert response.status_code == status.HTTP_200_OK

    def test_lecturer_cannot_view_other_lecturer_session(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        create_response = api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 5,
            },
            format="json",
        )

        session_id = create_response.data["session"]["id"]

        api_client.force_authenticate(user=attendance_data["other_lecturer"])

        response = api_client.get(f"/api/attendance/sessions/{session_id}/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_lecturer_can_close_own_session(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        create_response = api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 5,
            },
            format="json",
        )

        session_id = create_response.data["session"]["id"]

        response = api_client.post(f"/api/attendance/sessions/{session_id}/close/")

        assert response.status_code == status.HTTP_200_OK

    def test_lecturer_cannot_close_other_lecturer_session(
        self,
        api_client,
        attendance_data,
    ):
        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        create_response = api_client.post(
            "/api/attendance/sessions/",
            {
                "class_session_id": attendance_data["class_session"].id,
                "duration_minutes": 5,
            },
            format="json",
        )

        assert create_response.status_code == status.HTTP_201_CREATED

        session_id = create_response.data["session"]["id"]
        session = AttendanceSession.objects.get(pk=session_id)
        original_status = session.status

        api_client.force_authenticate(user=attendance_data["other_lecturer"])

        response = api_client.post(f"/api/attendance/sessions/{session_id}/close/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

        session.refresh_from_db()
        assert session.status == original_status

    def test_inactive_lecturer_cannot_access_sessions(
        self,
        api_client,
        attendance_data,
    ):
        lecturer = attendance_data["lecturer_user"]
        lecturer.is_active = False
        lecturer.save(update_fields=["is_active"])

        api_client.force_authenticate(user=lecturer)

        response = api_client.get("/api/attendance/sessions/")

        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAttendanceSessionThrottling:
    def test_create_session_is_throttled(self, api_client, attendance_data):
        cache.clear()

        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        url = "/api/attendance/sessions/"
        payload = {
            "class_session_id": attendance_data["class_session"].id,
            "duration_minutes": 5,
        }

        responses = [api_client.post(url, payload, format="json") for _ in range(6)]

        assert all(
            response.status_code != status.HTTP_429_TOO_MANY_REQUESTS for response in responses[:5]
        )

        assert responses[5].status_code == status.HTTP_429_TOO_MANY_REQUESTS

    def test_get_sessions_is_not_throttled(
        self,
        api_client,
        attendance_data,
    ):
        cache.clear()

        api_client.force_authenticate(user=attendance_data["lecturer_user"])

        url = "/api/attendance/sessions/"

        responses = [api_client.get(url) for _ in range(7)]

        assert all(response.status_code == status.HTTP_200_OK for response in responses)


@pytest.mark.django_db
class TestStudentCheckInThrottling:
    def test_check_in_is_throttled(self, api_client, attendance_data):
        cache.clear()

        api_client.force_authenticate(user=attendance_data["student_user"])

        url = "/api/attendance/check-in/"
        payload = {"token": "invalid-test-token"}

        responses = [api_client.post(url, payload, format="json") for _ in range(11)]

        assert all(
            response.status_code != status.HTTP_429_TOO_MANY_REQUESTS for response in responses[:10]
        )

        assert responses[10].status_code == status.HTTP_429_TOO_MANY_REQUESTS
