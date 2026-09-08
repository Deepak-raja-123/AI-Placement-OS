"""
Tests for Adzuna job search integration.

Tests cover:
- Successful API responses
- Empty results
- Invalid parameters
- API errors (4xx, 5xx)
- Timeouts and network failures
- Missing configuration
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import httpx
from datetime import datetime

from app.services.adzuna_service import AdzunaService
from app.core.exceptions import (
    ServerConfigurationException,
    ExternalServiceException,
    GatewayTimeoutException,
)


class TestAdzunaServiceValidateCredentials:
    """Test credential validation."""

    def test_validate_credentials_success(self):
        """Test successful credential validation."""
        with patch("app.services.adzuna_service.settings") as mock_settings:
            mock_settings.ADZUNA_APP_ID = "test_id"
            mock_settings.ADZUNA_APP_KEY = "test_key"
            mock_settings.ADZUNA_REQUEST_TIMEOUT = 10

            service = AdzunaService()
            # Should not raise any exception
            service._validate_credentials()

    def test_validate_credentials_missing_id(self):
        """Test error when app ID is missing."""
        with patch("app.services.adzuna_service.settings") as mock_settings:
            mock_settings.ADZUNA_APP_ID = ""
            mock_settings.ADZUNA_APP_KEY = "test_key"
            mock_settings.ADZUNA_REQUEST_TIMEOUT = 10

            service = AdzunaService()
            with pytest.raises(ServerConfigurationException) as exc_info:
                service._validate_credentials()
            assert "not configured" in str(exc_info.value.message)

    def test_validate_credentials_missing_key(self):
        """Test error when app key is missing."""
        with patch("app.services.adzuna_service.settings") as mock_settings:
            mock_settings.ADZUNA_APP_ID = "test_id"
            mock_settings.ADZUNA_APP_KEY = ""
            mock_settings.ADZUNA_REQUEST_TIMEOUT = 10

            service = AdzunaService()
            with pytest.raises(ServerConfigurationException) as exc_info:
                service._validate_credentials()
            assert "not configured" in str(exc_info.value.message)


class TestAdzunaServiceSearchJobs:
    """Test job search functionality."""

    @pytest.fixture
    def mock_settings(self):
        """Provide mock settings for tests."""
        with patch("app.services.adzuna_service.settings") as mock:
            mock.ADZUNA_APP_ID = "test_id_123"
            mock.ADZUNA_APP_KEY = "test_key_456"
            mock.ADZUNA_REQUEST_TIMEOUT = 10
            yield mock

    @pytest.fixture
    def service(self, mock_settings):
        """Provide an AdzunaService instance for tests."""
        return AdzunaService()

    def test_search_jobs_success(self, service):
        """Test successful job search."""
        mock_response_data = {
            "results": [
                {
                    "id": "job_1",
                    "title": "Python Developer",
                    "company": {"display_name": "Tech Corp"},
                    "location": {"display_name": "London"},
                    "description": "Looking for a Python developer.",
                    "salary_min": 30000,
                    "salary_max": 50000,
                    "contract_type": "permanent",
                    "contract_time": "full_time",
                    "category": {"label": "IT Jobs"},
                    "created": "2024-08-29T12:00:00Z",
                    "redirect_url": "https://example.com/job_1",
                },
                {
                    "id": "job_2",
                    "title": "Senior Python Developer",
                    "company": {"display_name": "Tech Solutions"},
                    "location": {"display_name": "Manchester"},
                    "description": "Senior role with management responsibilities.",
                    "salary_min": 50000,
                    "salary_max": 70000,
                    "contract_type": "permanent",
                    "contract_time": "full_time",
                    "category": {"label": "IT Jobs"},
                    "created": "2024-08-28T10:00:00Z",
                    "redirect_url": "https://example.com/job_2",
                },
            ],
            "count": 2,
            "page": 1,
            "pages": 1,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(keyword="Python", location="London")

            assert result["total"] == 2
            assert len(result["jobs"]) == 2
            assert result["jobs"][0]["title"] == "Python Developer"
            assert result["jobs"][0]["company"] == "Tech Corp"
            assert result["jobs"][0]["salary_min"] == 30000
            assert result["jobs"][0]["salary_max"] == 50000

    def test_search_jobs_empty_results(self, service):
        """Test search with no results."""
        mock_response_data = {
            "results": [],
            "count": 0,
            "page": 1,
            "pages": 1,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(keyword="NonexistentJob")

            assert result["total"] == 0
            assert len(result["jobs"]) == 0

    def test_search_jobs_with_pagination(self, service):
        """Test search with pagination parameters."""
        mock_response_data = {
            "results": [{"id": f"job_{i}", "title": f"Job {i}"} for i in range(1, 11)],
            "count": 100,
            "page": 2,
            "pages": 10,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(page=2, results_per_page=10)

            assert result["page"] == 2
            assert result["pages"] == 10
            assert result["results_per_page"] == 10

    def test_search_jobs_parameter_normalization(self, service):
        """Test that parameters are normalized correctly."""
        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "results": [],
                "count": 0,
                "page": 1,
                "pages": 1,
            }
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            # Test with excessive results_per_page
            service.search_jobs(results_per_page=100)
            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            assert call_args[1]["params"]["results_per_page"] == 50  # Capped at 50

            # Test with page 0 (should be normalized to 1, which is skipped since it's default)
            service.search_jobs(page=0)
            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            # Page 1 is not added to params (it's the default)
            assert "page" not in call_args[1]["params"] or call_args[1]["params"].get("page") == 1

    def test_search_jobs_with_filters(self, service):
        """Test search with various filters."""
        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "results": [],
                "count": 0,
                "page": 1,
                "pages": 1,
            }
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            service.search_jobs(
                keyword="Python",
                location="London",
                category="IT Jobs",
                full_time=True,
                permanent=True,
                salary_min=30000,
                sort_by="date",
            )

            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            params = call_args[1]["params"]

            assert params["what"] == "Python"
            assert params["where"] == "London"
            assert params["category"] == "IT Jobs"
            assert params["full_time"] == 1
            assert params["permanent"] == 1
            assert params["salary_min"] == 30000
            assert params["sort_by"] == "date"

    def test_search_jobs_api_error_400(self, service):
        """Test handling of 4xx API errors."""
        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 400
            mock_response.json.return_value = {"error": "Invalid parameters"}
            mock_response.text = "Invalid parameters"
            mock_response.reason_phrase = "Bad Request"
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            with pytest.raises(ExternalServiceException) as exc_info:
                service.search_jobs()
            assert "400" in str(exc_info.value.message)

    def test_search_jobs_api_error_500(self, service):
        """Test handling of 5xx API errors."""
        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 500
            mock_response.text = "Internal Server Error"
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            with pytest.raises(ExternalServiceException) as exc_info:
                service.search_jobs()
            assert "500" in str(exc_info.value.message)
            assert "try again later" in str(exc_info.value.message).lower()

    def test_search_jobs_timeout(self, service):
        """Test handling of request timeout."""
        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_client.return_value.__enter__.return_value.get.side_effect = (
                httpx.TimeoutException("Request timed out")
            )

            with pytest.raises(GatewayTimeoutException) as exc_info:
                service.search_jobs()
            assert "timed out" in str(exc_info.value.message).lower()

    def test_search_jobs_network_error(self, service):
        """Test handling of network errors."""
        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_client.return_value.__enter__.return_value.get.side_effect = (
                httpx.RequestError("Network connection failed")
            )

            with pytest.raises(ExternalServiceException) as exc_info:
                service.search_jobs()
            assert "Failed to connect" in str(exc_info.value.message)


class TestAdzunaServiceJobNormalization:
    """Test job data normalization."""

    @pytest.fixture
    def service(self):
        """Provide an AdzunaService instance for tests."""
        with patch("app.services.adzuna_service.settings") as mock_settings:
            mock_settings.ADZUNA_APP_ID = "test_id"
            mock_settings.ADZUNA_APP_KEY = "test_key"
            mock_settings.ADZUNA_REQUEST_TIMEOUT = 10
            yield AdzunaService()

    def test_normalize_job_all_fields(self, service):
        """Test normalization with all fields present."""
        raw_job = {
            "id": "123456",
            "title": "Python Developer",
            "company": {"display_name": "Tech Corp"},
            "location": {"display_name": "London"},
            "description": "A great opportunity for a Python developer.",
            "salary_min": 30000,
            "salary_max": 50000,
            "contract_type": "permanent",
            "contract_time": "full_time",
            "category": {"label": "IT Jobs"},
            "created": "2024-08-29T12:00:00Z",
            "redirect_url": "https://example.com/apply",
        }

        normalized = service._normalize_job(raw_job)

        assert normalized["id"] == "123456"
        assert normalized["title"] == "Python Developer"
        assert normalized["company"] == "Tech Corp"
        assert normalized["location"] == "London"
        assert normalized["salary_min"] == 30000
        assert normalized["salary_max"] == 50000
        assert normalized["currency"] == "INR"
        assert normalized["contract_type"] == "Permanent"
        assert normalized["contract_time"] == "Full_Time"  # .title() produces Full_Time
        assert normalized["category"] == "IT Jobs"
        assert normalized["redirect_url"] == "https://example.com/apply"

    def test_normalize_job_minimal_fields(self, service):
        """Test normalization with minimal fields."""
        raw_job = {
            "id": "123",
            "title": "Developer",
        }

        normalized = service._normalize_job(raw_job)

        assert normalized["id"] == "123"
        assert normalized["title"] == "Developer"
        assert normalized["company"] == ""
        assert normalized["location"] == ""
        assert normalized["salary_min"] is None
        assert normalized["salary_max"] is None
        assert normalized["currency"] == "INR"

    def test_normalize_job_fallback_fields(self, service):
        """Test fallback field extraction."""
        raw_job = {
            "id": "123",
            "title": "Developer",
            "company_name": "Tech Company",  # Fallback instead of display_name
            "location": "Remote",  # Fallback instead of object
        }

        normalized = service._normalize_job(raw_job)

        assert normalized["company"] == "Tech Company"
        assert normalized["location"] == "Remote"

    def test_normalize_job_description_truncation(self, service):
        """Test that long descriptions are truncated."""
        long_description = "x" * 1000
        raw_job = {
            "id": "123",
            "title": "Developer",
            "description": long_description,
        }

        normalized = service._normalize_job(raw_job)

        assert len(normalized["description"]) <= 500


class TestJobSearchRouteIntegration:
    """Integration tests for the jobs search endpoint."""

    @pytest.mark.asyncio
    async def test_search_endpoint_success(self):
        """Test the /search endpoint with successful response."""
        from app.api.routes.jobs import search_jobs
        from app.models.user import User

        mock_user = Mock(spec=User)
        mock_user.id = "user_123"

        with patch("app.services.adzuna_service.adzuna_service.search_jobs") as mock_search:
            mock_search.return_value = {
                "jobs": [
                    {
                        "id": "job_1",
                        "title": "Python Developer",
                        "company": "Tech Corp",
                        "location": "London",
                        "salary_min": 30000,
                        "salary_max": 50000,
                        "contract_type": "Permanent",
                        "contract_time": "Full_time",
                        "category": "IT",
                        "created": "2024-08-29T12:00:00Z",
                        "description": "Test job",
                        "redirect_url": "https://example.com",
                    }
                ],
                "total": 1,
                "page": 1,
                "pages": 1,
                "results_per_page": 10,
            }

            result = await search_jobs(
                keyword="Python",
                location="London",
                page=1,
                results_per_page=10,
                current_user=mock_user,
            )

            assert result.total == 1
            assert len(result.jobs) == 1
            assert result.jobs[0].title == "Python Developer"
