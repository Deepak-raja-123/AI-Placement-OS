"""
Tests for Adzuna country code detection and India job search.

Tests added to verify:
- Country code detection
- India endpoint search (Coimbatore)
- Keyword + location searches
"""

import pytest
from unittest.mock import Mock, patch
import httpx

from app.services.adzuna_service import AdzunaService


class TestAdzunaServiceCountryCode:
    """Test country code functionality for multi-country job search."""

    @pytest.fixture
    def service(self):
        """Create a service instance with mocked settings."""
        with patch("app.services.adzuna_service.settings") as mock_settings:
            mock_settings.ADZUNA_APP_ID = "test_id"
            mock_settings.ADZUNA_APP_KEY = "test_key"
            mock_settings.ADZUNA_REQUEST_TIMEOUT = 10
            return AdzunaService()

    def test_search_jobs_with_gb_country_code(self, service):
        """Test search with GB country code (default)."""
        mock_response_data = {
            "results": [
                {
                    "id": "gb_job_1",
                    "title": "Python Developer",
                    "company": {"display_name": "Tech Corp"},
                    "location": {"display_name": "London"},
                }
            ],
            "count": 1,
            "page": 1,
            "pages": 1,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(
                keyword="python",
                location="London",
                country_code="gb"
            )

            # Verify endpoint includes country code
            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            assert "/jobs/gb/search" in call_args[0][0]
            assert result["total"] == 1
            assert result["jobs"][0]["location"] == "London"

    def test_search_jobs_with_india_country_code(self, service):
        """Test search with India country code."""
        mock_response_data = {
            "results": [
                {
                    "id": "in_job_1",
                    "title": "Python Developer",
                    "company": {"display_name": "Indian Tech Corp"},
                    "location": {"display_name": "Coimbatore, Tamil Nadu"},
                }
            ],
            "count": 1829,
            "page": 1,
            "pages": 183,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(
                location="Coimbatore",
                country_code="in"
            )

            # Verify endpoint includes India country code
            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            assert "/jobs/in/search" in call_args[0][0]
            assert result["total"] == 1829
            assert result["pages"] == 183

    def test_search_jobs_india_location_only(self, service):
        """Test India search with location only (Coimbatore)."""
        mock_response_data = {
            "results": [
                {
                    "id": f"job_{i}",
                    "title": f"Job {i}",
                    "company": {"display_name": f"Company {i}"},
                    "location": {"display_name": "Coimbatore, Tamil Nadu"},
                }
                for i in range(1, 6)
            ],
            "count": 1829,
            "page": 1,
            "pages": 183,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(
                location="Coimbatore",
                country_code="in"
            )

            assert result["total"] == 1829
            assert len(result["jobs"]) == 5
            assert all(job["location"] == "Coimbatore, Tamil Nadu" for job in result["jobs"])

    def test_search_jobs_india_keyword_and_location(self, service):
        """Test India search with keyword and location."""
        mock_response_data = {
            "results": [
                {
                    "id": f"job_{i}",
                    "title": "Python Developer",
                    "company": {"display_name": f"Company {i}"},
                    "location": {"display_name": "Coimbatore, Tamil Nadu"},
                }
                for i in range(1, 4)
            ],
            "count": 145,
            "page": 1,
            "pages": 15,
            "results_per_page": 10,
        }

        with patch("app.services.adzuna_service.httpx.Client") as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_client.return_value.__enter__.return_value.get.return_value = mock_response

            result = service.search_jobs(
                keyword="python developer",
                location="Coimbatore",
                country_code="in"
            )

            # Verify the request was made with both parameters
            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            params = call_args[1]["params"]
            assert params["what"] == "python developer"
            assert params["where"] == "Coimbatore"
            assert "/jobs/in/search" in call_args[0][0]
            assert result["total"] == 145
            assert len(result["jobs"]) == 3

    def test_country_code_case_insensitive(self, service):
        """Test that country code is normalized to lowercase."""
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

            service.search_jobs(country_code="IN")

            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            # Endpoint should have lowercase country code
            assert "/jobs/in/search" in call_args[0][0]

    def test_search_jobs_default_country_code(self, service):
        """Test that the India portal defaults to the India endpoint."""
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

            service.search_jobs(keyword="python")

            call_args = mock_client.return_value.__enter__.return_value.get.call_args
            # Without explicit country_code, should default to India.
            assert "/jobs/in/search" in call_args[0][0]
