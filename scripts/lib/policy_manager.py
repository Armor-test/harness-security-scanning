"""Manages creation of OPA policy sets in Harness."""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class PolicyManager:
    """Create and manage Harness OPA policy sets via the REST API."""

    def __init__(self, client):
        self.client = client

    def ensure_policy_sets(self, org_id, project_id, policies_config):
        """Create policy sets for the project based on configuration."""
        for tier_name, tier_config in policies_config.items():
            policy_set_path = tier_config.get('path')
            environments = tier_config.get('environments', [])

            if not policy_set_path:
                logger.warning(f"No path for policy tier '{tier_name}', skipping")
                continue

            policy_set_file = Path(policy_set_path)
            if not policy_set_file.exists():
                logger.warning(f"Policy set file not found: {policy_set_path}")
                continue

            import yaml
            policy_set_data = yaml.safe_load(policy_set_file.read_text())
            policy_set = policy_set_data.get('policySet', {})
            policy_set_id = policy_set.get('identifier', '')

            # Check if policy set exists
            if self._policy_set_exists(org_id, project_id, policy_set_id):
                logger.info(f"Policy set '{policy_set_id}' already exists, skipping")
                continue

            logger.info(f"Creating policy set '{policy_set_id}' for environments: {environments}")

            # First create individual policies
            for policy in policy_set.get('policies', []):
                self._ensure_policy(org_id, project_id, policy)

            # Then create the policy set
            self._create_policy_set(org_id, project_id, policy_set)

    def _policy_set_exists(self, org_id, project_id, policy_set_id):
        try:
            resp = self.client.get(
                f'/pm/api/v1/policysets/{policy_set_id}',
                params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
            )
            return resp and resp.status_code == 200
        except Exception:
            return False

    def _ensure_policy(self, org_id, project_id, policy_config):
        """Create an individual OPA policy."""
        policy_id = policy_config['identifier']
        rego_path = policy_config.get('rego_path', '')

        rego_file = Path(rego_path)
        if not rego_file.exists():
            logger.warning(f"Rego file not found: {rego_path}")
            return

        rego_content = rego_file.read_text()

        payload = json.dumps({
            'name': policy_config['name'],
            'identifier': policy_id,
            'orgIdentifier': org_id,
            'projectIdentifier': project_id,
            'rego': rego_content,
        })

        logger.info(f"Creating policy '{policy_id}'")
        try:
            self.client.post(
                '/pm/api/v1/policies',
                data=payload,
                content_type='application/json',
                params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
            )
        except Exception as e:
            logger.warning(f"Failed to create policy '{policy_id}': {e}")

    def _create_policy_set(self, org_id, project_id, policy_set):
        """Create an OPA policy set."""
        policy_refs = [
            {
                'identifier': p['identifier'],
                'severity': p.get('severity', 'error'),
            }
            for p in policy_set.get('policies', [])
        ]

        payload = json.dumps({
            'name': policy_set['name'],
            'identifier': policy_set['identifier'],
            'orgIdentifier': org_id,
            'projectIdentifier': project_id,
            'description': policy_set.get('description', ''),
            'status': policy_set.get('status', 'Enforced'),
            'entity_type': policy_set.get('entity_type', 'Pipeline'),
            'action': policy_set.get('action', 'onrun'),
            'policies': policy_refs,
        })

        self.client.post(
            '/pm/api/v1/policysets',
            data=payload,
            content_type='application/json',
            params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
        )
