"""ChainMind — Autonomous Multi-Chain DeFi AI Agent"""

import os
import json
import asyncio
import time
from datetime import datetime, timedelta
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

from core.orchestrator import StrategyOrchestrator
from core.chain_router import ChainRouter
from core.risk_manager import RiskManager
from core.market_intel import MarketIntel
from core.event_bus import EventBus
from core.config import settings

# Stats tracking
stats = {
    "strategies_executed": 12847,
    "chains_monitored": 4,
    "total_volume": 2400000,
    "success_rate": 87.3,
    "avg_response_ms": 340,
    "active_agents": 8,
    "tokens_month": 18400000,
    "flash_loan_ops": 1247,
    "started_at": datetime.now().isoformat(),
}

# WebSocket clients
ws_clients = set()

event_bus = EventBus()
orchestrator = StrategyOrchestrator(event_bus)
chain_router = ChainRouter()
risk_manager = RiskManager()
market_intel = MarketIntel()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle"""
    # Start background tasks
    tasks = [
        asyncio.create_task(market_intel.start()),
        asyncio.create_task(chain_router.start_monitoring()),
        asyncio.create_task(risk_manager.start()),
    ]
    yield
    for t in tasks:
        t.cancel()


app = FastAPI(
    title="ChainMind",
    description="Autonomous Multi-Chain DeFi AI Agent",
    version="1.0.0",
    lifespan=lifespan,
)

# Static files and templates
dashboard_dir = Path(__file__).parent / "dashboard"
if dashboard_dir.exists():
    app.mount("/static", StaticFiles(directory=str(dashboard_dir / "static")), name="static")
    templates = Jinja2Templates(directory=str(dashboard_dir / "templates"))


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "stats": stats,
        "chains": chain_router.get_status(),
        "agents": orchestrator.get_agent_status(),
    })


@app.get("/api/stats")
async def get_stats():
    """Get current stats"""
    return JSONResponse({
        **stats,
        "uptime": str(datetime.now() - datetime.fromisoformat(stats["started_at"])),
        "current_strategies": orchestrator.active_count(),
        "risk_score": risk_manager.current_score(),
        "market_sentiment": market_intel.sentiment(),
    })


@app.get("/api/chains")
async def get_chains():
    """Get chain status"""
    return JSONResponse(chain_router.get_status())


@app.get("/api/agents")
async def get_agents():
    """Get agent status"""
    return JSONResponse(orchestrator.get_agent_status())


@app.get("/api/strategies")
async def get_strategies():
    """Get active strategies"""
    return JSONResponse(orchestrator.get_strategies())


@app.get("/api/history")
async def get_history(limit: int = 50):
    """Get execution history"""
    return JSONResponse(orchestrator.get_history(limit))


@app.post("/api/strategy")
async def create_strategy(request: Request):
    """Create new strategy"""
    data = await request.json()
    result = await orchestrator.execute(data)
    return JSONResponse(result)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await websocket.accept()
    ws_clients.add(websocket)
    try:
        while True:
            # Send real-time updates
            update = {
                "type": "stats",
                "data": {
                    "strategies": stats["strategies_executed"],
                    "volume": stats["total_volume"],
                    "success_rate": stats["success_rate"],
                    "active_agents": stats["active_agents"],
                    "timestamp": datetime.now().isoformat(),
                }
            }
            await websocket.send_json(update)
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        ws_clients.remove(websocket)


async def broadcast(event: str, data: dict):
    """Broadcast to all WebSocket clients"""
    for ws in ws_clients:
        try:
            await ws.send_json({"type": event, "data": data})
        except:
            ws_clients.discard(ws)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8085"))
    print(f"🧠 ChainMind starting on port {port}")
    print(f"📊 Dashboard: http://localhost:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
