"""
Generate a realistic cryptocurrency dataset for FinCloud testing
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_crypto_dataset(
    start_date='2020-01-01',
    end_date='2024-11-23',
    coins=None
):
    """
    Generate realistic cryptocurrency price data
    
    Args:
        start_date: Start date for the dataset
        end_date: End date for the dataset
        coins: List of coin symbols (default: major cryptos)
    """
    if coins is None:
        coins = [
            'BTC', 'ETH', 'BNB', 'SOL', 'ADA', 'XRP', 'DOT', 'DOGE',
            'AVAX', 'MATIC', 'LINK', 'UNI', 'ATOM', 'ETC', 'LTC',
            'ALGO', 'FIL', 'TRX', 'XLM', 'VET', 'ICP', 'THETA', 'AAVE',
            'EOS', 'MKR', 'COMP', 'YFI', 'SUSHI', 'SNX', 'CRV'
        ]
    
    # Generate date range (daily data)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    n_days = len(dates)
    
    # Initialize DataFrame
    df = pd.DataFrame(index=dates)
    
    # Generate realistic price data for each coin
    np.random.seed(42)  # For reproducibility
    
    for coin in coins:
        # Start with a base price (realistic crypto prices)
        base_prices = {
            'BTC': 8000, 'ETH': 200, 'BNB': 20, 'SOL': 2, 'ADA': 0.05,
            'XRP': 0.2, 'DOT': 5, 'DOGE': 0.003, 'AVAX': 5, 'MATIC': 0.02,
            'LINK': 3, 'UNI': 3, 'ATOM': 5, 'ETC': 5, 'LTC': 50,
            'ALGO': 0.3, 'FIL': 5, 'TRX': 0.02, 'XLM': 0.08, 'VET': 0.01,
            'ICP': 30, 'THETA': 0.5, 'AAVE': 100, 'EOS': 3, 'MKR': 500,
            'COMP': 200, 'YFI': 20000, 'SUSHI': 2, 'SNX': 5, 'CRV': 1
        }
        
        base_price = base_prices.get(coin, 10)
        
        # Generate price series with realistic characteristics:
        # - High volatility
        # - Trends and cycles
        # - Correlations between coins
        
        # Random walk with drift
        returns = np.random.normal(0.0005, 0.03, n_days)  # Daily returns ~0.05% mean, 3% volatility
        
        # Add some trend (bull/bear cycles)
        trend = np.sin(np.arange(n_days) * 2 * np.pi / 365) * 0.001  # Annual cycle
        returns += trend
        
        # Add occasional large moves (crypto crashes/pumps)
        large_moves = np.random.choice([-1, 0, 1], size=n_days, p=[0.01, 0.98, 0.01])
        returns += large_moves * np.random.normal(0, 0.1, n_days)
        
        # Generate prices from returns
        prices = [base_price]
        for ret in returns:
            prices.append(prices[-1] * (1 + ret))
        
        # Ensure prices don't go negative
        prices = np.maximum(prices, base_price * 0.01)
        
        # Add some correlation with BTC (crypto market leader)
        if coin != 'BTC':
            btc_returns = df['BTC'].pct_change().fillna(0) if 'BTC' in df.columns else returns
            # 60-80% correlation with BTC
            correlation = np.random.uniform(0.6, 0.8)
            returns = returns * (1 - correlation) + btc_returns * correlation
        
        # Recalculate prices with correlation
        prices = [base_price]
        for ret in returns:
            prices.append(prices[-1] * (1 + ret))
        prices = np.maximum(prices, base_price * 0.01)
        
        df[coin] = prices[1:]  # Skip first price (it's the base)
    
    # Round to reasonable decimal places
    for coin in coins:
        if coin in ['BTC', 'ETH', 'BNB', 'SOL', 'DOT', 'AVAX', 'ATOM', 'ETC', 'LTC', 
                    'FIL', 'ICP', 'AAVE', 'EOS', 'MKR', 'COMP', 'YFI', 'SNX', 'CRV']:
            df[coin] = df[coin].round(2)
        elif coin in ['ADA', 'XRP', 'DOGE', 'MATIC', 'LINK', 'UNI', 'ALGO', 'TRX', 
                      'XLM', 'VET', 'THETA', 'SUSHI']:
            df[coin] = df[coin].round(4)
        else:
            df[coin] = df[coin].round(6)
    
    return df

def main():
    """Generate and save the dataset"""
    print("Generating cryptocurrency dataset...")
    
    # Generate dataset
    df = generate_crypto_dataset()
    
    # Display info
    print(f"\nDataset generated:")
    print(f"  - Date range: {df.index[0].date()} to {df.index[-1].date()}")
    print(f"  - Number of days: {len(df)}")
    print(f"  - Number of assets: {len(df.columns)}")
    print(f"  - Assets: {', '.join(df.columns.tolist())}")
    
    # Show sample statistics
    print(f"\nSample statistics:")
    print(df.describe())
    
    # Show sample data
    print(f"\nFirst 5 rows:")
    print(df.head())
    print(f"\nLast 5 rows:")
    print(df.tail())
    
    # Calculate and show returns statistics
    returns = df.pct_change().dropna()
    print(f"\nReturns statistics:")
    print(f"  - Average daily return: {returns.mean().mean():.4%}")
    print(f"  - Average volatility: {returns.std().mean():.4%}")
    print(f"  - Max daily return: {returns.max().max():.4%}")
    print(f"  - Min daily return: {returns.min().min():.4%}")
    
    # Save to CSV
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'sample_data',
        'crypto_portfolio_dataset.csv'
    )
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save with date as index
    df.to_csv(output_path)
    
    print(f"\n✅ Dataset saved to: {output_path}")
    print(f"   File size: {os.path.getsize(output_path) / 1024 / 1024:.2f} MB")
    print(f"\n📊 Ready to upload to FinCloud!")
    print(f"   Use this path in the upload interface: {output_path}")

if __name__ == '__main__':
    main()

