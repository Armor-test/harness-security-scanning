"""Harness REST API client with authentication and retry logic."""
import time
import logging
import requests

logger = logging.getLogger(__name__)


class HarnessClient:
    """HTTP client for the Harness Platform API."""

    def __init__(self, base_url, account_id, api_key, max_retries=3):
        self.base_url = base_url.rstrip('/')
        self.account_id = account_id
        self.api_key = api_key
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_key,
            'Content-Type': 'application/yaml',
        })

    def _request(self, method, path, data=None, content_type='application/yaml', params=None):
        """Make an HTTP request with exponential backoff retry."""
        url = f"{self.base_url}{path}"
        if params is None:
            params = {}
        params['accountIdentifier'] = self.account_id

        headers = {}
        if content_type:
            headers['Content-Type'] = content_type

        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    data=data,
                    headers=headers,
                    params=params,
                    timeout=30,
                )
                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 2 ** attempt))
                    logger.warning(f"Rate limited. Retrying in {retry_after}s...")
                    time.sleep(retry_after)
                    continue
                response.raise_for_status()
                return response
            except requests.exceptions.RequestException as e:
                if attempt < self.max_retries - 1:
                    wait = 2 ** attempt
                    logger.warning(f"Request failed ({e}). Retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    raise
        return None

    def get(self, path, params=None):
        return self._request('GET', path, params=params)

    def post(self, path, data, content_type='application/yaml', params=None):
        return self._request('POST', path, data=data, content_type=content_type, params=params)

    def put(self, path, data, content_type='application/yaml', params=None):
        return self._request('PUT', path, data=data, content_type=content_type, params=params)

    def delete(self, path, params=None):
        return self._request('DELETE', path, params=params)

    def ensure_project(self, org_id, project_id, project_name):
        """Create a project if it doesn't already exist."""
        path = f"/ng/api/projects/{project_id}"
        params = {'orgIdentifier': org_id}
        try:
            resp = self.get(path, params=params)
            if resp and resp.status_code == 200:
                logger.info(f"Project '{project_id}' already exists in org '{org_id}'")
                return resp.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code != 404:
                raise

        logger.info(f"Creating project '{project_id}' in org '{org_id}'")
        import json
        payload = json.dumps({
            'project': {
                'name': project_name,
                'identifier': project_id,
                'orgIdentifier': org_id,
                'description': f'Auto-onboarded project for {project_name}',
                'tags': {'auto-onboarded': 'true'},
            }
        })
        return self.post(
            '/ng/api/projects',
            data=payload,
            content_type='application/json',
            params={'orgIdentifier': org_id},
        )
