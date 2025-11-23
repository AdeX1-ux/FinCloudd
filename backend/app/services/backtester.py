"""
Distributed Backtesting Engine
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Backtester:
    """
    Portfolio backtesting engine
    """
    
    def __init__(
        self,
        prices_data: pd.DataFrame,
        initial_capital: float = 100000.0,
        transaction_cost: float = 0.001,
        rebalance_frequency: str = "monthly"
    ):
        """
        Initialize backtester
        
        Args:
            prices_data: DataFrame with asset prices (columns = symbols, index = dates)
            initial_capital: Starting capital
            transaction_cost: Transaction cost as fraction (e.g., 0.001 = 0.1%)
            rebalance_frequency: "daily", "weekly", "monthly", "quarterly"
        """
        self.prices_data = prices_data.sort_index()
        self.initial_capital = initial_capital
        self.transaction_cost = transaction_cost
        self.rebalance_frequency = rebalance_frequency
        self.symbols = prices_data.columns.tolist()
        
        # Calculate returns
        self.returns_data = prices_data.pct_change().dropna()
    
    def _get_rebalance_dates(self) -> List[pd.Timestamp]:
        """Get rebalancing dates based on frequency"""
        dates = self.prices_data.index.tolist()
        
        if self.rebalance_frequency == "daily":
            return dates[1:]  # Skip first date
        
        elif self.rebalance_frequency == "weekly":
            return dates[1::5]  # Every 5 days
        
        elif self.rebalance_frequency == "monthly":
            rebalance_dates = []
            current_month = None
            for date in dates[1:]:
                if date.month != current_month:
                    rebalance_dates.append(date)
                    current_month = date.month
            return rebalance_dates
        
        elif self.rebalance_frequency == "quarterly":
            rebalance_dates = []
            current_quarter = None
            for date in dates[1:]:
                quarter = (date.month - 1) // 3
                if quarter != current_quarter:
                    rebalance_dates.append(date)
                    current_quarter = quarter
            return rebalance_dates
        
        else:
            return dates[1:]
    
    def run_backtest(self, weights: Dict[str, float]) -> Dict:
        """
        Run backtest with given portfolio weights
        
        Args:
            weights: Dictionary {symbol: weight}
            
        Returns:
            Dictionary with backtest results
        """
        logger.info(f"Running backtest with {len(weights)} assets")
        
        # Normalize weights
        total_weight = sum(weights.values())
        weights = {k: v / total_weight for k, v in weights.items()}
        
        # Ensure all symbols are in data
        weights = {k: v for k, v in weights.items() if k in self.symbols}
        
        # Get rebalance dates
        rebalance_dates = self._get_rebalance_dates()
        
        # Initialize tracking
        equity_curve = []
        portfolio_value = self.initial_capital
        current_weights = weights.copy()
        
        # Track positions
        positions = {symbol: 0.0 for symbol in self.symbols}
        
        # Iterate through dates
        for i, date in enumerate(self.prices_data.index):
            # Update portfolio value based on price changes
            if i > 0:
                prev_date = self.prices_data.index[i - 1]
                for symbol in self.symbols:
                    if positions[symbol] > 0:
                        price_change = (
                            self.prices_data.loc[date, symbol] /
                            self.prices_data.loc[prev_date, symbol]
                        )
                        portfolio_value += positions[symbol] * (price_change - 1) * self.prices_data.loc[prev_date, symbol]
            
            # Rebalance if needed
            if date in rebalance_dates or i == 0:
                # Calculate target positions
                target_positions = {}
                for symbol, weight in current_weights.items():
                    target_value = portfolio_value * weight
                    target_positions[symbol] = target_value / self.prices_data.loc[date, symbol]
                
                # Calculate transaction costs
                transaction_value = 0
                for symbol in self.symbols:
                    position_change = abs(target_positions.get(symbol, 0) - positions.get(symbol, 0))
                    if position_change > 0:
                        transaction_value += position_change * self.prices_data.loc[date, symbol]
                
                transaction_cost_amount = transaction_value * self.transaction_cost
                portfolio_value -= transaction_cost_amount
                
                # Update positions
                positions = target_positions
            
            # Record equity curve
            equity_curve.append({
                "date": date.strftime("%Y-%m-%d"),
                "value": portfolio_value
            })
        
        # Calculate returns series
        equity_df = pd.DataFrame(equity_curve)
        equity_df['date'] = pd.to_datetime(equity_df['date'])
        equity_df.set_index('date', inplace=True)
        returns_series = equity_df['value'].pct_change().dropna()
        
        # Calculate metrics
        total_return = (portfolio_value - self.initial_capital) / self.initial_capital
        n_years = len(self.prices_data) / 252
        annualized_return = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0
        
        volatility = returns_series.std() * np.sqrt(252)
        
        # Sharpe ratio
        risk_free_rate = 0.02
        sharpe_ratio = (annualized_return - risk_free_rate) / volatility if volatility > 0 else 0
        
        # Sortino ratio
        downside_returns = returns_series[returns_series < 0]
        downside_std = downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 else 0
        sortino_ratio = (annualized_return - risk_free_rate) / downside_std if downside_std > 0 else 0
        
        # Maximum drawdown
        cumulative = (1 + returns_series).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = abs(drawdown.min())
        
        # Value at Risk (95%)
        var_95 = np.percentile(returns_series, 5) * np.sqrt(252)
        
        # Conditional VaR
        cvar_95 = returns_series[returns_series <= np.percentile(returns_series, 5)].mean() * np.sqrt(252)
        
        # Drawdown series
        drawdown_series = [
            {"date": date.strftime("%Y-%m-%d"), "value": float(dd)}
            for date, dd in zip(cumulative.index, drawdown.values)
        ]
        
        return {
            "equity_curve": equity_curve,
            "returns_series": returns_series.tolist(),
            "drawdown_series": drawdown_series,
            "total_return": float(total_return),
            "annualized_return": float(annualized_return),
            "sharpe_ratio": float(sharpe_ratio),
            "sortino_ratio": float(sortino_ratio),
            "max_drawdown": float(max_drawdown),
            "volatility": float(volatility),
            "var_95": float(var_95),
            "cvar_95": float(cvar_95),
            "final_value": float(portfolio_value),
            "initial_capital": float(self.initial_capital)
        }

