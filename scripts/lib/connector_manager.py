"""Manages creation and verification of Harness connectors."""
import json
import logging

logger = logging.getLogger(__name__)


class ConnectorManager:
    """Create and manage Harness connectors via the REST API."""

    def __init__(self, client):
        self.client = client

    def _connector_exists(self, org_id, project_id, connector_id):
        """Check if a connector already exists."""
        try:
            resp = self.client.get(
                f'/ng/api/connectors/{connector_id}',
                params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
            )
            return resp and resp.status_code == 200
        except Exception:
            return False

    def _create_connector(self, org_id, project_id, payload):
        """Create a connector via the Harness API."""
        connector_id = payload['connector']['identifier']
        if self._connector_exists(org_id, project_id, connector_id):
            logger.info(f"Connector '{connector_id}' already exists, skipping")
            return

        logger.info(f"Creating connector '{connector_id}'")
        payload['connector']['orgIdentifier'] = org_id
        payload['connector']['projectIdentifier'] = project_id
        self.client.post(
            '/ng/api/connectors',
            data=json.dumps(payload),
            content_type='application/json',
            params={'orgIdentifier': org_id, 'projectIdentifier': project_id},
        )

    def ensure_code_repo_connector(self, org_id, project_id, repo):
        """Create a code repository connector (GitHub/GitLab/Bitbucket)."""
        provider = repo.get('provider', 'github')
        connector_type = {
            'github': 'Github',
            'gitlab': 'Gitlab',
            'bitbucket': 'Bitbucket',
        }.get(provider, 'Github')

        payload = {
            'connector': {
                'name': f"{repo['name']}-code-repo",
                'identifier': f"{repo['name'].replace('-', '_')}_code_connector",
                'type': connector_type,
                'spec': {
                    'url': repo['url'],
                    'type': 'Repo',
                    'authentication': {
                        'type': 'Http',
                        'spec': {
                            'type': 'UsernameToken',
                            'spec': {
                                'username': f'<+secrets.getValue("{provider}_username")>',
                                'tokenRef': f'{provider}_pat_token',
                            },
                        },
                    },
                    'apiAccess': {
                        'type': 'Token',
                        'spec': {'tokenRef': f'{provider}_pat_token'},
                    },
                    'executeOnDelegate': False,
                },
            }
        }
        self._create_connector(org_id, project_id, payload)

    def ensure_registry_connectors(self, org_id, project_id, registries):
        """Create all configured registry connectors."""
        for reg_name, reg_config in registries.items():
            reg_type = reg_config['type']

            if reg_type == 'DockerRegistry':
                payload = self._build_docker_connector_payload(reg_name, reg_config)
            elif reg_type == 'Aws':
                payload = self._build_aws_connector_payload(reg_name, reg_config)
            elif reg_type == 'Gcp':
                payload = self._build_gcp_connector_payload(reg_name, reg_config)
            else:
                logger.warning(f"Unknown registry type '{reg_type}' for '{reg_name}', skipping")
                continue

            self._create_connector(org_id, project_id, payload)

    def _build_docker_connector_payload(self, name, config):
        return {
            'connector': {
                'name': name.replace('_', ' ').title(),
                'identifier': f"{name}_connector",
                'type': 'DockerRegistry',
                'spec': {
                    'dockerRegistryUrl': config['url'],
                    'providerType': config.get('provider', 'DockerHub'),
                    'auth': {
                        'type': 'UsernamePassword',
                        'spec': {
                            'username': f'<+secrets.getValue("{config["username_secret"]}")>',
                            'passwordRef': config['password_secret'],
                        },
                    },
                    'executeOnDelegate': False,
                },
            }
        }

    def _build_aws_connector_payload(self, name, config):
        return {
            'connector': {
                'name': name.replace('_', ' ').title(),
                'identifier': f"{name}_connector",
                'type': 'Aws',
                'spec': {
                    'credential': {
                        'type': 'ManualConfig',
                        'spec': {
                            'accessKeyRef': config['access_key_secret'],
                            'secretKeyRef': config['secret_key_secret'],
                        },
                    },
                    'region': config.get('region', 'us-east-1'),
                    'executeOnDelegate': False,
                },
            }
        }

    def _build_gcp_connector_payload(self, name, config):
        return {
            'connector': {
                'name': name.replace('_', ' ').title(),
                'identifier': f"{name}_connector",
                'type': 'Gcp',
                'spec': {
                    'credential': {
                        'type': 'ManualConfig',
                        'spec': {
                            'secretKeyRef': config['service_account_secret'],
                        },
                    },
                    'executeOnDelegate': False,
                },
            }
        }
