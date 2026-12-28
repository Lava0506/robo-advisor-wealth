import json
import os

import boto3

MODEL_ID = os.environ.get('MODEL_ID', 'global.anthropic.claude-sonnet-4-6')


def explain_portfolio(result, removed):
    prompt = (
        f"A client asked for a {result['risk']}-risk portfolio of ${result['amount']:,.0f} "
        f"over {result['horizon_days']} days. Selected (equal weight): "
        f"{', '.join(result['tickers'])}. Removed for negative headlines: "
        f"{', '.join(removed) or 'none'}. Risk tier only changes the number of stocks. "
        "In three short sentences, explain the fit, what the sentiment filter changed, "
        "and one risk. Use only these facts and do not promise returns."
    )
    try:
        resp = boto3.client('bedrock-runtime').invoke_model(
            modelId=MODEL_ID,
            body=json.dumps({'anthropic_version': 'bedrock-2023-05-31', 'max_tokens': 250,
                             'messages': [{'role': 'user', 'content': prompt}]}))
        return json.loads(resp['body'].read())['content'][0]['text']
    except Exception as e:
        print(f'Bedrock failed: {e}')
        return (f"Your money is split equally across {result['count']} stocks. "
                "Model signals are often wrong, so this is not a guarantee or financial advice.")
