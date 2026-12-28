import boto3

# Placeholder headlines (made up for the demo). Swap for a news API in production.
LATEST_HEADLINES = {
    'AAPL': 'Apple posts record services revenue, tops estimates',
    'MSFT': 'Microsoft cloud unit flags slower enterprise spending',
    'NVDA': 'NVIDIA data-center demand keeps outpacing supply',
    'JPM': 'JPMorgan earnings beat, guidance raised',
}


def apply_sentiment_filter(tickers, cutoff=-0.1):
    """Returns (kept, removed, scores). Stocks without a headline score 0."""
    client = boto3.client('comprehend')
    scores = {}
    for t in tickers:
        scores[t] = 0.0
        if t in LATEST_HEADLINES:
            try:
                s = client.detect_sentiment(Text=LATEST_HEADLINES[t],
                                            LanguageCode='en')['SentimentScore']
                scores[t] = round(s['Positive'] - s['Negative'], 4)
            except Exception as e:
                print(f'Comprehend failed for {t}: {e}')
    kept = sorted((t for t in tickers if scores[t] >= cutoff),
                  key=scores.get, reverse=True)
    removed = [t for t in tickers if scores[t] < cutoff]
    return kept, removed, scores
