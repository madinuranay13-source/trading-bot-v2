from core.data import get_data
from core.strategy import generate_signal


class AutoTrader:
    def __init__(self, portfolio):
        self.portfolio = portfolio

    def scan_market(self, symbols: list, strategy_name: str = "Moving Average Crossover") -> list:
        opportunities = []
        for symbol in symbols:
            try:
                df = get_data(symbol)
                if df is None or len(df) < 30:
                    continue
                result = generate_signal(df, strategy_name)
                price = float(df["Close"].iloc[-1])
                opportunities.append({
                    "symbol": symbol,
                    "price": round(price, 2),
                    "signal": result["signal"],
                    "confidence": result["confidence"],
                    "momentum": result["momentum"],
                    "volatility": result["volatility"],
                    "risk": result["risk"],
                })
            except Exception:
                continue
        opportunities.sort(key=lambda x: x["confidence"], reverse=True)
        return opportunities

    def auto_trade(self, symbols: list, strategy_name: str = "Moving Average Crossover") -> list:
        opportunities = self.scan_market(symbols, strategy_name)
        for stock in opportunities:
            symbol = stock["symbol"]
            signal = stock["signal"]
            price = stock["price"]
            risk = stock["risk"]
            confidence = stock["confidence"]

            if signal == "BUY" and confidence > 50:
                qty = 3 if risk == "LOW" else (2 if risk == "MEDIUM" else 1)
                self.portfolio.buy(symbol, price, qty, strategy=strategy_name)
            elif signal == "SELL" and confidence > 50:
                self.portfolio.sell(symbol, price, 1, strategy=strategy_name)

        return opportunities
