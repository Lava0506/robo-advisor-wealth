# AI-Powered Robo-Advisor
Lex / API Gateway -> Lambda -> Comprehend -> Bedrock -> DynamoDB

## 1. Test locally (no AWS needed)
    pip install -r requirements.txt
    pytest

## 2. Train
Run `notebooks/model_training.ipynb` (Colab works), download `signals.json` into `backend/`.
Without it, a demo ticker list is used. Signals are a snapshot: rerun and redeploy to refresh.

## 3. Deploy (needs AWS CLI and SAM CLI; us-east-1)
    sam build
    sam deploy --guided
Accept IAM role creation and the prompts about no authentication (the API is public, so
run `sam delete` after your demo). Anthropic models may ask for a one-time use-case form
in the Bedrock console. AWS usage can cost money.

    curl -X POST <ApiUrl>/portfolio -d '{"risk":"medium","amount":10000,"horizon":5}'

## 4. Lex V2 bot (console)
1. Create bot `RoboAdvisorBot`, language English.
2. Custom slot type `RiskType`: low, medium, high.
3. Intent `GetPortfolio`; utterances: "build me a portfolio", "I want to invest".
   Required slots: `RiskLevel` (RiskType), `Amount` (AMAZON.Number), `Horizon` (AMAZON.Number, in days).
4. Intent `GetPerformance`; utterance: "show me performance".
5. Enable fulfillment Lambda on both intents, Build, then in the test alias
   language settings select `RoboAdvisorFunction`.
6. Allow Lex to call it:

       aws lambda add-permission --function-name RoboAdvisorFunction --statement-id lex \
         --action lambda:InvokeFunction --principal lexv2.amazonaws.com \
         --source-arn arn:aws:lex:us-east-1:<ACCOUNT>:bot-alias/<BOT_ID>/<ALIAS_ID>

## Limitations
- Headlines are made-up placeholders.
- The model uses a fixed list of today's large companies (survivorship bias); no costs or slippage.
- SageMaker hosting and S3 storage from the Week 3 plan are not used; signals ship with the Lambda.
- Horizon is recorded but does not change the allocation.
- Educational project, not financial advice.
