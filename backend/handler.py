"""Single Lambda for both Amazon Lex V2 and API Gateway (proxy integration)."""
import json

from dynamo_logger import record_request
from narrative_generator import explain_portfolio
from news_sentiment import apply_sentiment_filter
from portfolio_engine import allocate_portfolio, load_signals

HELP = 'Ask me for a risk-based portfolio, e.g. "medium risk, $10,000, 5 days".'


def recommend(risk, amount, horizon, session_id=None):
    result = allocate_portfolio(risk, float(amount), int(horizon))
    kept, removed, scores = apply_sentiment_filter(result['tickers'])
    if not kept:
        raise ValueError('All candidates have negative news. Please try later.')
    result.update(tickers=kept, count=len(kept),
                  per_stock=round(result['amount'] / len(kept), 2))
    result['explanation'] = explain_portfolio(result, removed)
    result['removed'] = removed
    record_request(result, scores, session_id)
    return result


def performance_text():
    m = load_signals()['metrics']
    if not m:
        return 'No backtest yet. Run the training notebook first.'
    return (f"Backtest {m['period']}: strategy {m['strategy_return']:.1%}, "
            f"buy-and-hold {m['benchmark_return']:.1%}, "
            f"accuracy {m['accuracy']:.1%} (before costs).")


def respond(status, body):
    return {'statusCode': status,
            'headers': {'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*',
                        'Access-Control-Allow-Headers': 'Content-Type',
                        'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'},
            'body': json.dumps(body)}


def rest(event):
    method, path = event['httpMethod'], event.get('resource') or event['path']
    if method == 'OPTIONS':
        return respond(200, {})
    if path.endswith('/health'):
        return respond(200, {'status': 'ok'})
    if path.endswith('/performance'):
        return respond(200, {'summary': performance_text(),
                             'metrics': load_signals()['metrics']})
    if method != 'POST' or not path.endswith('/portfolio'):
        return respond(404, {'error': 'Not found'})
    try:
        b = json.loads(event.get('body') or '{}')
        return respond(200, recommend(b['risk'], b['amount'], b['horizon']))
    except (KeyError, ValueError, TypeError) as e:
        return respond(400, {'error': f'Bad request: {e}'})


def lex(event):
    intent = event['sessionState']['intent']
    if intent['name'] == 'GetPortfolio':
        try:
            v = {k: s['value']['interpretedValue'] for k, s in intent['slots'].items()}
            r = recommend(v['RiskLevel'], v['Amount'], v['Horizon'], event.get('sessionId'))
            reply = (f"{r['count']} stocks, ${r['per_stock']} each: "
                     f"{', '.join(r['tickers'])}.\n\n{r['explanation']}")
        except (KeyError, ValueError, TypeError) as e:
            reply = f'I could not build that portfolio: {e}'
    elif intent['name'] == 'GetPerformance':
        reply = performance_text()
    else:
        reply = HELP
    return {'sessionState': {'dialogAction': {'type': 'Close'},
                             'intent': {'name': intent['name'], 'state': 'Fulfilled'}},
            'messages': [{'contentType': 'PlainText', 'content': reply}]}


def lambda_handler(event, context):
    return rest(event) if 'httpMethod' in event else lex(event)
