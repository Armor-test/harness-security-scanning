"""Manages creation of Harness secrets for scanner and registry credentials."""
import json
import logging

logger = logging.getLogger(__name__)


class SecretManager:
    """Create and manage Harness secrets via the REST API."""

    def __init__(self, client):
        self.client = client

    def _secret_exists(self, org_id, project_id, secret_id):
        """Check if a secret already exists."""
        try:
            resp = self.client.get(
                f'/ng/api/v2/secrets/{secret_id}',
                params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
            )
            return resp and resp.status_code == 200
        except Exception:
            return False

    def ensure_secrets(self, org_id, project_id, secrets_config):
        """Create secret references for all configured secrets.

        Note: This creates the secret metadata in Harness. The actual
        secret values must be set manually via the Harness UI or CLI,
        or passed via the --secrets-from-env flag.
        """
        for secret in secrets_config:
            secret_id = secret['name']
            if self._secret_exists(org_id, project_id, secret_id):
                logger.info(f"Secret '{secret_id}' already exists, skipping")
                continue

            logger.info(f"Creating secret reference '{secret_id}'")
            secret_type = secret.get('type', 'SecretText')

            if secret_type == 'SecretText':
                payload = self._build_secret_text_payload(org_id, project_id, secret)
            elif secret_type == 'SecretFile':
                payload = self._build_secret_file_payload(org_id, project_id, secret)
            else:
                logger.warning(f"Unknown secret type '{secret_type}', skipping")
                continue

            self.client.post(
                '/ng/api/v2/secrets',
                data=json.dumps(payload),
                content_type='application/json',
                params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
            )

    def _build_secret_text_payload(self, org_id, project_id, secret):
        return {
            'secret': {
                'type': 'SecretText',
                'name': secret['name'],
                'identifier': secret['name'],
                'orgIdentifier': org_id,
                'projectIdentifier': project_id,
                'description': secret.get('description', ''),
                'tags': {'auto-onboarded': 'true'},
                'spec': {
                    'secretManagerIdentifier': 'harnessSecretManager',
                    'valueType': 'Inline',
                    'value': None,  # Must be set manually or via env
                },
            }
        }

    def _build_secret_file_payload(self, org_id, project_id, secret):
        return {
            'secret': {
                'type': 'SecretFile',
                'name': secret['name'],
                'identifier': secret['name'],
                'orgIdentifier': org_id,
                'projectIdentifier': project_id,
                'description': secret.get('description', ''),
                'tags': {'auto-onboarded': 'true'},
                'spec': {
                    'secretManagerIdentifier': 'harnessSecretManager',
                },
            }
        }
