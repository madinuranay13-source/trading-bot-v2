from datetime import datetime
import numpy as np


class Portfolio:
    def __init__(self, cash: float):
        self.initial_cash = float(cash)
        self.cash = float(cash)
        self.positions: dict[str, dict] = {}   # symbol -> {qty, avg_cost}
        self.history: list[dict] = []
        self.equity_curve: list[dict] = []     # timestamp + value snapshots

    # ── TRADES ──────────────────────────────

    def buy(self, symbol: str, price: float, qty: int = 1, strategy: str = "Manual"):
        cost = price * qty
        if self.cash < cost:
            return False
        self.cash -= cost
        if symbol in self.positions:
            pos = self.positions[symbol]
            total_qty = pos["qty"] + qty
            pos["avg_cost"] = (pos["avg_cost"] * pos["qty"] + price * qty) / total_qty
            pos["qty"] = total_qty
        else:
            self.positions[symbol] = {"qty": qty, "avg_cost": price}
        self.history.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": "BUY",
            "symbol": symbol,
            "price": round(price, 2),
            "qty": qty,
            "total": round(cost, 2),
            "strategy": strategy,
        })
        return True

    def sell(self, symbol: str, price: float, qty: int = 1, strategy: str = "Manual"):
        pos = self.positions.get(symbol)
        if not pos or pos["qty"] < qty:
            return False
        proceeds = price * qty
        pnl = (price - pos["avg_cost"]) * qty
        self.cash += proceeds
        pos["qty"] -= qty
        if pos["qty"] == 0:
            del self.positions[symbol]
        self.history.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": "SELL",
            "symbol": symbol,
            "price": round(price, 2),
            "qty": qty,
            "total": round(proceeds, 2),
            "pnl": round(pnl, 2),
            "strategy": strategy,
        })
        return True

    # ── VALUATION ───────────────────────────

    def value(self, prices: dict[str, float]) -> float:
        total = self.cash
        for symbol, pos in self.positions.items():
            total += prices.get(symbol, pos["avg_cost"]) * pos["qty"]
        return round(total, 2)

    def pnl(self, current_prices: dict[str, float]):
        total = self.value(current_prices)
        gain = total - self.initial_cash
        pct = (gain / self.initial_cash) * 100
        return round(gain, 2), round(pct, 2)

    def position_pnl(self, symbol: str, current_price: float) -> dict:
        pos = self.positions.get(symbol)
        if not pos:
            return {}
        unrealised = (current_price - pos["avg_cost"]) * pos["qty"]
        pct = (current_price - pos["avg_cost"]) / pos["avg_cost"] * 100
        return {
            "qty": pos["qty"],
            "avg_cost": round(pos["avg_cost"], 2),
            "current_price": round(current_price, 2),
            "market_value": round(current_price * pos["qty"], 2),
            "unrealised_pnl": round(unrealised, 2),
            "pnl_pct": round(pct, 2),
        }

    def snapshot(self, prices: dict[str, float]):
        self.equity_curve.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "value": self.value(prices),
        })

    # ── STATS ───────────────────────────────

    def trade_stats(self) -> dict:
        sells = [t for t in self.history if t["type"] == "SELL" and "pnl" in t]
        if not sells:
            return {"total_trades": len(self.history), "win_rate": 0,
                    "avg_pnl": 0, "best_trade": 0, "worst_trade": 0}
        pnls = [t["pnl"] for t in sells]
        wins = [p for p in pnls if p > 0]
        return {
            "total_trades": len(self.history),
            "completed_sells": len(sells),
            "win_rate": round(len(wins) / len(sells) * 100, 1),
            "avg_pnl": round(float(np.mean(pnls)), 2),
            "best_trade": round(max(pnls), 2),
            "worst_trade": round(min(pnls), 2),
            "total_realised": round(sum(pnls), 2),
        }
