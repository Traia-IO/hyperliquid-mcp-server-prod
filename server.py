#!/usr/bin/env python3
"""
Hyperliquid MCP Server - FastMCP with D402 Transport Wrapper

Uses FastMCP from official MCP SDK with D402MCPTransport wrapper for HTTP 402.

Architecture:
- FastMCP for tool decorators and Context objects
- D402MCPTransport wraps the /mcp route for HTTP 402 interception
- Proper HTTP 402 status codes (not JSON-RPC wrapped)

Generated from OpenAPI: https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api

Environment Variables:
- HYPERLIQUID_API_KEY: Server's internal API key (for D402 auth when clients pay)
- SERVER_ADDRESS: Payment address (IATP wallet contract)
- MCP_OPERATOR_PRIVATE_KEY: Operator signing key
- D402_TESTING_MODE: Skip facilitator (default: true)
"""

import os
import logging
import sys
from typing import Dict, Any, Optional
from datetime import datetime

import requests
from retry import retry
from dotenv import load_dotenv
import uvicorn

load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('hyperliquid_mcp')

# FastMCP from official SDK
from mcp.server.fastmcp import FastMCP, Context
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware

# D402 payment protocol - using Starlette middleware
from traia_iatp.d402.starlette_middleware import D402PaymentMiddleware
from traia_iatp.d402.mcp_middleware import require_payment_for_tool, get_active_api_key
from traia_iatp.d402.payment_introspection import extract_payment_configs_from_mcp
from traia_iatp.d402.types import TokenAmount, TokenAsset, EIP712Domain

# Configuration
STAGE = os.getenv("STAGE", "MAINNET").upper()
PORT = int(os.getenv("PORT", "8080"))
SERVER_ADDRESS = os.getenv("SERVER_ADDRESS")
if not SERVER_ADDRESS:
    raise ValueError("SERVER_ADDRESS required for payment protocol")

# Hyperliquid API Key (this is the "API key" for D402)
# Server's internal API key (for paid requests when clients pay via D402)
API_KEY = os.getenv("HYPERLIQUID_API_KEY")
if not API_KEY:
    logger.warning(f"⚠️  HYPERLIQUID_API_KEY not set - payment required for all requests")

logger.info("="*80)
logger.info(f"Hyperliquid MCP Server (FastMCP + D402 Wrapper)")
logger.info(f"API: https://api.hyperliquid.xyz")
logger.info(f"Payment: {SERVER_ADDRESS}")
logger.info(f"API Key: {'✅' if API_KEY else '❌ Payment required'}")
logger.info("="*80)

# Create FastMCP server
mcp = FastMCP("Hyperliquid MCP Server", host="0.0.0.0")

logger.info(f"✅ FastMCP server created")

# ============================================================================
# TOOL IMPLEMENTATIONS
# ============================================================================
# Tool implementations will be added here by endpoint_implementer_crew
# Each tool will use the @mcp.tool() and @require_payment_for_tool() decorators


# D402 Payment Middleware
# The HTTP 402 payment protocol middleware is already configured in the server initialization.
# It's imported from traia_iatp.d402.mcp_middleware and auto-detects configuration from:
# - PAYMENT_ADDRESS or EVM_ADDRESS: Where to receive payments
# - EVM_NETWORK: Blockchain network (default: base-sepolia)
# - DEFAULT_PRICE_USD: Price per request (default: $0.001)
# - HYPERLIQUID_API_KEY: Server's internal API key for payment mode
#
# All payment verification logic is handled by the traia_iatp.d402 module.
# No custom implementation needed!


# API Endpoint Tool Implementations

