import io, json, sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / 'backend'))
import handler


@pytest.fixture(autouse=True)
def aws():
    client = MagicMock()
    client.detect_sentiment.side_effect = lambda Text, **_: {'SentimentScore': {
        'Positive': 0.1, 'Negative': 0.8 if 'slower' in Text else 0.0}}
    client.invoke_model.side_effect = lambda **_: {'body': io.BytesIO(
        json.dumps({'content': [{'text': 'ok'}]}).encode())}
    with patch('boto3.client', return_value=client), patch('boto3.resource') as res:
        yield res


def post(body):
    return handler.lambda_handler(
        {'httpMethod': 'POST', 'path': '/portfolio', 'body': json.dumps(body)}, None)


@pytest.mark.parametrize('risk,size', [('low', 5), ('medium', 10), ('high', 15), ('aggressive', 10)])
def test_tiers(risk, size, aws):
    r = json.loads(post({'risk': risk, 'amount': 10000, 'horizon': 5})['body'])
    assert r['count'] + len(r['removed']) == size
    assert aws.return_value.Table.return_value.put_item.called


@pytest.mark.parametrize('body', [{}, {'risk': 'low', 'amount': -1, 'horizon': 5}])
def test_bad_input(body):
    assert post(body)['statusCode'] == 400


def test_lex():
    slot = lambda v: {'value': {'interpretedValue': v}}
    event = {'sessionId': 's1', 'sessionState': {'intent': {'name': 'GetPortfolio', 'slots': {
        'RiskLevel': slot('low'), 'Amount': slot('5000'), 'Horizon': slot('3')}}}}
    assert 'stocks' in handler.lambda_handler(event, None)['messages'][0]['content']


@pytest.mark.parametrize('path', ['/health', '/performance'])
def test_get(path):
    assert handler.lambda_handler({'httpMethod': 'GET', 'path': path}, None)['statusCode'] == 200
