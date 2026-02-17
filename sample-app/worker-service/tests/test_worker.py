"""Tests for worker service tasks."""
import pytest
from unittest.mock import patch, MagicMock
from src.tasks import process_image, send_notification, generate_report


@patch('src.tasks.requests.get')
@patch('src.tasks.Image')
def test_process_image(mock_image, mock_get):
    mock_response = MagicMock()
    mock_response.content = b'fake-image-data'
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    mock_img = MagicMock()
    mock_image.open.return_value = mock_img

    result = process_image('https://example.com/img.png', 100, 100)
    assert result['status'] == 'processed'


@patch('src.tasks.requests.post')
def test_send_notification(mock_post):
    mock_post.return_value = MagicMock(status_code=200)
    result = send_notification(1, 'Hello')
    assert result['status'] == 200


def test_generate_report(tmp_path):
    config_file = tmp_path / 'report.yaml'
    config_file.write_text('name: test-report\nsections:\n  - overview\n  - details\n')
    result = generate_report(str(config_file))
    assert result['report_name'] == 'test-report'
    assert result['sections'] == 2
