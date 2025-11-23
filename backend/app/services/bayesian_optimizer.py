"""
Bayesian Optimization Engine
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Callable
from skopt import gp_minimize
from skopt.space import Real, Integer, Categorical
from skopt.acquisition import gaussian_ei, gaussian_pi, gaussian_lcb
from skopt.utils import use_named_args
import logging

logger = logging.getLogger(__name__)


class BayesianOptimizer:
    """
    Bayesian Optimization engine for portfolio optimization
    """
    
    def __init__(
        self,
        objective_func: Callable,
        search_space: Dict[str, Any],
        n_iterations: int = 100,
        n_initial_points: int = 10,
        acquisition_func: str = "EI"
    ):
        """
        Initialize Bayesian Optimizer
        
        Args:
            objective_func: Function to minimize (negative of what we want to maximize)
            search_space: Dictionary defining parameter bounds
            n_iterations: Number of optimization iterations
            n_initial_points: Number of random initial points
            acquisition_func: Acquisition function ("EI", "PI", "LCB")
        """
        self.objective_func = objective_func
        self.search_space = search_space
        self.n_iterations = n_iterations
        self.n_initial_points = n_initial_points
        self.acquisition_func = acquisition_func
        
        # Convert search space to skopt format
        self.space = self._build_space()
        
        # Optimization history
        self.history = []
    
    def _build_space(self) -> List:
        """Convert search space dict to skopt Space"""
        space = []
        for param_name, param_config in self.search_space.items():
            param_type = param_config.get("type", "real")
            
            if param_type == "real":
                space.append(Real(
                    low=param_config["low"],
                    high=param_config["high"],
                    name=param_name
                ))
            elif param_type == "integer":
                space.append(Integer(
                    low=param_config["low"],
                    high=param_config["high"],
                    name=param_name
                ))
            elif param_type == "categorical":
                space.append(Categorical(
                    categories=param_config["categories"],
                    name=param_name
                ))
        
        return space
    
    def _get_acquisition_func(self):
        """Get acquisition function"""
        if self.acquisition_func == "EI":
            return gaussian_ei
        elif self.acquisition_func == "PI":
            return gaussian_pi
        elif self.acquisition_func == "LCB":
            return gaussian_lcb
        else:
            return gaussian_ei
    
    def optimize(self) -> Dict[str, Any]:
        """
        Run Bayesian Optimization
        
        Returns:
            Dictionary with optimization results
        """
        logger.info(f"Starting Bayesian Optimization: {self.n_iterations} iterations")
        
        # Wrap objective function
        @use_named_args(dimensions=self.space)
        def objective_wrapper(**params):
            result = self.objective_func(params)
            self.history.append({
                "params": params.copy(),
                "score": result
            })
            return result
        
        # Run optimization
        result = gp_minimize(
            func=objective_wrapper,
            dimensions=self.space,
            n_calls=self.n_iterations,
            n_initial_points=self.n_initial_points,
            acq_func=self._get_acquisition_func(),
            random_state=42
        )
        
        # Extract best parameters
        best_params = {}
        for i, param_name in enumerate([dim.name for dim in self.space]):
            best_params[param_name] = result.x[i]
        
        return {
            "best_params": best_params,
            "best_score": result.fun,
            "optimization_history": self.history,
            "n_iterations": len(self.history),
            "convergence": result.func_vals.tolist()
        }


class PortfolioObjective:
    """
    Objective function for portfolio optimization
    """
    
    def __init__(
        self,
        returns_data: pd.DataFrame,
        objective_type: str = "sharpe",
        risk_free_rate: float = 0.02,
        constraints: Dict = None
    ):
        """
        Initialize portfolio objective function
        
        Args:
            returns_data: DataFrame with asset returns (columns = symbols, index = dates)
            objective_type: "sharpe", "sortino", "return", "min_volatility"
            risk_free_rate: Risk-free rate for Sharpe/Sortino
            constraints: Additional constraints (e.g., max_weight, min_weight)
        """
        self.returns_data = returns_data
        self.symbols = returns_data.columns.tolist()
        self.objective_type = objective_type
        self.risk_free_rate = risk_free_rate
        self.constraints = constraints or {}
        
        # Annualization factor
        self.n_periods = len(returns_data)
        self.annualization = np.sqrt(252) if self.n_periods > 252 else np.sqrt(self.n_periods)
    
    def _validate_weights(self, weights: np.ndarray) -> bool:
        """Validate portfolio weights"""
        # Sum to 1
        if not np.isclose(weights.sum(), 1.0, atol=1e-6):
            return False
        
        # Long-only constraint
        if np.any(weights < 0):
            return False
        
        # Max weight constraint
        max_weight = self.constraints.get("max_weight", 1.0)
        if np.any(weights > max_weight):
            return False
        
        # Min weight constraint
        min_weight = self.constraints.get("min_weight", 0.0)
        if np.any(weights < min_weight):
            return False
        
        return True
    
    def _calculate_sharpe(self, portfolio_returns: pd.Series) -> float:
        """Calculate Sharpe ratio"""
        excess_returns = portfolio_returns - (self.risk_free_rate / 252)
        if excess_returns.std() == 0:
            return 0.0
        sharpe = (excess_returns.mean() * 252) / (excess_returns.std() * self.annualization)
        return sharpe
    
    def _calculate_sortino(self, portfolio_returns: pd.Series) -> float:
        """Calculate Sortino ratio"""
        excess_returns = portfolio_returns - (self.risk_free_rate / 252)
        downside_returns = excess_returns[excess_returns < 0]
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return 0.0
        sortino = (excess_returns.mean() * 252) / (downside_returns.std() * self.annualization)
        return sortino
    
    def _calculate_max_drawdown(self, portfolio_returns: pd.Series) -> float:
        """Calculate maximum drawdown"""
        cumulative = (1 + portfolio_returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        return abs(drawdown.min())
    
    def __call__(self, params: Dict[str, float]) -> float:
        """
        Objective function (to minimize)
        
        Args:
            params: Dictionary with weights for each symbol
            
        Returns:
            Negative of objective (since we minimize)
        """
        # Extract weights in correct order
        weights = np.array([params.get(symbol, 0.0) for symbol in self.symbols])
        
        # Validate weights
        if not self._validate_weights(weights):
            return 1e10  # Large penalty for invalid weights
        
        # Calculate portfolio returns
        portfolio_returns = (self.returns_data * weights).sum(axis=1)
        
        # Calculate objective based on type
        if self.objective_type == "sharpe":
            sharpe = self._calculate_sharpe(portfolio_returns)
            return -sharpe  # Negative because we minimize
        
        elif self.objective_type == "sortino":
            sortino = self._calculate_sortino(portfolio_returns)
            return -sortino
        
        elif self.objective_type == "return":
            annual_return = portfolio_returns.mean() * 252
            return -annual_return
        
        elif self.objective_type == "min_volatility":
            volatility = portfolio_returns.std() * self.annualization
            return volatility
        
        elif self.objective_type == "max_sharpe_min_dd":
            sharpe = self._calculate_sharpe(portfolio_returns)
            max_dd = self._calculate_max_drawdown(portfolio_returns)
            # Combined objective: maximize Sharpe, minimize drawdown
            return -(sharpe / (1 + max_dd))
        
        else:
            # Default: negative Sharpe
            sharpe = self._calculate_sharpe(portfolio_returns)
            return -sharpe

