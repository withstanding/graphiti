"""A broken LLM or embedder setup must stop startup, not fall back to OpenAI (ADR 0006)."""

import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graphiti_core.llm_client import LLMClient

import graphiti_mcp_server
from config.schema import GraphitiConfig


@pytest.mark.asyncio
@pytest.mark.parametrize('broken', ['LLMClientFactory', 'EmbedderFactory'])
async def test_client_creation_error_is_fatal(monkeypatch, broken):
    core = Mock()
    monkeypatch.setattr(graphiti_mcp_server, 'Graphiti', core)
    for name in ('LLMClientFactory', 'EmbedderFactory', 'CrossEncoderFactory'):
        monkeypatch.setattr(graphiti_mcp_server, name, Mock())
    graphiti_mcp_server.LLMClientFactory.create.return_value = Mock(spec=LLMClient)
    getattr(graphiti_mcp_server, broken).create.side_effect = ValueError('no api key')
    service = graphiti_mcp_server.GraphitiService(GraphitiConfig())

    with pytest.raises(ValueError, match='no api key'):
        await service.initialize()

    core.assert_not_called()
    assert service.client is None
