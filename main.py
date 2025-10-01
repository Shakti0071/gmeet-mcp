from mcp.server.fastmcp import FastMCP
from gmeet_mcp.gmeet_connector import register_tools

# Create an MCP server with a new name
mcp = FastMCP("Google Meet MCP")

# Register all the tools from the Google Meet connector
register_tools(mcp)

# You can add more register_tools(mcp) calls here for other connectors
# like Slack or WhatsApp in the future.