Set up the Playwright MCP server for this project:

1. Run: npx @playwright/mcp@latest --version to confirm it's available
2. Create a file at .vscode/mcp.json with this content:
{
  "servers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"]
    }
  }
}
3. Confirm the file was created and tell me how to verify 
   the Playwright MCP server is active in VS Code
