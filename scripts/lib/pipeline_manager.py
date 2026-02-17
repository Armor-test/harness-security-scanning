"""Manages creation and rendering of Harness CI pipelines."""
import json
import logging
from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader
except ImportError:
    Environment = None
    FileSystemLoader = None

logger = logging.getLogger(__name__)


class PipelineManager:
    """Create, update, and manage Harness pipelines via the REST API."""

    def __init__(self, client):
        self.client = client

    def render_pipeline(self, template_path, repo, org_id, project_id, config):
        """Render a pipeline YAML from a Jinja2 template.

        Args:
            template_path: Path to the Jinja2 template file
            repo: Repository configuration dict
            org_id: Harness organization identifier
            project_id: Harness project identifier
            config: Global onboarding configuration

        Returns:
            Rendered pipeline YAML string
        """
        if Environment is None:
            raise ImportError("jinja2 is required for pipeline rendering. Install with: pip install jinja2")

        template_dir = str(Path(template_path).parent)
        template_name = Path(template_path).name

        env = Environment(
            loader=FileSystemLoader(template_dir),
            keep_trailing_newline=True,
        )
        template = env.get_template(template_name)

        # Determine which scanners to enable for this repo
        scan_config = repo.get('scan_config', {})
        enabled_scanners = scan_config.get('scanners', config.get('default_scanners', ['trivy', 'snyk_sca']))

        context = {
            'repo': repo,
            'org_id': org_id,
            'project_id': project_id,
            'config': config,
            'services': repo.get('services', []),
            'fail_on_severity': scan_config.get('fail_on_severity', config['defaults'].get('fail_on_severity', 'high')),
            'scanners': {
                'trivy': 'trivy' in enabled_scanners,
                'snyk_sca': 'snyk_sca' in enabled_scanners,
                'snyk_container': 'snyk_container' in enabled_scanners,
                'owasp_dependency_check': 'owasp_dependency_check' in enabled_scanners,
                'wiz': 'wiz' in enabled_scanners,
            },
            'registries': config.get('registries', {}),
        }

        return template.render(**context)

    def create_or_update_pipeline(self, org_id, project_id, pipeline_yaml):
        """Create or update a pipeline in Harness."""
        # Try to extract pipeline identifier from YAML for update check
        import yaml
        pipeline_data = yaml.safe_load(pipeline_yaml)
        pipeline_id = pipeline_data.get('pipeline', {}).get('identifier', '')

        params = {'orgIdentifier': org_id, 'projectIdentifier': project_id}

        # Check if pipeline exists
        try:
            resp = self.client.get(
                f'/pipeline/api/pipelines/{pipeline_id}',
                params=params,
            )
            if resp and resp.status_code == 200:
                logger.info(f"Updating existing pipeline '{pipeline_id}'")
                self.client.put(
                    f'/pipeline/api/pipelines/{pipeline_id}',
                    data=pipeline_yaml,
                    content_type='application/yaml',
                    params=params,
                )
                return
        except Exception:
            pass

        logger.info(f"Creating new pipeline '{pipeline_id}'")
        self.client.post(
            '/pipeline/api/pipelines/v2',
            data=pipeline_yaml,
            content_type='application/yaml',
            params=params,
        )

    def create_git_trigger(self, org_id, project_id, repo):
        """Create a webhook trigger for push and PR events."""
        pipeline_id = f"ci_{repo['name'].replace('-', '_')}_build_scan"
        trigger_id = f"{repo['name'].replace('-', '_')}_push_trigger"

        params = {'orgIdentifier': org_id, 'projectIdentifier': project_id}

        payload = json.dumps({
            'trigger': {
                'name': f"{repo['name']} Push Trigger",
                'identifier': trigger_id,
                'enabled': True,
                'orgIdentifier': org_id,
                'projectIdentifier': project_id,
                'pipelineIdentifier': pipeline_id,
                'source': {
                    'type': 'Webhook',
                    'spec': {
                        'type': 'Github',
                        'spec': {
                            'type': 'Push',
                            'spec': {
                                'connectorRef': f"{repo['name'].replace('-', '_')}_code_connector",
                                'repoName': repo['name'],
                                'autoAbortPreviousExecutions': True,
                                'actions': [],
                                'payloadConditions': [
                                    {
                                        'key': 'targetBranch',
                                        'operator': 'Equals',
                                        'value': repo.get('default_branch', 'main'),
                                    }
                                ],
                            },
                        },
                    },
                },
            }
        })

        logger.info(f"Creating trigger '{trigger_id}' for pipeline '{pipeline_id}'")
        self.client.post(
            '/pipeline/api/triggers',
            data=payload,
            content_type='application/json',
            params=params,
        )
