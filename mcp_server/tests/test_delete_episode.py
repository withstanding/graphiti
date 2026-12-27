"""Unit coverage for the episode deletion MCP adapter."""

import inspect
import sys
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest
from graphiti_core import Graphiti

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import graphiti_mcp_server


class _FakeClient:
    """Stand-in whose remove_episode enforces the installed graphiti-core signature."""

    def __init__(self, error=None):
        self.calls = []
        self.error = error

    async def remove_episode(self, *args, **kwargs):
        inspect.signature(Graphiti.remove_episode).bind(self, *args, **kwargs)
        self.calls.append((args, kwargs))
        if self.error:
            raise self.error


def _serve(monkeypatch, client):
    service = Mock(get_client=AsyncMock(return_value=client))
    monkeypatch.setattr(graphiti_mcp_server, 'graphiti_service', service)


@pytest.mark.asyncio
async def test_delete_episode_calls_core_with_its_installed_signature(monkeypatch):
    # Regression: the server once passed group_id to a PyPI graphiti-core whose
    # remove_episode did not accept it, so every call raised TypeError.
    client = _FakeClient()
    _serve(monkeypatch, client)

    response = await graphiti_mcp_server.delete_episode('episode-1', group_id='coding-wiki')

    assert response == {'message': 'Episode with UUID episode-1 deleted successfully'}
    assert client.calls == [(('episode-1',), {'group_id': 'coding-wiki'})]


@pytest.mark.asyncio
async def test_delete_episode_requires_a_group(monkeypatch):
    client = _FakeClient()
    _serve(monkeypatch, client)

    with pytest.raises(TypeError):
        await graphiti_mcp_server.delete_episode('episode-1')
    response = await graphiti_mcp_server.delete_episode('episode-1', group_id='')

    assert response == {'error': 'group_id is required'}
    assert client.calls == []


@pytest.mark.asyncio
async def test_delete_episode_returns_error_response_when_core_delete_fails(monkeypatch):
    _serve(monkeypatch, _FakeClient(RuntimeError('not found')))

    response = await graphiti_mcp_server.delete_episode('episode-1', group_id='coding-wiki')

    assert 'not found' in response['error']
