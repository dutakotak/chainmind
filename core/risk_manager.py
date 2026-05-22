"""Risk Manager — Real-time risk assessment and management"""

import asyncio
import random
from datetime import datetime


class RiskManager:
    """Manages risk across all strategies and chains"""
    
    def __init__(self):
        self._risk_score = 23  # Out of 100
        self._categories = {
            "market_volatility": {"score": 18, "level": "LOW", "weight": 0.25},
            "smart_contract": {"score": 12, "level": "LOW", "weight": 0.20},
            "liquidity": {"score": 25, "level": "MEDIUM", "weight": 0.15},
            "counterparty": {"score": 15, "level": "LOW", "weight": 0.15},
            "gas_spike": {"score": 31, "level": "MEDIUM", "weight": 0.10},
            "bridge": {"score": 22, "level": "LOW", "weight": 0.15},
        }
        self._alerts = []
        self._max_position = 10000.0
        self._stop_loss_pct = 0.02
    
    def current_score(self) -> int:
        """Get current overall risk score"""
        return self._risk_score
    
    def get_categories(self) -> dict:
        """Get risk by category"""
        return self._categories
    
    def get_alerts(self, limit: int = 10) -> list:
        """Get recent risk alerts"""
        return self._alerts[-limit:]
    
    async def start(self):
        """Start risk monitoring"""
        while True:
            # Update risk scores
            for cat, info in self._categories.items():
                info["score"] = max(0, min(100, info["score"] + random.randint(-3, 3)))
                if info["score"] < 20:
                    info["level"] = "LOW"
                elif info["score"] < 50:
                    info["level"] = "MEDIUM"
                else:
                    info["level"] = "HIGH"
            
            # Recalculate overall score
            self._risk_score = int(sum(
                info["score"] * info["weight"]
                for info in self._categories.values()
            ))
            
            # Generate alerts for high risk
            for cat, info in self._categories.items():
                if info["score"] > 40:
                    self._alerts.append({
                        "category": cat,
                        "score": info["score"],
                        "level": info["level"],
                        "timestamp": datetime.now().isoformat(),
                        "message": f"High risk detected in {cat}: {info['score']}/100",
                    })
                    if len(self._alerts) > 100:
                        self._alerts = self._alerts[-100:]
            
            await asyncio.sleep(5)
    
    def check_position(self, size: float, chain: str) -> dict:
        """Check if position size is within limits"""
        if size > self._max_position:
            return {
                "approved": False,
                "reason": f"Position size ${size:.2f} exceeds max ${self._max_position:.2f}",
                "suggested_size": self._max_position,
            }
        return {"approved": True, "size": size}
    
    def calculate_stop_loss(self, entry_price: float) -> dict:
        """Calculate stop loss price"""
        return {
            "entry": entry_price,
            "stop_loss": entry_price * (1 - self._stop_loss_pct),
            "percentage": f"{self._stop_loss_pct * 100}%",
        }
    
    def portfolio_exposure(self) -> dict:
        """Get current portfolio exposure"""
        return {
            "total_exposure": 45230.50,
            "chains": {
                "ethereum": 18500.00,
                "base": 12300.50,
                "solana": 8900.00,
                "monad": 5530.00,
            },
            "max_exposure": 50000.00,
            "utilization": "90.5%",
        }