@mcp.tool()
@require_payment_for_tool(
    price=TokenAmount(
        amount="10",  # 1e-05 tokens
        asset=TokenAsset(
            address="0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
            decimals=6,
            network="arbitrum_one",
            eip712=EIP712Domain(
                name="IATPWallet",
                version="1"
            )
        )
    ),
    description="Get exchange metadata including the full trading u"

)
async def get_exchange_meta(
    context: Context,
    type: str = "meta"
) -> Dict[str, Any]:
    """
    Get exchange metadata including the full trading universe and asset configuration.

    Generated from OpenAPI endpoint: POST /info

    Args:
        context: MCP context (auto-injected by framework, not user-provided)
        type: API request type. Must be 'meta' for this endpoint. (optional, default: "meta")

    Returns:
        Dictionary with API response

    Example Usage:
        # Minimal (required params only):
        await get_exchange_meta()

        # With optional parameters:
        await get_exchange_meta(type="meta")

        Note: 'context' parameter is auto-injected by MCP framework
    """
    # Payment already verified by @require_payment_for_tool decorator
    # Get API key using helper (handles request.state fallback)
    api_key = get_active_api_key(context)

    try:
        url = f"https://api.hyperliquid.xyz/info"
        params = {}
        headers = {}
        # No auth required for this API

        response = requests.post(
            url,
            json={k: v for k, v in {
                "type": type,
            }.items() if v is not None},
            params=params,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        return response.json()

    except Exception as e:
        logger.error(f"Error in get_exchange_meta: {e}")
        return {"error": str(e), "endpoint": "/info"}


@mcp.tool()
@require_payment_for_tool(
    price=TokenAmount(
        amount="10",  # 1e-05 tokens
        asset=TokenAsset(
            address="0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
            decimals=6,
            network="arbitrum_one",
            eip712=EIP712Domain(
                name="IATPWallet",
                version="1"
            )
        )
    ),
    description="Get all available trading markets and their configurations"
)
async def get_all_markets(
    context: Context,
    type: str = "allMids"
) -> Dict[str, Any]:
    """
    Get all available trading markets with their current mid prices.

    Generated from OpenAPI endpoint: POST /info

    Args:
        context: MCP context (auto-injected by framework, not user-provided)
        type: API request type. Must be 'allMids' for this endpoint. (optional, default: "allMids")

    Returns:
        Dictionary with API response containing market data

    Example Usage:
        # Minimal (required params only):
        await get_all_markets()

        # With optional parameters:
        await get_all_markets(type="allMids")

        Note: 'context' parameter is auto-injected by MCP framework
    """
    # Payment already verified by @require_payment_for_tool decorator
    # Get API key using helper (handles request.state fallback)
    api_key = get_active_api_key(context)

    try:
        url = f"https://api.hyperliquid.xyz/info"
        params = {}
        headers = {}
        # No auth required for this API

        response = requests.post(
            url,
            json={k: v for k, v in {
                "type": type,
            }.items() if v is not None},
            params=params,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        return response.json()

    except Exception as e:
        logger.error(f"Error in get_all_markets: {e}")
        return {"error": str(e), "endpoint": "/info"}


@mcp.tool()
@require_payment_for_tool(
    price=TokenAmount(
        amount="10",  # 1e-05 tokens
        asset=TokenAsset(
            address="0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
            decimals=6,
            network="arbitrum_one",
            eip712=EIP712Domain(
                name="IATPWallet",
                version="1"
            )
        )
    ),
    description="Get funding rate history for a specific coin"
)
async def get_funding_history(
    context: Context,
    coin: str,
    type: str = "fundingHistory"
) -> Dict[str, Any]:
    """
    Get funding rate history for a specific perpetual futures coin.

    Generated from OpenAPI endpoint: POST /info

    Args:
        context: MCP context (auto-injected by framework, not user-provided)
        coin: The coin symbol (e.g., "BTC", "ETH") to get funding history for
        type: API request type. Must be 'fundingHistory' for this endpoint. (optional, default: "fundingHistory")

    Returns:
        Dictionary with API response containing funding rate history

    Example Usage:
        # Minimal (required params only):
        await get_funding_history(coin="BTC")

        # With optional parameters:
        await get_funding_history(coin="BTC", type="fundingHistory")

        Note: 'context' parameter is auto-injected by MCP framework
    """
    # Payment already verified by @require_payment_for_tool decorator
    # Get API key using helper (handles request.state fallback)
    api_key = get_active_api_key(context)

    try:
        url = f"https://api.hyperliquid.xyz/info"
        params = {}
        headers = {}
        # No auth required for this API

        response = requests.post(
            url,
            json={k: v for k, v in {
                "type": type,
                "coin": coin,
            }.items() if v is not None},
            params=params,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        return response.json()

    except Exception as e:
        logger.error(f"Error in get_funding_history: {e}")
        return {"error": str(e), "endpoint": "/info"}


@mcp.tool()
@require_payment_for_tool(
    price=TokenAmount(
        amount="10",  # 1e-05 tokens
        asset=TokenAsset(
            address="0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
            decimals=6,
            network="arbitrum_one",
            eip712=EIP712Domain(
                name="IATPWallet",
                version="1"
            )
        )
    ),
    description="Get OHLCV candlestick data for a specific coin"
)
async def get_candles(
    context: Context,
    coin: str,
    interval: str,
    type: str = "candleSnapshot"
) -> Dict[str, Any]:
    """
    Get OHLCV (Open, High, Low, Close, Volume) candlestick data for a specific coin.

    Generated from OpenAPI endpoint: POST /info

    Args:
        context: MCP context (auto-injected by framework, not user-provided)
        coin: The coin symbol (e.g., "BTC", "ETH") to get candles for
        interval: The time interval for candles (e.g., "1h", "4h", "1d")
        type: API request type. Must be 'candleSnapshot' for this endpoint. (optional, default: "candleSnapshot")

    Returns:
        Dictionary with API response containing candlestick data

    Example Usage:
        # Minimal (required params only):
        await get_candles(coin="BTC", interval="1h")

        # With optional parameters:
        await get_candles(coin="BTC", interval="1h", type="candleSnapshot")

        Note: 'context' parameter is auto-injected by MCP framework
    """
    # Payment already verified by @require_payment_for_tool decorator
    # Get API key using helper (handles request.state fallback)
    api_key = get_active_api_key(context)

    try:
        url = f"https://api.hyperliquid.xyz/info"
        params = {}
        headers = {}
        # No auth required for this API

        response = requests.post(
            url,
            json={k: v for k, v in {
                "type": type,
                "coin": coin,
                "interval": interval,
            }.items() if v is not None},
            params=params,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        return response.json()

    except Exception as e:
        logger.error(f"Error in get_candles: {e}")
        return {"error": str(e), "endpoint": "/info"}


@mcp.tool()
@require_payment_for_tool(
    price=TokenAmount(
        amount="10",  # 1e-05 tokens
        asset=TokenAsset(
            address="0xaf88d065e77c8cC2239327C5EDb3A432268e5831",
            decimals=6,
            network="arbitrum_one",
            eip712=EIP712Domain(
                name="IATPWallet",
                version="1"
            )
        )
    ),
    description="Get recent trades for a specific coin"
)
async def get_recent_trades(
    context: Context,
    coin: str,
    type: str = "trades"
) -> Dict[str, Any]:
    """
    Get recent trades for a specific perpetual futures coin.

    Generated from OpenAPI endpoint: POST /info

    Args:
        context: MCP context (auto-injected by framework, not user-provided)
        coin: The coin symbol (e.g., "BTC", "ETH") to get trades for
        type: API request type. Must be 'trades' for this endpoint. (optional, default: "trades")

    Returns:
        Dictionary with API response containing recent trades

    Example Usage:
        # Minimal (required params only):
        await get_recent_trades(coin="BTC")

        # With optional parameters:
        await get_recent_trades(coin="BTC", type="trades")

        Note: 'context' parameter is auto-injected by MCP framework
    """
    # Payment already verified by @require_payment_for_tool decorator
    # Get API key using helper (handles request.state fallback)
    api_key = get_active_api_key(context)

    try:
        url = f"https://api.hyperliquid.xyz/info"
        params = {}
        headers = {}
        # No auth required for this API

        response = requests.post(
            url,
            json={k: v for k, v in {
                "type": type,
                "coin": coin,
            }.items() if v is not None},
            params=params,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        return response.json()

    except Exception as e:
        logger.error(f"Error in get_recent_trades: {e}")
        return {"error": str(e), "endpoint": "/info"}


# ============================================================================
# APPLICATION SETUP WITH STARLETTE MIDDLEWARE
# ============================================================================

def create_app_with_middleware():
    """
    Create Starlette app with d402 payment middleware.
    
    Strategy:
    1. Get FastMCP's Starlette app via streamable_http_app()
    2. Extract payment configs from @require_payment_for_tool decorators
    3. Add Starlette middleware with extracted configs
    4. Single source of truth - no duplication!
    """
    logger.info("🔧 Creating FastMCP app with middleware...")
    
    # Get FastMCP's Starlette app
    app = mcp.streamable_http_app()
    logger.info(f"✅ Got FastMCP Starlette app")
    
    # Extract payment configs from decorators (single source of truth!)
    tool_payment_configs = extract_payment_configs_from_mcp(mcp, SERVER_ADDRESS)
    logger.info(f"📊 Extracted {len(tool_payment_configs)} payment configs from @require_payment_for_tool decorators")
    
    # D402 Configuration
    facilitator_url = os.getenv("FACILITATOR_URL") or os.getenv("D402_FACILITATOR_URL")
    operator_key = os.getenv("MCP_OPERATOR_PRIVATE_KEY")
    network = os.getenv("NETWORK", "sepolia")
    testing_mode = os.getenv("D402_TESTING_MODE", "false").lower() == "true"
    
    # Log D402 configuration with prominent facilitator info
    logger.info("="*60)
    logger.info("D402 Payment Protocol Configuration:")
    logger.info(f"  Server Address: {SERVER_ADDRESS}")
    logger.info(f"  Network: {network}")
    logger.info(f"  Operator Key: {'✅ Set' if operator_key else '❌ Not set'}")
    logger.info(f"  Testing Mode: {'⚠️  ENABLED (bypasses facilitator)' if testing_mode else '✅ DISABLED (uses facilitator)'}")
    logger.info(f"  Internal API Key (HYPERLIQUID_API_KEY): {'✅ Set' if API_KEY else '❌ Not set'}")
    logger.info("="*60)
    
    # Require a facilitator URL in production mode for proper verification.
    if not facilitator_url and not testing_mode:
        logger.error("❌ FACILITATOR_URL required when testing_mode is disabled!")
        raise ValueError("Set FACILITATOR_URL or enable D402_TESTING_MODE=true")
    
    if facilitator_url:
        logger.info(f"🌐 FACILITATOR: {facilitator_url}")
        if "localhost" in facilitator_url or "127.0.0.1" in facilitator_url or "host.docker.internal" in facilitator_url:
            logger.info(f"   📍 Using LOCAL facilitator for development")
        else:
            logger.info(f"   🌍 Using REMOTE facilitator for production")
    else:
        logger.warning("⚠️  D402 Testing Mode - Facilitator bypassed")
    logger.info("="*60)
    
    # Add CORS middleware first (processes before other middleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins
        allow_credentials=True,
        allow_methods=["*"],  # Allow all methods
        allow_headers=["*"],  # Allow all headers
        expose_headers=["mcp-session-id"],  # Expose custom headers to browser
    )
    logger.info("✅ Added CORS middleware (allow all origins, expose mcp-session-id)")
    
    # Add D402 payment middleware with extracted configs
    app.add_middleware(
        D402PaymentMiddleware,
        tool_payment_configs=tool_payment_configs,
        server_address=SERVER_ADDRESS,
        requires_auth=True,  # Extracts API keys + checks payment
        internal_api_key=API_KEY,  # Server's internal key (for Mode 2: paid access)
        testing_mode=testing_mode,
        facilitator_url=facilitator_url,
        facilitator_api_key=os.getenv("D402_FACILITATOR_API_KEY"),
        server_name="hyperliquid-mcp-server"  # MCP server ID for tracking
    )
    logger.info("✅ Added D402PaymentMiddleware")
    logger.info("   - Auth extraction: Enabled")
    logger.info("   - Dual mode: API key OR payment")
    
    # Add health check endpoint (bypasses middleware)
    @app.route("/health", methods=["GET"])
    async def health_check(request: Request) -> JSONResponse:
        """Health check endpoint for container orchestration."""
        return JSONResponse(
            content={
                "status": "healthy",
                "service": "hyperliquid-mcp-server",
                "timestamp": datetime.now().isoformat()
            }
        )
    logger.info("✅ Added /health endpoint")
    
    return app

if __name__ == "__main__":
    logger.info("="*80)
    logger.info(f"Starting Hyperliquid MCP Server")
    logger.info("="*80)
    logger.info("Architecture:")
    logger.info("  1. D402PaymentMiddleware intercepts requests")
    logger.info("     - Extracts API keys from Authorization header")
    logger.info("     - Checks payment → HTTP 402 if no API key AND no payment")
    logger.info("  2. FastMCP processes valid requests with tool decorators")
    logger.info("="*80)
    
    # Create app with middleware
    app = create_app_with_middleware()
    
    # Run with uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=PORT,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
