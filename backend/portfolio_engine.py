import json
from pathlib import Path

TIER_SIZE = {'low': 5, 'medium': 10, 'high': 15}
# Demo fallback, used only until the notebook writes signals.json
FALLBACK = ['AAPL', 'MSFT', 'NVDA', 'AMZN', 'GOOGL', 'META', 'BRK.B', 'JPM',
            'V', 'UNH', 'XOM', 'JNJ', 'PG', 'HD', 'MA']


def load_signals():
    path = Path(__file__).with_name('signals.json')
    if path.exists():
        return json.loads(path.read_text())
    return {'model_version': 'demo-fallback', 'tickers': FALLBACK, 'metrics': None}


def allocate_portfolio(risk, amount, horizon):
    risk = str(risk).lower()
    if risk not in TIER_SIZE:
        risk = 'medium'
    if not 0 < amount <= 1e9 or not 0 < horizon <= 3650:
        raise ValueError('Amount or horizon is out of range.')
    signals = load_signals()
    picks = signals['tickers'][:TIER_SIZE[risk]]
    if not picks:
        raise ValueError('The model has no BUY signals today.')
    return {'tickers': picks, 'count': len(picks),
            'per_stock': round(amount / len(picks), 2), 'amount': amount,
            'horizon_days': horizon, 'risk': risk,
            'model_version': signals['model_version']}
