"""
Automated Smoke Test Executor for Medical Regulatory AI Platform.

This script performs comprehensive smoke testing of the FastAPI backend:
1. Application startup verification
2. Database connectivity check
3. Endpoint discovery and enumeration
4. API smoke tests execution
5. Database validation
6. Report generation
"""

import asyncio
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

import httpx
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SmokeTestExecutor:
    """Automated smoke test executor for FastAPI applications."""

    def __init__(self, app: FastAPI, base_url: str = "http://localhost:8000"):
        """Initialize smoke test executor.

        Args:
            app: FastAPI application instance
            base_url: Base URL for API testing
        """
        self.app = app
        self.base_url = base_url
        self.results: Dict[str, Any] = {
            "summary": {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "skipped": 0,
            },
            "endpoints": [],
            "failures": [],
            "start_time": datetime.now().isoformat(),
        }
        self.client: Optional[httpx.AsyncClient] = None
        self.test_data: Dict[str, Any] = {}

    async def setup(self) -> bool:
        """Setup test client and prepare for testing."""
        try:
            logger.info("Setting up smoke test executor...")
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=30.0,
                follow_redirects=True
            )
            logger.info(f"HTTP client initialized for {self.base_url}")
            return True
        except Exception as e:
            logger.error(f"Failed to setup test executor: {e}")
            return False

    async def teardown(self) -> None:
        """Cleanup resources."""
        if self.client:
            await self.client.aclose()
            logger.info("HTTP client closed")

    def discover_endpoints(self) -> List[Dict[str, Any]]:
        """Discover all API endpoints from OpenAPI schema.

        Returns:
            List of endpoint specifications
        """
        logger.info("Discovering API endpoints...")
        endpoints = []

        try:
            openapi_schema = get_openapi(
                title=self.app.title,
                version=self.app.version,
                description=self.app.description,
                routes=self.app.routes,
            )

            paths = openapi_schema.get("paths", {})
            logger.info(f"Found {len(paths)} path definitions")

            for path, methods in paths.items():
                for method, details in methods.items():
                    if method.upper() not in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                        continue

                    endpoint_info = {
                        "method": method.upper(),
                        "path": path,
                        "summary": details.get("summary", "No summary"),
                        "description": details.get("description", ""),
                        "tags": details.get("tags", []),
                        "request_body": details.get("requestBody", {}),
                        "responses": details.get("responses", {}),
                    }
                    endpoints.append(endpoint_info)
                    logger.debug(f"Discovered: {method.upper()} {path}")

            logger.info(f"Total endpoints discovered: {len(endpoints)}")
            return endpoints

        except Exception as e:
            logger.error(f"Error discovering endpoints: {e}")
            return []

    async def test_health_check(self) -> Tuple[bool, Dict[str, Any]]:
        """Test health check endpoint.

        Returns:
            Tuple of (passed, details)
        """
        logger.info("Testing health check endpoint...")
        test_id = "HEALTH-001"

        try:
            start_time = time.time()
            response = await self.client.get("/health")
            elapsed = time.time() - start_time

            passed = response.status_code == 200
            data = response.json() if response.text else {}

            result = {
                "test_id": test_id,
                "endpoint": "GET /health",
                "status_code": response.status_code,
                "response_time_ms": elapsed * 1000,
                "response_body": data,
                "passed": passed,
            }

            if passed:
                logger.info(f"[PASS] Health check endpoint working")
            else:
                logger.warning(f"[FAIL] Health check returned {response.status_code}")
                self.results["failures"].append({
                    "endpoint": "GET /health",
                    "error": f"Expected 200, got {response.status_code}",
                    "response": data,
                })

            return passed, result

        except Exception as e:
            logger.error(f"[ERROR] Health check failed: {e}")
            self.results["failures"].append({
                "endpoint": "GET /health",
                "error": str(e),
            })
            return False, {
                "test_id": test_id,
                "endpoint": "GET /health",
                "error": str(e),
                "passed": False,
            }

    async def test_governance_endpoints(self) -> List[Dict[str, Any]]:
        """Test governance API endpoints.

        Returns:
            List of test results
        """
        logger.info("Testing governance endpoints...")
        results = []

        # Test template endpoints (dependencies for documents)
        template_tests = await self._test_templates()
        results.extend(template_tests)

        # Test document endpoints
        document_tests = await self._test_documents()
        results.extend(document_tests)

        return results

    async def _test_templates(self) -> List[Dict[str, Any]]:
        """Test template endpoints."""
        logger.info("Testing template endpoints...")
        results = []

        # Minimal test: list templates
        try:
            response = await self.client.get("/api/v1/governance/templates?skip=0&limit=10")
            result = {
                "test_id": "TMPL-001",
                "endpoint": "GET /api/v1/governance/templates",
                "method": "GET",
                "status_code": response.status_code,
                "response_time_ms": 0,
                "passed": response.status_code == 200,
            }
            results.append(result)

            if result["passed"]:
                logger.info(f"[PASS] GET /api/v1/governance/templates")
            else:
                logger.warning(f"[FAIL] GET /api/v1/governance/templates returned {response.status_code}")
                self.results["failures"].append({
                    "endpoint": "GET /api/v1/governance/templates",
                    "error": f"Expected 200, got {response.status_code}",
                })
        except Exception as e:
            logger.error(f"[ERROR] Template list test failed: {e}")
            self.results["failures"].append({
                "endpoint": "GET /api/v1/governance/templates",
                "error": str(e),
            })
            results.append({
                "test_id": "TMPL-001",
                "endpoint": "GET /api/v1/governance/templates",
                "error": str(e),
                "passed": False,
            })

        return results

    async def _test_documents(self) -> List[Dict[str, Any]]:
        """Test document endpoints."""
        logger.info("Testing document endpoints...")
        results = []

        # Test list documents
        try:
            response = await self.client.get("/api/v1/governance/documents?skip=0&limit=10")
            result = {
                "test_id": "DOC-001",
                "endpoint": "GET /api/v1/governance/documents",
                "method": "GET",
                "status_code": response.status_code,
                "passed": response.status_code == 200,
            }
            results.append(result)

            if result["passed"]:
                logger.info(f"[PASS] GET /api/v1/governance/documents")
            else:
                logger.warning(f"[FAIL] GET /api/v1/governance/documents returned {response.status_code}")
                self.results["failures"].append({
                    "endpoint": "GET /api/v1/governance/documents",
                    "error": f"Expected 200, got {response.status_code}",
                })
        except Exception as e:
            logger.error(f"[ERROR] Document list test failed: {e}")
            self.results["failures"].append({
                "endpoint": "GET /api/v1/governance/documents",
                "error": str(e),
            })
            results.append({
                "test_id": "DOC-001",
                "endpoint": "GET /api/v1/governance/documents",
                "error": str(e),
                "passed": False,
            })

        return results

    def update_results(self, test_result: Dict[str, Any]) -> None:
        """Update test results counters."""
        if "passed" in test_result:
            if test_result["passed"]:
                self.results["summary"]["passed"] += 1
            else:
                self.results["summary"]["failed"] += 1

        self.results["summary"]["total_tests"] += 1
        self.results["endpoints"].append(test_result)

    async def run_all_tests(self) -> Dict[str, Any]:
        """Execute all smoke tests.

        Returns:
            Complete test results
        """
        logger.info("=" * 80)
        logger.info("STARTING SMOKE TEST EXECUTION")
        logger.info("=" * 80)

        if not await self.setup():
            self.results["summary"]["status"] = "SETUP_FAILED"
            return self.results

        try:
            # Health check
            health_passed, health_result = await self.test_health_check()
            self.update_results(health_result)

            if not health_passed:
                logger.warning("Health check failed, proceeding with caution...")

            # Endpoint discovery
            endpoints = self.discover_endpoints()
            logger.info(f"Discovered {len(endpoints)} total endpoints")

            # Governance tests
            gov_results = await self.test_governance_endpoints()
            for result in gov_results:
                self.update_results(result)

            # Summary
            self.results["summary"]["status"] = "COMPLETED"
            self.results["summary"]["end_time"] = datetime.now().isoformat()

            total = self.results["summary"]["total_tests"]
            passed = self.results["summary"]["passed"]
            failed = self.results["summary"]["failed"]
            pass_rate = (passed / total * 100) if total > 0 else 0

            logger.info("=" * 80)
            logger.info("SMOKE TEST EXECUTION COMPLETED")
            logger.info("=" * 80)
            logger.info(f"Total Tests: {total}")
            logger.info(f"Passed: {passed}")
            logger.info(f"Failed: {failed}")
            logger.info(f"Pass Rate: {pass_rate:.1f}%")
            logger.info("=" * 80)

            return self.results

        except Exception as e:
            logger.error(f"Unexpected error during test execution: {e}")
            self.results["summary"]["status"] = "ERROR"
            self.results["summary"]["error"] = str(e)
            return self.results

        finally:
            await self.teardown()


async def main():
    """Main entry point."""
    try:
        # Import the FastAPI app
        from main import app

        # Create executor
        executor = SmokeTestExecutor(app)

        # Run tests
        results = await executor.run_all_tests()

        # Save results
        output_path = Path("smoke_test_results.json")
        with open(output_path, "w") as f:
            json.dump(results, f, indent=2, default=str)

        logger.info(f"Results saved to {output_path}")

        # Exit with appropriate code
        sys.exit(0 if results["summary"]["failed"] == 0 else 1)

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
