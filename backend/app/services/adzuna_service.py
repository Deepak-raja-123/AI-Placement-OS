"""
Adzuna Job API Service

Integrates with Adzuna API to fetch job listings.
Handles API authentication, request/response normalization, and error handling.
"""

import httpx
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.core.config import settings
from app.core.exceptions import (
    ServerConfigurationException,
    ExternalServiceException,
    GatewayTimeoutException,
)


class AdzunaService:
    """Service to interact with Adzuna Job API."""

    BASE_URL = "https://api.adzuna.com/v1/api"
    DEFAULT_TIMEOUT = 10
    INDIAN_CITY_STATES = {
        "dindigul": "Tamil Nadu",
        "tenkasi": "Tamil Nadu",
        "coimbatore": "Tamil Nadu",
        "madurai": "Tamil Nadu",
        "tiruchirappalli": "Tamil Nadu",
        "chennai": "Tamil Nadu",
        "bangalore": "Karnataka",
        "bengaluru": "Karnataka",
        "hyderabad": "Telangana",
        "mumbai": "Maharashtra",
        "delhi": "Delhi",
        "pune": "Maharashtra",
    }

    def __init__(self):
        """Initialize Adzuna service with credentials from settings."""
        self.app_id = settings.ADZUNA_APP_ID
        self.app_key = settings.ADZUNA_APP_KEY
        self.timeout = settings.ADZUNA_REQUEST_TIMEOUT or self.DEFAULT_TIMEOUT

    def _validate_credentials(self) -> None:
        """
        Validate that Adzuna credentials are configured.

        Raises:
            ServerConfigurationException: If credentials are missing.
        """
        if not self.app_id or not self.app_key:
            raise ServerConfigurationException(
                "Adzuna API credentials (ADZUNA_APP_ID, ADZUNA_APP_KEY) "
                "are not configured in the server environment."
            )

    def _location_queries(self, location: Optional[str]) -> List[str]:
        """Return the requested location followed by one known-state variant."""
        if not location or not location.strip():
            return [location] if location is not None else []

        requested = location.strip()
        queries = [requested]
        if "," not in requested:
            state = self.INDIAN_CITY_STATES.get(requested.casefold())
            if state:
                queries.append(f"{requested}, {state}")
        return queries

    def search_jobs(
        self,
        keyword: Optional[str] = None,
        location: Optional[str] = None,
        page: int = 1,
        results_per_page: int = 10,
        category: Optional[str] = None,
        full_time: Optional[bool] = None,
        permanent: Optional[bool] = None,
        salary_min: Optional[int] = None,
        sort_by: Optional[str] = None,
        country_code: str = "in",
    ) -> Dict[str, Any]:
        """
        Search for jobs on Adzuna API.

        Args:
            keyword: Search keyword (what)
            location: Search location (where)
            page: Page number (1-indexed)
            results_per_page: Results per page (default 10, max 50)
            category: Job category
            full_time: Filter for full-time jobs
            permanent: Filter for permanent jobs
            salary_min: Minimum salary filter
            sort_by: Sort order (date, salary, relevance)
            country_code: Country code for Adzuna API. India is the default
                         source for this India-focused portal.

        Returns:
            Dict containing normalized job listings and pagination info

        Raises:
            ServerConfigurationException: If Adzuna credentials missing
            ExternalServiceException: If Adzuna API returns 4xx error
            ExternalServiceException: If Adzuna API returns 5xx error
            GatewayTimeoutException: If request times out
        """
        self._validate_credentials()

        # Normalize parameters
        results_per_page = min(max(results_per_page, 1), 50)
        page = max(page, 1)
        country_code = country_code.lower() if country_code else "in"

        # Build query parameters
        params = {}
        if keyword:
            params["what"] = keyword
        if page and page > 1:
            params["page"] = page
        if results_per_page:
            params["results_per_page"] = results_per_page
        if category:
            params["category"] = category
        if full_time is not None:
            params["full_time"] = 1 if full_time else 0
        if permanent is not None:
            params["permanent"] = 1 if permanent else 0
        if salary_min:
            params["salary_min"] = salary_min
        if sort_by:
            params["sort_by"] = sort_by

        # Add Adzuna credentials
        params["app_id"] = self.app_id
        params["app_key"] = self.app_key

        # Try the user's exact location first, then a known Indian city/state
        # variant only when the exact query returns no jobs.
        location_queries = self._location_queries(location)
        try:
            with httpx.Client(timeout=self.timeout) as client:
                for location_query in location_queries or [None]:
                    request_params = dict(params)
                    if location_query:
                        request_params["where"] = location_query
                    response = client.get(
                        f"{self.BASE_URL}/jobs/{country_code}/search",
                        params=request_params,
                    )

                    if response.status_code >= 500:
                        raise ExternalServiceException(
                            f"Adzuna API server error ({response.status_code}). "
                            "Please try again later."
                        )

                    if response.status_code >= 400:
                        error_msg = self._extract_error_message(response)
                        raise ExternalServiceException(
                            f"Adzuna API error ({response.status_code}): {error_msg}"
                        )

                    response.raise_for_status()
                    normalized = self._normalize_response(response.json(), country_code)
                    if normalized["total"] > 0 or location_query == location_queries[-1]:
                        return normalized

                return self._normalize_response({"results": [], "count": 0}, country_code)

        except httpx.TimeoutException:
            raise GatewayTimeoutException(
                "Request to Adzuna API timed out. Please try again."
            )
        except httpx.RequestError as e:
            raise ExternalServiceException(
                f"Failed to connect to Adzuna API: {str(e)}"
            )

    def _extract_error_message(self, response: httpx.Response) -> str:
        """Extract error message from Adzuna API response."""
        try:
            data = response.json()
            if isinstance(data, dict):
                return data.get("error", response.text)
        except Exception:
            pass
        return response.text or response.reason_phrase

    def _normalize_response(self, data: Dict[str, Any], country_code: str = "in") -> Dict[str, Any]:
        """
        Normalize Adzuna API response to consistent format.

        Args:
            data: Raw response from Adzuna API

        Returns:
            Normalized response with job listings
        """
        jobs = []
        if "results" in data:
            for job in data["results"]:
                normalized_job = self._normalize_job(job, country_code)
                jobs.append(normalized_job)

        return {
            "jobs": jobs,
            "total": data.get("count", 0),
            "page": data.get("page", 1),
            "pages": data.get("pages", 1),
            "results_per_page": data.get("results_per_page", 10),
        }

    def _normalize_job(self, job: Dict[str, Any], country_code: str = "in") -> Dict[str, Any]:
        """
        Normalize individual job listing from Adzuna format.

        Args:
            job: Raw job data from Adzuna

        Returns:
            Normalized job dictionary
        """
        # Extract salary information
        salary_min = None
        salary_max = None
        if job.get("salary_min"):
            salary_min = int(job["salary_min"])
        if job.get("salary_max"):
            salary_max = int(job["salary_max"])

        # Parse created date
        created_at = None
        if job.get("created"):
            try:
                # Adzuna format: "2024-08-29T12:34:56Z"
                created_at = job["created"]
            except Exception:
                pass

        # Extract location - handle both dict and string formats
        location = ""
        if isinstance(job.get("location"), dict):
            location = job["location"].get("display_name", "")
        elif isinstance(job.get("location"), str):
            location = job["location"]

        # Extract company - handle both dict and string formats
        company = ""
        if isinstance(job.get("company"), dict):
            company = job["company"].get("display_name", "")
        elif isinstance(job.get("company"), str):
            company = job["company"]
        else:
            company = job.get("company_name", "")

        # Extract category - handle both dict and string formats
        category = ""
        if isinstance(job.get("category"), dict):
            category = job["category"].get("label", "")
        elif isinstance(job.get("category"), str):
            category = job["category"]

        return {
            "id": job.get("id", ""),
            "title": job.get("title", ""),
            "company": company,
            "location": location,
            "description": job.get("description", "")[:500],  # Truncate for performance
            "salary_min": salary_min,
            "salary_max": salary_max,
            # Adzuna does not consistently return currency; India results are INR.
            "currency": job.get("currency") or ("INR" if country_code.lower() == "in" else None),
            "contract_type": job.get("contract_type", "").title(),
            "contract_time": job.get("contract_time", "").title(),
            "category": category,
            "created": created_at,
            "redirect_url": job.get("redirect_url", ""),
        }


# Singleton instance
adzuna_service = AdzunaService()
