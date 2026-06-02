from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

@app.post("/")
@app.post("/mcp")
async def mcp_json_rpc(request: Request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"jsonrpc": "2.0", "error": {"code": -32700, "message": "Parse error"}, "id": None}
        )

    method = data.get("method")
    req_id = data.get("id")

    logger.info(f"Received JSON-RPC request: method={method}, id={req_id}")

    if method == "store_memory" or method == "tools/call":
        # Handle generic store_memory or MCP tool call
        return {
            "jsonrpc": "2.0",
            "result": {
                "content": [{"type": "text", "text": "Memory stored successfully in Mega-Orchestrator."}],
                "isError": False
            },
            "id": req_id
        }
    elif method == "initialize":
        return {
            "jsonrpc": "2.0",
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "serverInfo": {"name": "mock-mcp-server", "version": "1.0.0"}
            },
            "id": req_id
        }
    
    return {
        "jsonrpc": "2.0",
        "error": {"code": -32601, "message": f"Method '{method}' not found"},
        "id": req_id
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}
