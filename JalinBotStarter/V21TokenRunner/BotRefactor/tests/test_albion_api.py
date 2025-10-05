"""
Tests for Albion API Service
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
import aiohttp
from src.services.albion_api import AlbionAPI


@pytest.fixture
def albion_api():
    """Create an AlbionAPI instance"""
    cities = ["Bridgewatch", "Thetford", "Lymhurst"]
    return AlbionAPI(
        items_json_url="https://example.com/items.json",
        cities=cities
    )


@pytest.mark.asyncio
async def test_load_items_success(albion_api):
    """Test successful items loading"""
    mock_response_data = '[{"ID": "T4_SWORD", "LocalizedNames": {"EN-US": "Sword"}}]'
    
    with patch('aiohttp.ClientSession.get') as mock_get:
        mock_response = AsyncMock()
        mock_response.text = AsyncMock(return_value=mock_response_data)
        mock_response.__aenter__.return_value = mock_response
        mock_get.return_value = mock_response
        
        await albion_api.load_items()
        
        assert albion_api.items_data is not None
        assert len(albion_api.items_data) == 1
        assert albion_api.items_data[0]["ID"] == "T4_SWORD"


@pytest.mark.asyncio
async def test_load_items_failure(albion_api):
    """Test items loading failure"""
    with patch('aiohttp.ClientSession.get') as mock_get:
        mock_response = AsyncMock()
        mock_response.text = AsyncMock(side_effect=Exception("Network error"))
        mock_response.__aenter__.return_value = mock_response
        mock_get.return_value = mock_response
        
        with pytest.raises(Exception):
            await albion_api.load_items()


@pytest.mark.asyncio
async def test_fetch_price_with_data(albion_api):
    """Test fetching price with valid data"""
    mock_translator = Mock()
    mock_translator.get_quality_translation.return_value = "Good"
    
    mock_response_data = [
        {
            "city": "Bridgewatch",
            "sell_price_min": 1000,
            "quality": 2
        }
    ]
    
    mock_session = AsyncMock(spec=aiohttp.ClientSession)
    mock_response = AsyncMock()
    mock_response.json = AsyncMock(return_value=mock_response_data)
    mock_response.__aenter__.return_value = mock_response
    mock_session.get.return_value = mock_response
    
    result = await albion_api.fetch_price(
        mock_session,
        "https://example.com/api",
        {},
        "T4_SWORD",
        mock_translator
    )
    
    assert len(result) == 1
    assert result[0][0] == "Bridgewatch"
    assert result[0][2] == 1000


@pytest.mark.asyncio
async def test_fetch_price_ignores_normal_quality(albion_api):
    """Test that normal quality (1) items are ignored"""
    mock_translator = Mock()
    
    mock_response_data = [
        {
            "city": "Bridgewatch",
            "sell_price_min": 1000,
            "quality": 1  # Normal quality - should be ignored
        }
    ]
    
    mock_session = AsyncMock(spec=aiohttp.ClientSession)
    mock_response = AsyncMock()
    mock_response.json = AsyncMock(return_value=mock_response_data)
    mock_response.__aenter__.return_value = mock_response
    mock_session.get.return_value = mock_response
    
    result = await albion_api.fetch_price(
        mock_session,
        "https://example.com/api",
        {},
        "T4_SWORD",
        mock_translator
    )
    
    assert len(result) == 0  # Normal quality ignored


@pytest.mark.asyncio
async def test_fetch_icon_success(albion_api):
    """Test successful icon fetching"""
    with patch('aiohttp.ClientSession.get') as mock_get:
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.read = AsyncMock(return_value=b"fake_image_data")
        mock_response.__aenter__.return_value = mock_response
        mock_get.return_value = mock_response
        
        with patch('PIL.Image.open') as mock_image_open:
            mock_image = Mock()
            mock_image.resize.return_value = mock_image
            mock_image_open.return_value = mock_image
            
            icon = await albion_api.fetch_icon("T4_SWORD@0")
            
            assert icon is not None
            mock_image.resize.assert_called_once_with((50, 50))


@pytest.mark.asyncio
async def test_fetch_icon_not_found(albion_api):
    """Test icon fetching when icon doesn't exist"""
    with patch('aiohttp.ClientSession.get') as mock_get:
        mock_response = AsyncMock()
        mock_response.status = 404
        mock_response.__aenter__.return_value = mock_response
        mock_get.return_value = mock_response
        
        icon = await albion_api.fetch_icon("INVALID_ITEM")
        
        assert icon is None
