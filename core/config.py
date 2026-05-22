"""Core configuration"""

import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class ChainConfig:
    name: str
    rpc_url: str
    chain_id: int
    native_token: str
    explorer_url: str


@dataclass
class AgentConfig:
    name: str
    model: str
    provider: str
    tokens_per_month: int
    temperature: float = 0.7


@dataclass
class Settings:
    # General
    app_name: str = "ChainMind"
    version: str = "1.0.0"
    debug: bool = False
    port: int = 8085
    
    # AI Models
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    mimo_api_key: str = os.getenv("MIMO_API_KEY", "")
    
    # Chains
    eth_rpc: str = os.getenv("ETH_RPC", "https://eth.llamarpc.com")
    base_rpc: str = os.getenv("BASE_RPC", "https://mainnet.base.org")
    solana_rpc: str = os.getenv("SOLANA_RPC", "https://api.mainnet-beta.solana.com")
    monad_rpc: str = os.getenv("MONAD_RPC", "https://rpc.monad.dev")
    
    # Risk
    max_position_size: float = 10000.0  # USD
    max_slippage: float = 0.05  # 5%
    max_gas_price: int = 100  # gwei
    stop_loss_pct: float = 0.02  # 2%
    
    # Strategy
    min_profit_threshold: float = 50.0  # USD
    max_concurrent_strategies: int = 5
    
    # Agent configs
    agents: List[AgentConfig] = field(default_factory=lambda: [
        AgentConfig("StrategyBrain", "mimo-v2.5", "xiaomi", 4200000),
        AgentConfig("ChainScanner", "claude-sonnet", "anthropic", 3100000),
        AgentConfig("RiskAnalyzer", "gpt-4o", "openai", 2800000),
        AgentConfig("MarketIntel", "mimo-v2.5", "xiaomi", 2400000),
        AgentConfig("ExecutionBot", "claude-haiku", "anthropic", 1900000),
        AgentConfig("ArbitrageHunter", "mimo-v2.5", "xiaomi", 1600000),
        AgentConfig("LiquidityTracker", "gpt-4o-mini", "openai", 1400000),
        AgentConfig("YieldOptimizer", "claude-sonnet", "anthropic", 1000000),
    ])
    
    chains: List[ChainConfig] = field(default_factory=lambda: [
        ChainConfig("Ethereum", "", 1, "ETH", "https://etherscan.io"),
        ChainConfig("Base", "", 8453, "ETH", "https://basescan.org"),
        ChainConfig("Solana", "", 0, "SOL", "https://solscan.io"),
        ChainConfig("Monad", "", 0, "MON", "https://monad.dev"),
    ])


settings = Settings()
