#!/usr/bin/env python3
"""
Harness CI Pipeline Bulk Onboarding Script

Automates the creation of Harness projects, connectors, pipelines,
triggers, and OPA policy sets for multiple repositories.

Usage:
    python onboard.py \
        --config config/onboarding-config.yaml \
        --repos config/repos.yaml \
        --account-id <HARNESS_ACCOUNT_ID> \
        --api-key <HARNESS_API_KEY>

    python onboard.py \
        --config config/onboarding-config.yaml \
        --repos config/repos.yaml \
        --account-id <HARNESS_ACCOUNT_ID> \
        --api-key <HARNESS_API_KEY> \
        --dry-run
"""
import argparse
import logging
import sys
from pathlib import Path

import yaml

from lib.harness_client import HarnessClient
from lib.connector_manager import ConnectorManager
from lib.pipeline_manager import PipelineManager
from lib.secret_manager import SecretManager
from lib.policy_manager import PolicyManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
)
logger = logging.getLogger('onboard')


def validate_config(config, repos):
    """Validate onboarding configuration before proceeding."""
    errors = []

    if 'defaults' not in config:
        errors.append("Missing 'defaults' section in onboarding config")
    if 'registries' not in config:
        errors.append("Missing 'registries' section in onboarding config")
    if 'secrets' not in config:
        errors.append("Missing 'secrets' section in onboarding config")
    if 'repositories' not in repos:
        errors.append("Missing 'repositories' section in repos config")
    else:
        for i, repo in enumerate(repos['repositories']):
            if 'name' not in repo:
                errors.append(f"Repository at index {i} missing 'name'")
            if 'url' not in repo:
                errors.append(f"Repository at index {i} missing 'url'")

    if errors:
        for err in errors:
            logger.error(err)
        return False
    return True


def onboard_repo(repo, config, client, connector_mgr, pipeline_mgr, secret_mgr, policy_mgr, dry_run=False):
    """Onboard a single repository into Harness."""
    org_id = repo.get('org_id', config['defaults']['org_id'])
    project_id = repo.get('project_id', repo['name'].replace('-', '_'))

    logger.info(f"{'[DRY RUN] ' if dry_run else ''}Onboarding repo: {repo['name']}")
    logger.info(f"  Org: {org_id}, Project: {project_id}")

    if dry_run:
        logger.info("  Would create: project, connectors, secrets, pipeline, trigger, policies")
        return True

    try:
        # Step 1: Create/verify project
        logger.info(f"  Step 1/6: Ensuring project exists...")
        client.ensure_project(org_id, project_id, repo['name'])

        # Step 2: Create secrets for scanner tokens
        logger.info(f"  Step 2/6: Creating secret references...")
        secret_mgr.ensure_secrets(org_id, project_id, config['secrets'])

        # Step 3: Create connectors
        logger.info(f"  Step 3/6: Creating connectors...")
        connector_mgr.ensure_code_repo_connector(org_id, project_id, repo)
        connector_mgr.ensure_registry_connectors(org_id, project_id, config['registries'])

        # Step 4: Create pipeline from template
        logger.info(f"  Step 4/6: Creating pipeline...")
        pipeline_template = config.get('pipeline_template')
        if pipeline_template:
            pipeline_yaml = pipeline_mgr.render_pipeline(
                template_path=pipeline_template,
                repo=repo,
                org_id=org_id,
                project_id=project_id,
                config=config,
            )
            pipeline_mgr.create_or_update_pipeline(org_id, project_id, pipeline_yaml)
        else:
            logger.warning("  No pipeline template configured, skipping pipeline creation")

        # Step 5: Create trigger
        logger.info(f"  Step 5/6: Creating git trigger...")
        pipeline_mgr.create_git_trigger(org_id, project_id, repo)

        # Step 6: Apply policy sets
        logger.info(f"  Step 6/6: Applying policy sets...")
        policy_mgr.ensure_policy_sets(org_id, project_id, config.get('policies', {}))

        logger.info(f"  Successfully onboarded '{repo['name']}'")
        return True

    except Exception as e:
        logger.error(f"  Failed to onboard '{repo['name']}': {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Bulk onboard repositories into Harness CI with security scanning',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('--config', required=True, help='Path to onboarding config YAML')
    parser.add_argument('--repos', required=True, help='Path to repos list YAML')
    parser.add_argument('--account-id', required=True, help='Harness account ID')
    parser.add_argument('--api-key', required=True, help='Harness API key token')
    parser.add_argument('--base-url', default='https://app.harness.io', help='Harness base URL')
    parser.add_argument('--dry-run', action='store_true', help='Validate without creating resources')
    args = parser.parse_args()

    # Load configurations
    config_path = Path(args.config)
    repos_path = Path(args.repos)

    if not config_path.exists():
        logger.error(f"Config file not found: {args.config}")
        sys.exit(1)
    if not repos_path.exists():
        logger.error(f"Repos file not found: {args.repos}")
        sys.exit(1)

    config = yaml.safe_load(config_path.read_text())
    repos = yaml.safe_load(repos_path.read_text())

    if not validate_config(config, repos):
        logger.error("Configuration validation failed. Exiting.")
        sys.exit(1)

    # Initialize clients
    client = HarnessClient(args.base_url, args.account_id, args.api_key)
    connector_mgr = ConnectorManager(client)
    pipeline_mgr = PipelineManager(client)
    secret_mgr = SecretManager(client)
    policy_mgr = PolicyManager(client)

    # Onboard each repository
    total = len(repos['repositories'])
    succeeded = 0
    failed = 0

    logger.info(f"Starting onboarding of {total} repositories...")
    if args.dry_run:
        logger.info("DRY RUN MODE - no resources will be created")

    for i, repo in enumerate(repos['repositories'], 1):
        logger.info(f"\n[{i}/{total}] Processing '{repo.get('name', 'unknown')}'")
        if onboard_repo(repo, config, client, connector_mgr, pipeline_mgr, secret_mgr, policy_mgr, args.dry_run):
            succeeded += 1
        else:
            failed += 1

    # Summary
    logger.info(f"\n{'=' * 50}")
    logger.info(f"Onboarding Summary:")
    logger.info(f"  Total:     {total}")
    logger.info(f"  Succeeded: {succeeded}")
    logger.info(f"  Failed:    {failed}")
    logger.info(f"{'=' * 50}")

    if failed > 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
