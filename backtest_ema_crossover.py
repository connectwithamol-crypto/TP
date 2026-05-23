"""
EMA Crossover Backtesting System
Strategy: When a single candle crosses both 3 EMA and 21 EMA simultaneously on 5-min timeframe
Market: Indian Market (NIFTY 50 / Bank Nifty)
Period: Last 6 months of 5-minute data

Author: Backtesting Engine
"""

import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import warnings
import json
import os

warnings.filterwarnings('ignore')

# ============================================================
# CONFIGURATION
# ============================================================

CONFIG = {
    # Symbols to test (Yahoo Finance tickers for Indian market)
    'symbols': ['^NSEI', '^NSEBANK'],  # NIFTY 50, Bank Nifty
    'symbol_names': {'%5ENSEI': 'NIFTY 50', '%5ENSEBANK': 'BANK NIFTY',
                     '^NSEI': 'NIFTY 50', '^NSEBANK': 'BANK NIFTY'},
    
    # EMA periods
    'fast_ema': 3,
    'slow_ema': 21,
    
    # Timeframe
    'interval': '5m',
    'period_days': 180,  # ~6 months
    
    # Trading parameters
    'capital': 100000,  # INR 1 Lakh
    'risk_per_trade_pct': 1.0,  # 1% risk per trade
    'target_rr': 2.0,  # Risk:Reward = 1:2
    'sl_buffer_pct': 0.1,  # 0.1% buffer for stop loss
    
    # Trading hours (IST)
    'market_open_hour': 9,
    'market_open_min': 20,
    'market_close_hour': 15,
    'market_close_min': 15,
    
    # Filters
    'min_candle_body_pct': 0.3,  # Min candle body as % of range
    'volume_filter_multiplier': 1.2,  # Volume > 1.2x avg volume
}


# ============================================================
# DATA FETCHING
# ============================================================

def fetch_data(symbol, period_days=180):
    """
    Fetch 5-min intraday data from Yahoo Finance.
    Yahoo Finance limits 5-min data to 60 days at a time,
    so we fetch in chunks.
    """
    print(f"\n{'='*60}")
    print(f"Fetching 5-min data for {CONFIG['symbol_names'].get(symbol, symbol)}...")
    print(f"{'='*60}")
    
    all_data = []
    end_date = datetime.now()
    
    # Fetch in 60-day chunks (Yahoo Finance limitation for intraday)
    chunk_days = 59
    chunks_needed = (period_days // chunk_days) + 1
    
    for i in range(chunks_needed):
        chunk_end = end_date - timedelta(days=i * chunk_days)
        chunk_start = chunk_end - timedelta(days=chunk_days)
        
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=chunk_start.strftime('%Y-%m-%d'),
                              end=chunk_end.strftime('%Y-%m-%d'),
                              interval='5m')
            if not df.empty:
                all_data.append(df)
                print(f"  Chunk {i+1}: Fetched {len(df)} candles "
                      f"({chunk_start.strftime('%Y-%m-%d')} to {chunk_end.strftime('%Y-%m-%d')})")
        except Exception as e:
            print(f"  Chunk {i+1}: Error - {e}")
            continue
    
    if not all_data:
        print(f"  ERROR: No data fetched for {symbol}")
        return None
    
    # Combine and clean
    data = pd.concat(all_data)
    data = data[~data.index.duplicated(keep='first')]
    data = data.sort_index()
    
    print(f"\n  Total candles: {len(data)}")
    print(f"  Date range: {data.index[0]} to {data.index[-1]}")
    
    return data


# ============================================================
# INDICATOR CALCULATION
# ============================================================

