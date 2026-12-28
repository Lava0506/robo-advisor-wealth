import os
import uuid
from datetime import datetime, timezone

import boto3


def record_request(result, scores, session_id=None):
    table = boto3.resource('dynamodb').Table(
        os.environ.get('TABLE_NAME', 'RoboAdvisorRequests'))
    table.put_item(Item={
        'SessionId': session_id or str(uuid.uuid4()),
        'RequestedAt': datetime.now(timezone.utc).isoformat(),
        'RiskTier': result['risk'],
        'Amount': str(result['amount']),
        'HorizonDays': result['horizon_days'],
        'Tickers': result['tickers'],
        'PerStock': str(result['per_stock']),
        'SentimentScores': {k: str(v) for k, v in scores.items()},
        'ModelVersion': result['model_version'],
    })
