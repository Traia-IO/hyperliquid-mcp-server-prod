# Hyperliquid MCP Server

This is an MCP (Model Context Protocol) server that provides access to the Hyperliquid API. It enables AI agents and LLMs to interact with Hyperliquid through standardized tools.

## Features

- 🔧 **MCP Protocol**: Built on the Model Context Protocol for seamless AI integration
- 🌐 **Market Data Access**: Provides tools for Hyperliquid perpetual futures data
- 🐳 **Docker Support**: Easy deployment with Docker and Docker Compose
- ⚡ **Async Operations**: Built with FastMCP for efficient async handling

## API Documentation

- **Hyperliquid Website**: https://api.hyperliquid.xyz
- **API Documentation**: https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api

## Available Tools

This server provides the following tools:

- **`get_exchange_meta`**: Get exchange metadata including the full trading universe and asset configuration
- **`get_all_markets`**: Get all available trading markets with their current mid prices
- **`get_funding_history`**: Get funding rate history for a specific perpetual futures coin (requires `coin` parameter)
- **`get_candles`**: Get OHLCV (Open, High, Low, Close, Volume) candlestick data for a specific coin (requires `coin` and `interval` parameters)
- **`get_recent_trades`**: Get recent trades for a specific perpetual futures coin (requires `coin` parameter)

## Installation

### Using Docker (Recommended)

1. Clone this repository:
   ```bash
   git clone https://github.com/Traia-IO/hyperliquid-mcp-server.git
   cd hyperliquid-mcp-server
   ```

2. Run with Docker:
   ```bash
   ./run_local_docker.sh
   ```

### Using Docker Compose

1. Create a `.env` file with your configuration:
   ```env
   PORT=8000
   ```

2. Start the server:
   ```bash
   docker-compose up
   ```

### Manual Installation

1. Install dependencies using `uv`:
   ```bash
   uv pip install -e .
   ```

2. Run the server:
   ```bash
   uv run python -m server
   ```

## Usage

### Health Check

Test if the server is running:
```bash
python mcp_health_check.py
```

### Using with CrewAI

```python
from traia_iatp.mcp.traia_mcp_adapter import create_mcp_adapter

# Connect to the MCP server
with create_mcp_adapter(
    url="http://localhost:8000/mcp/"
) as tools:
    # List all available tools
    for tool in tools:
        print(f"Available tool: {tool.name}")

    # Example: Get exchange metadata
    result = await tools.get_exchange_meta()
    print(result)

    # Example: Get all markets with mid prices
    markets = await tools.get_all_markets()
    print(markets)

    # Example: Get funding history for BTC
    funding = await tools.get_funding_history(coin="BTC")
    print(funding)

    # Example: Get candlestick data for ETH (1 hour intervals)
    candles = await tools.get_candles(coin="ETH", interval="1h")
    print(candles)

    # Example: Get recent trades for SOL
    trades = await tools.get_recent_trades(coin="SOL")
    print(trades)
```

## Development

### Testing the Server

1. Start the server locally
2. Run the health check: `python mcp_health_check.py`
3. Test individual tools using the CrewAI adapter

### Adding New Tools

To add new tools, edit `server.py` and:

1. Create API client functions for Hyperliquid endpoints
2. Add `@mcp.tool()` decorated functions
3. Update this README with the new tools
4. Update `deployment_params.json` with the tool names in the capabilities array

## Deployment

### Deployment Configuration

The `deployment_params.json` file contains the deployment configuration for this MCP server:

```json
{
  "github_url": "https://github.com/Traia-IO/hyperliquid-mcp-server",
  "mcp_server": {
    "name": "hyperliquid-mcp",
    "description": "Deployment of hyperliquid dex api - perpetual futures market data",
    "server_type": "streamable-http",
    "requires_api_key": false,
    "capabilities": [
      "get_exchange_meta",
      "get_all_markets",
      "get_funding_history",
      "get_candles",
      "get_recent_trades"
    ],
    "payment_protocol": "402"
  },
  "deployment_method": "cloud_run",
  "gcp_project_id": "traia-mcp-servers",
  "gcp_region": "us-central1",
  "tags": ["hyperliquid", "api", "mcp"],
  "ref": "main"
}
```

**Important**: Always update the `capabilities` array when you add or remove tools!

### Google Cloud Run

This server is designed to be deployed on Google Cloud Run. The deployment will:

1. Build a container from the Dockerfile
2. Deploy to Cloud Run with the specified configuration
3. Expose the `/mcp` endpoint for client connections

## Environment Variables

- `PORT`: Server port (default: 8000)
- `STAGE`: Environment stage (default: MAINNET, options: MAINNET, TESTNET)
- `LOG_LEVEL`: Logging level (default: INFO)
- `SERVER_ADDRESS`: Payment address (IATP wallet contract)
- `MCP_OPERATOR_PRIVATE_KEY`: Operator signing key for payment protocol
- `MCP_OPERATOR_ADDRESS`: Operator public address for settlement verification
- `D402_TESTING_MODE`: Skip facilitator for testing (default: false)
- `D402_FACILITATOR_URL`: Payment facilitator URL (optional if testing mode enabled)
- `D402_FACILITATOR_API_KEY`: Facilitator API key (optional)
- `DEFAULT_SETTLEMENT_TOKEN`: Default settlement token address
- `DEFAULT_SETTLEMENT_NETWORK`: Default settlement network
- `NETWORK`: Blockchain network (default: sepolia)

## Troubleshooting

1. **Server not starting**: Check Docker logs with `docker logs <container-id>`
2. **Connection errors**: Ensure the server is running on the expected port
3. **Tool errors**: Check the server logs for detailed error messages

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement new tools or improvements
4. Update the README and deployment_params.json
5. Submit a pull request

## License

[MIT License](LICENSE)