def calculate_indicators(df):
    """Calculate EMAs and additional indicators."""
    df = df.copy()
    
    # Core EMAs
    df['EMA_3'] = df['Close'].ewm(span=3, adjust=False).mean()
    df['EMA_21'] = df['Close'].ewm(span=21, adjust=False).mean()
    
    # Additional indicators for filtering
    df['EMA_50'] = df['Close'].ewm(span=50, adjust=False).mean()
    df['EMA_200'] = df['Close'].ewm(span=200, adjust=False).mean()
    
    # RSI (14-period)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # VWAP (intraday)
    df['VWAP'] = (df['Volume'] * (df['High'] + df['Low'] + df['Close']) / 3).cumsum() / df['Volume'].cumsum()
    
    # ATR (14-period)
    high_low = df['High'] - df['Low']
    high_close = (df['High'] - df['Close'].shift()).abs()
    low_close = (df['Low'] - df['Close'].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df['ATR'] = tr.rolling(window=14).mean()
    
    # Volume SMA
    df['Vol_SMA'] = df['Volume'].rolling(window=20).mean()
    
    # Candle body percentage
    df['Body'] = abs(df['Close'] - df['Open'])
    df['Range'] = df['High'] - df['Low']
    df['Body_Pct'] = df['Body'] / df['Range'].replace(0, np.nan)
    
    return df


# ============================================================
# SIGNAL GENERATION
# ============================================================

def generate_signals(df):
    """
    Generate BUY/SELL signals when a candle crosses BOTH 3 EMA and 21 EMA.
    
    BULLISH Signal: 
    - Candle opens BELOW both EMAs and closes ABOVE both EMAs
    - OR candle body engulfs both EMAs (low below both, close above both)
    
    BEARISH Signal:
    - Candle opens ABOVE both EMAs and closes BELOW both EMAs  
    - OR candle body engulfs both EMAs (high above both, close below both)
    """
    df = df.copy()
    df['Signal'] = 0  # 0=no signal, 1=buy, -1=sell
    
    for i in range(1, len(df)):
        ema3 = df['EMA_3'].iloc[i]
        ema21 = df['EMA_21'].iloc[i]
        
        candle_open = df['Open'].iloc[i]
        candle_close = df['Close'].iloc[i]
        candle_high = df['High'].iloc[i]
        candle_low = df['Low'].iloc[i]
        
        # Both EMAs must be within the candle's range for a "cross"
        both_emas_max = max(ema3, ema21)
        both_emas_min = min(ema3, ema21)
        
        # BULLISH: Candle crosses both EMAs upward
        # Low is below both EMAs, Close is above both EMAs
        if (candle_low <= both_emas_min and candle_close > both_emas_max):
            df.iloc[i, df.columns.get_loc('Signal')] = 1
        
        # BEARISH: Candle crosses both EMAs downward
        # High is above both EMAs, Close is below both EMAs
        elif (candle_high >= both_emas_max and candle_close < both_emas_min):
            df.iloc[i, df.columns.get_loc('Signal')] = -1
    
    return df


# ============================================================
# BACKTESTING ENGINE
# ============================================================

def run_backtest(df, symbol_name, use_filters=False):
    """
    Run backtest with the EMA crossover strategy.
    
    Entry: On signal candle close
    Stop Loss: Beyond the signal candle's extreme + buffer
    Target: Risk:Reward ratio based
    Exit: SL, Target, or EOD (square off at 3:15 PM)
    """
    trades = []
    capital = CONFIG['capital']
    current_capital = capital
    position = None  # None, 'LONG', 'SHORT'
    
    for i in range(1, len(df)):
        current_time = df.index[i]
        
        # Skip if outside market hours
        if hasattr(current_time, 'hour'):
            if (current_time.hour < CONFIG['market_open_hour'] or 
                (current_time.hour == CONFIG['market_open_hour'] and 
                 current_time.minute < CONFIG['market_open_min'])):
                continue
            if (current_time.hour > CONFIG['market_close_hour'] or
                (current_time.hour == CONFIG['market_close_hour'] and 
                 current_time.minute >= CONFIG['market_close_min'])):
                # Square off at EOD
                if position is not None:
                    exit_price = df['Close'].iloc[i]
                    pnl = (exit_price - entry_price) if position == 'LONG' else (entry_price - exit_price)
                    pnl_pct = (pnl / entry_price) * 100
                    current_capital += pnl * qty
                    trades[-1].update({
                        'exit_price': exit_price,
                        'exit_time': current_time,
                        'pnl': pnl * qty,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'EOD',
                        'capital_after': current_capital
                    })
                    position = None
                continue
        
        # If in a position, check SL/Target
        if position is not None:
            if position == 'LONG':
                if df['Low'].iloc[i] <= sl_price:
                    exit_price = sl_price
                    pnl = (exit_price - entry_price)
                    pnl_pct = (pnl / entry_price) * 100
                    current_capital += pnl * qty
                    trades[-1].update({
                        'exit_price': exit_price,
                        'exit_time': current_time,
                        'pnl': pnl * qty,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'SL',
                        'capital_after': current_capital
                    })
                    position = None
                elif df['High'].iloc[i] >= target_price:
                    exit_price = target_price
                    pnl = (exit_price - entry_price)
                    pnl_pct = (pnl / entry_price) * 100
                    current_capital += pnl * qty
                    trades[-1].update({
                        'exit_price': exit_price,
                        'exit_time': current_time,
                        'pnl': pnl * qty,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'TARGET',
                        'capital_after': current_capital
                    })
                    position = None

            elif position == 'SHORT':
                if df['High'].iloc[i] >= sl_price:
                    exit_price = sl_price
                    pnl = (entry_price - exit_price)
                    pnl_pct = (pnl / entry_price) * 100
                    current_capital += pnl * qty
                    trades[-1].update({
                        'exit_price': exit_price,
                        'exit_time': current_time,
                        'pnl': pnl * qty,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'SL',
                        'capital_after': current_capital
                    })
                    position = None
                elif df['Low'].iloc[i] <= target_price:
                    exit_price = target_price
                    pnl = (entry_price - exit_price)
                    pnl_pct = (pnl / entry_price) * 100
                    current_capital += pnl * qty
                    trades[-1].update({
                        'exit_price': exit_price,
                        'exit_time': current_time,
                        'pnl': pnl * qty,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'TARGET',
                        'capital_after': current_capital
                    })
                    position = None
            continue
        
        # Check for new signals (only if not in position)
        if df['Signal'].iloc[i] == 0:
            continue
        
        signal = df['Signal'].iloc[i]
        
        # Apply filters if enabled
        if use_filters:
            # Filter 1: Volume confirmation
            if df['Volume'].iloc[i] < df['Vol_SMA'].iloc[i] * CONFIG['volume_filter_multiplier']:
                continue
            
            # Filter 2: Candle body strength
            if df['Body_Pct'].iloc[i] < CONFIG['min_candle_body_pct']:
                continue
            
            # Filter 3: RSI confirmation
            if signal == 1 and df['RSI'].iloc[i] > 75:  # Overbought
                continue
            if signal == -1 and df['RSI'].iloc[i] < 25:  # Oversold
                continue
            
            # Filter 4: Trend alignment (EMA 50)
            if signal == 1 and df['Close'].iloc[i] < df['EMA_50'].iloc[i]:
                continue
            if signal == -1 and df['Close'].iloc[i] > df['EMA_50'].iloc[i]:
                continue

        
        # Entry logic
        entry_price = df['Close'].iloc[i]
        atr = df['ATR'].iloc[i] if not pd.isna(df['ATR'].iloc[i]) else (df['High'].iloc[i] - df['Low'].iloc[i])
        
        if signal == 1:  # LONG
            sl_price = df['Low'].iloc[i] - (entry_price * CONFIG['sl_buffer_pct'] / 100)
            risk = entry_price - sl_price
            target_price = entry_price + (risk * CONFIG['target_rr'])
            position = 'LONG'
        else:  # SHORT
            sl_price = df['High'].iloc[i] + (entry_price * CONFIG['sl_buffer_pct'] / 100)
            risk = sl_price - entry_price
            target_price = entry_price - (risk * CONFIG['target_rr'])
            position = 'SHORT'
        
        # Position sizing (risk-based)
        risk_amount = current_capital * (CONFIG['risk_per_trade_pct'] / 100)
        qty = max(1, int(risk_amount / risk)) if risk > 0 else 1
        
        trades.append({
            'entry_time': current_time,
            'entry_price': entry_price,
            'direction': position,
            'sl_price': sl_price,
            'target_price': target_price,
            'risk': risk,
            'qty': qty,
            'signal_candle_range': df['High'].iloc[i] - df['Low'].iloc[i],
            'ema3': df['EMA_3'].iloc[i],
            'ema21': df['EMA_21'].iloc[i],
            'rsi': df['RSI'].iloc[i],
            'volume_ratio': df['Volume'].iloc[i] / df['Vol_SMA'].iloc[i] if df['Vol_SMA'].iloc[i] > 0 else 1,
            'exit_price': None,
            'exit_time': None,
            'pnl': 0,
            'pnl_pct': 0,
            'exit_reason': 'OPEN',
            'capital_after': current_capital
        })
    
    # Close any remaining open position
    if position is not None and trades:
        exit_price = df['Close'].iloc[-1]
        pnl = (exit_price - entry_price) if position == 'LONG' else (entry_price - exit_price)
        pnl_pct = (pnl / entry_price) * 100
        current_capital += pnl * qty
        trades[-1].update({
            'exit_price': exit_price,
            'exit_time': df.index[-1],
            'pnl': pnl * qty,
            'pnl_pct': pnl_pct,
            'exit_reason': 'FORCED_CLOSE',
            'capital_after': current_capital
        })
    
    return trades, current_capital


# ============================================================
# PERFORMANCE METRICS
# ============================================================

def calculate_metrics(trades, initial_capital):
    """Calculate comprehensive performance metrics."""
    if not trades:
        return {"error": "No trades executed"}
    
    # Filter completed trades
    completed = [t for t in trades if t['exit_reason'] != 'OPEN']
    if not completed:
        return {"error": "No completed trades"}
    
    pnls = [t['pnl'] for t in completed]
    pnl_pcts = [t['pnl_pct'] for t in completed]
    
    winners = [p for p in pnls if p > 0]
    losers = [p for p in pnls if p < 0]
    
    # Basic metrics
    total_trades = len(completed)
    winning_trades = len(winners)
    losing_trades = len(losers)
    win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
    
    # P&L metrics
    total_pnl = sum(pnls)
    total_pnl_pct = (total_pnl / initial_capital) * 100
    avg_win = np.mean(winners) if winners else 0
    avg_loss = np.mean(losers) if losers else 0
    
    # Risk metrics
    max_win = max(pnls) if pnls else 0
    max_loss = min(pnls) if pnls else 0
    
    # Profit factor
    gross_profit = sum(winners) if winners else 0
    gross_loss = abs(sum(losers)) if losers else 1
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
    
    # Max drawdown
    cumulative = np.cumsum(pnls)
    running_max = np.maximum.accumulate(cumulative)
    drawdowns = running_max - cumulative
    max_drawdown = np.max(drawdowns) if len(drawdowns) > 0 else 0
    max_drawdown_pct = (max_drawdown / initial_capital) * 100
    
    # Sharpe Ratio (annualized, assuming ~75 trading days in 6 months, ~75 candles/day)
    if len(pnl_pcts) > 1:
        daily_returns = pd.Series(pnls).values
        sharpe = (np.mean(daily_returns) / np.std(daily_returns)) * np.sqrt(252) if np.std(daily_returns) > 0 else 0
    else:
        sharpe = 0
    
    # Exit analysis
    exit_reasons = {}
    for t in completed:
        reason = t['exit_reason']
        exit_reasons[reason] = exit_reasons.get(reason, 0) + 1
    
    # Direction analysis
    long_trades = [t for t in completed if t['direction'] == 'LONG']
    short_trades = [t for t in completed if t['direction'] == 'SHORT']
    long_win_rate = len([t for t in long_trades if t['pnl'] > 0]) / len(long_trades) * 100 if long_trades else 0
    short_win_rate = len([t for t in short_trades if t['pnl'] > 0]) / len(short_trades) * 100 if short_trades else 0

    
    # Consecutive wins/losses
    max_consec_wins = 0
    max_consec_losses = 0
    current_wins = 0
    current_losses = 0
    for p in pnls:
        if p > 0:
            current_wins += 1
            current_losses = 0
            max_consec_wins = max(max_consec_wins, current_wins)
        else:
            current_losses += 1
            current_wins = 0
            max_consec_losses = max(max_consec_losses, current_losses)
    
    metrics = {
        'total_trades': total_trades,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'win_rate': round(win_rate, 2),
        'total_pnl': round(total_pnl, 2),
        'total_pnl_pct': round(total_pnl_pct, 2),
        'avg_win': round(avg_win, 2),
        'avg_loss': round(avg_loss, 2),
        'max_win': round(max_win, 2),
        'max_loss': round(max_loss, 2),
        'profit_factor': round(profit_factor, 2),
        'max_drawdown': round(max_drawdown, 2),
        'max_drawdown_pct': round(max_drawdown_pct, 2),
        'sharpe_ratio': round(sharpe, 2),
        'avg_rr_achieved': round(abs(avg_win / avg_loss), 2) if avg_loss != 0 else 0,
        'exit_reasons': exit_reasons,
        'long_trades': len(long_trades),
        'short_trades': len(short_trades),
        'long_win_rate': round(long_win_rate, 2),
        'short_win_rate': round(short_win_rate, 2),
        'max_consecutive_wins': max_consec_wins,
        'max_consecutive_losses': max_consec_losses,
        'initial_capital': initial_capital,
        'final_capital': round(initial_capital + total_pnl, 2),
    }
    
    return metrics


# ============================================================
# VISUALIZATION
# ============================================================

def plot_results(trades, metrics, symbol_name, df, suffix=""):
    """Generate performance visualization charts."""
    if not trades:
        print("No trades to plot.")
        return
    
    completed = [t for t in trades if t['exit_reason'] != 'OPEN']
    if not completed:
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle(f'EMA 3/21 Crossover Strategy - {symbol_name}{suffix}', fontsize=14, fontweight='bold')
    
    # 1. Equity Curve
    ax1 = axes[0, 0]
    equity = [CONFIG['capital']] + [t['capital_after'] for t in completed]
    ax1.plot(range(len(equity)), equity, 'b-', linewidth=1.5)
    ax1.axhline(y=CONFIG['capital'], color='gray', linestyle='--', alpha=0.5)
    ax1.set_title('Equity Curve')
    ax1.set_xlabel('Trade #')
    ax1.set_ylabel('Capital (INR)')
    ax1.grid(True, alpha=0.3)
    ax1.fill_between(range(len(equity)), CONFIG['capital'], equity, 
                     where=[e >= CONFIG['capital'] for e in equity], alpha=0.3, color='green')
    ax1.fill_between(range(len(equity)), CONFIG['capital'], equity,
                     where=[e < CONFIG['capital'] for e in equity], alpha=0.3, color='red')
    
    # 2. P&L Distribution
    ax2 = axes[0, 1]
    pnls = [t['pnl'] for t in completed]
    colors = ['green' if p > 0 else 'red' for p in pnls]
    ax2.bar(range(len(pnls)), pnls, color=colors, alpha=0.7)
    ax2.axhline(y=0, color='black', linewidth=0.5)
    ax2.set_title('Trade P&L Distribution')
    ax2.set_xlabel('Trade #')
    ax2.set_ylabel('P&L (INR)')
    ax2.grid(True, alpha=0.3)

    
    # 3. Win Rate Pie Chart
    ax3 = axes[1, 0]
    labels = ['Winners', 'Losers']
    sizes = [metrics['winning_trades'], metrics['losing_trades']]
    colors_pie = ['#2ecc71', '#e74c3c']
    explode = (0.05, 0)
    ax3.pie(sizes, explode=explode, labels=labels, colors=colors_pie,
            autopct='%1.1f%%', shadow=True, startangle=90)
    ax3.set_title(f"Win Rate: {metrics['win_rate']}%")
    
    # 4. Exit Reasons
    ax4 = axes[1, 1]
    reasons = list(metrics['exit_reasons'].keys())
    counts = list(metrics['exit_reasons'].values())
    reason_colors = {'TARGET': '#2ecc71', 'SL': '#e74c3c', 'EOD': '#f39c12', 'FORCED_CLOSE': '#9b59b6'}
    bar_colors = [reason_colors.get(r, '#3498db') for r in reasons]
    ax4.bar(reasons, counts, color=bar_colors, alpha=0.8)
    ax4.set_title('Exit Reasons')
    ax4.set_ylabel('Count')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    safe_name = symbol_name.replace(' ', '_').replace('/', '_')
    filename = f'/projects/sandbox/TP/backtest_results_{safe_name}{suffix}.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"\n  Chart saved: {filename}")
    
    return filename


# ============================================================
# REPORT GENERATION
# ============================================================

def print_metrics(metrics, title=""):
    """Print formatted performance metrics."""
    print(f"\n{'='*60}")
    print(f"  BACKTEST RESULTS {title}")
    print(f"{'='*60}")
    
    if 'error' in metrics:
        print(f"  ERROR: {metrics['error']}")
        return
    
    print(f"\n  {'TRADE SUMMARY':^40}")
    print(f"  {'-'*40}")
    print(f"  Total Trades:          {metrics['total_trades']}")
    print(f"  Winning Trades:        {metrics['winning_trades']}")
    print(f"  Losing Trades:         {metrics['losing_trades']}")
    print(f"  Win Rate:              {metrics['win_rate']}%")
    print(f"  Long Trades:           {metrics['long_trades']} (Win: {metrics['long_win_rate']}%)")
    print(f"  Short Trades:          {metrics['short_trades']} (Win: {metrics['short_win_rate']}%)")
    
    print(f"\n  {'PROFIT & LOSS':^40}")
    print(f"  {'-'*40}")
    print(f"  Initial Capital:       INR {metrics['initial_capital']:,.2f}")
    print(f"  Final Capital:         INR {metrics['final_capital']:,.2f}")
    print(f"  Total P&L:             INR {metrics['total_pnl']:,.2f} ({metrics['total_pnl_pct']}%)")
    print(f"  Avg Win:               INR {metrics['avg_win']:,.2f}")
    print(f"  Avg Loss:              INR {metrics['avg_loss']:,.2f}")
    print(f"  Max Win:               INR {metrics['max_win']:,.2f}")
    print(f"  Max Loss:              INR {metrics['max_loss']:,.2f}")
    
    print(f"\n  {'RISK METRICS':^40}")
    print(f"  {'-'*40}")
    print(f"  Profit Factor:         {metrics['profit_factor']}")
    print(f"  Sharpe Ratio:          {metrics['sharpe_ratio']}")
    print(f"  Max Drawdown:          INR {metrics['max_drawdown']:,.2f} ({metrics['max_drawdown_pct']}%)")
    print(f"  Avg R:R Achieved:      {metrics['avg_rr_achieved']}")
    print(f"  Max Consec. Wins:      {metrics['max_consecutive_wins']}")
    print(f"  Max Consec. Losses:    {metrics['max_consecutive_losses']}")
    
    print(f"\n  {'EXIT ANALYSIS':^40}")
    print(f"  {'-'*40}")
    for reason, count in metrics['exit_reasons'].items():
        pct = (count / metrics['total_trades']) * 100
        print(f"  {reason:20s}:  {count} ({pct:.1f}%)")
    
    print(f"\n{'='*60}\n")


# ============================================================
# IMPROVEMENT SUGGESTIONS
# ============================================================

def print_improvements(metrics_base, metrics_filtered):
    """Print strategy improvement suggestions based on results."""
    print(f"\n{'='*60}")
    print(f"  STRATEGY IMPROVEMENT SUGGESTIONS")
    print(f"{'='*60}")
    
    print("""
  FILTERS TESTED IN THIS BACKTEST:
  ================================
  1. Volume Filter: Only take trades when volume > 1.2x 20-period SMA
  2. Candle Body Filter: Min 30% body-to-range ratio (strong candles)
  3. RSI Filter: Skip overbought buys (RSI>75) and oversold sells (RSI<25)
  4. Trend Filter: Trade only in direction of 50 EMA trend

  ADDITIONAL IMPROVEMENTS TO CONSIDER:
  =====================================
  
  A) TIME-BASED FILTERS:
     - Avoid first 15 mins (9:15-9:30) due to high volatility/noise
     - Best signals usually come between 9:45-11:30 and 1:30-2:45
     - Avoid last 30 mins as moves may be position squaring
  
  B) MULTI-TIMEFRAME CONFIRMATION:
     - Check 15-min trend direction before taking 5-min signals
     - If 15-min EMA 21 slope is up, only take longs on 5-min
     - This alone can improve win rate by 10-15%
  
  C) SUPPORT/RESISTANCE AWARENESS:
     - Don't take longs near resistance levels
     - Don't take shorts near support levels
     - Use previous day high/low as key levels
  
  D) VOLATILITY FILTER (ATR-BASED):
     - Skip signals when ATR is too low (choppy/range-bound market)
     - ATR < 0.1% of price usually means consolidation
     - Best moves come when ATR is expanding
  
  E) GAP-DAY FILTER:
     - If market gaps up/down significantly (>0.5%), wait for 
       first 30 mins before taking signals
     - Gap fills can trigger false EMA crossovers
  
  F) TRAILING STOP LOSS:
     - Move SL to breakeven after 1R profit
     - Trail SL using 3 EMA for aggressive trailing
     - This can significantly improve avg R:R
  
  G) PARTIAL PROFIT BOOKING:
     - Book 50% at 1:1 RR, trail rest with 3 EMA
     - This locks in profits while letting winners run
  
  H) CONFLUENCE SCORING:
     - Score each signal (1-5) based on multiple factors
     - Only take trades with score >= 3
     - Factors: Volume, RSI, trend, VWAP, candle strength
  
  I) OPTION STRATEGY INTEGRATION:
     - For high-probability setups, buy ATM options
     - For moderate setups, use bull/bear spreads
     - This limits risk to premium paid
  
  J) POSITION SIZING OPTIMIZATION:
     - Use Kelly Criterion for optimal position sizing
     - Scale up in winning streaks, scale down in losing
     - Never risk more than 2% per trade
""")
    
    # Compare base vs filtered
    if 'error' not in metrics_base and 'error' not in metrics_filtered:
        print(f"\n  FILTER IMPACT COMPARISON:")
        print(f"  {'Metric':<25} {'Base':>12} {'Filtered':>12} {'Change':>12}")
        print(f"  {'-'*60}")
        
        comparisons = [
            ('Win Rate (%)', 'win_rate'),
            ('Total P&L (INR)', 'total_pnl'),
            ('Profit Factor', 'profit_factor'),
            ('Sharpe Ratio', 'sharpe_ratio'),
            ('Max Drawdown (%)', 'max_drawdown_pct'),
            ('Total Trades', 'total_trades'),
        ]
        
        for label, key in comparisons:
            base_val = metrics_base[key]
            filt_val = metrics_filtered[key]
            change = filt_val - base_val
            sign = '+' if change > 0 else ''
            print(f"  {label:<25} {base_val:>12.2f} {filt_val:>12.2f} {sign}{change:>10.2f}")
    
    print(f"\n{'='*60}\n")


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    """Main execution function."""
    print("\n" + "="*60)
    print("  EMA 3/21 CROSSOVER BACKTESTING SYSTEM")
    print("  Strategy: Candle crosses BOTH 3 EMA & 21 EMA simultaneously")
    print("  Timeframe: 5 minutes | Market: Indian (NSE)")
    print("  Period: Last 6 months")
    print("="*60)
    
    all_results = {}
    
    for symbol in CONFIG['symbols']:
        symbol_name = CONFIG['symbol_names'].get(symbol, symbol)
        
        # Fetch data
        df = fetch_data(symbol, CONFIG['period_days'])
        if df is None or len(df) < 100:
            print(f"\n  Insufficient data for {symbol_name}. Skipping...")
            continue
        
        # Calculate indicators
        df = calculate_indicators(df)
        
        # Generate signals
        df = generate_signals(df)
        
        signal_count = df['Signal'].abs().sum()
        print(f"\n  Total signals generated: {int(signal_count)}")
        print(f"  Buy signals: {int((df['Signal'] == 1).sum())}")
        print(f"  Sell signals: {int((df['Signal'] == -1).sum())}")
        
        # Run backtest WITHOUT filters (base strategy)
        print(f"\n  Running BASE backtest (no filters)...")
        trades_base, final_capital_base = run_backtest(df, symbol_name, use_filters=False)
        metrics_base = calculate_metrics(trades_base, CONFIG['capital'])
        print_metrics(metrics_base, f"- {symbol_name} (BASE)")
        plot_results(trades_base, metrics_base, symbol_name, df, "_BASE")
        
        # Run backtest WITH filters (improved strategy)
        print(f"\n  Running FILTERED backtest (with improvements)...")
        trades_filtered, final_capital_filtered = run_backtest(df, symbol_name, use_filters=True)
        metrics_filtered = calculate_metrics(trades_filtered, CONFIG['capital'])
        print_metrics(metrics_filtered, f"- {symbol_name} (FILTERED)")
        plot_results(trades_filtered, metrics_filtered, symbol_name, df, "_FILTERED")
        
        # Store results
        all_results[symbol_name] = {
            'base': metrics_base,
            'filtered': metrics_filtered,
            'total_candles': len(df),
            'signals': int(signal_count)
        }
    
    # Print improvement suggestions
    if all_results:
        first_result = list(all_results.values())[0]
        print_improvements(first_result['base'], first_result['filtered'])
    
    # Save results to JSON
    results_file = '/projects/sandbox/TP/backtest_results.json'
    # Convert non-serializable values
    serializable_results = {}
    for k, v in all_results.items():
        serializable_results[k] = {
            'base': {mk: mv for mk, mv in v['base'].items()} if 'error' not in v['base'] else v['base'],
            'filtered': {mk: mv for mk, mv in v['filtered'].items()} if 'error' not in v['filtered'] else v['filtered'],
            'total_candles': v['total_candles'],
            'signals': v['signals']
        }
    
    with open(results_file, 'w') as f:
        json.dump(serializable_results, f, indent=2, default=str)
    print(f"\n  Results saved to: {results_file}")
    
    print("\n" + "="*60)
    print("  BACKTESTING COMPLETE!")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
