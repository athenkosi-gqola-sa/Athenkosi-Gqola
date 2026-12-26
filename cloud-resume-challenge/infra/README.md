# AWS infrastructure plan

This folder defines the intended AWS architecture using AWS SAM, which transforms the template into AWS CloudFormation resources. The template is a deployment definition, not evidence that the resources have been provisioned.

## Target architecture

1. **Amazon S3** stores the static HTML, CSS and JavaScript files in a private bucket.
2. **Amazon CloudFront** serves the frontend over HTTPS. Origin Access Control (OAC) grants CloudFront access to the private S3 origin.
3. **Amazon API Gateway HTTP API** exposes the visitor-counter routes.
4. **AWS Lambda (Python 3.12)** validates requests and updates the counter.
5. **Amazon DynamoDB** stores the counter item using an atomic `ADD` update.
6. **AWS SAM / CloudFormation** provisions and manages the resources.
7. **GitHub Actions** performs code, test and template validation. Deployment is not automatic.

## DynamoDB data model

- Table partition key: `id` (String)
- Counter item key: `visitor-counter`
- Counter attribute: `count` (Number)
- Billing mode: `PAY_PER_REQUEST`

DynamoDB's atomic `UpdateItem` operation with `ADD` creates the numeric attribute on the first request and increments it on subsequent requests. This avoids a separate read/create/increment sequence and handles concurrent first visits.

## Lambda configuration

| Variable | Purpose |
|---|---|
| `DDB_TABLE_NAME` | Name of the DynamoDB visitor-counter table |
| `ALLOWED_ORIGIN` | Allowed browser origin; replace the default wildcard with the deployed CloudFront URL |

The Lambda execution role should have only the DynamoDB permissions required for the visitor-counter table. The SAM template applies a table-scoped `DynamoDBCrudPolicy`.

## Validation and deployment

From the repository root:

```bash
sam validate --lint --template-file cloud-resume-challenge/infra/template.yaml
sam build --template-file cloud-resume-challenge/infra/template.yaml
sam deploy --guided --template-file cloud-resume-challenge/infra/template.yaml
```

After deployment, publish the frontend files to the output S3 bucket and configure the API URL in the frontend's `visitor-api-url` meta tag. Set `ALLOWED_ORIGIN` to the exact CloudFront distribution URL, then redeploy or update the stack and verify GET and OPTIONS requests.

## Deployment gates

Before provisioning, the account owner must verify:

- AWS region availability for Lambda, API Gateway, DynamoDB, S3 and CloudFront.
- Current AWS pricing, Free Tier eligibility, quotas and data-transfer charges.
- An AWS Budget and billing alerts.
- IAM permissions and least-privilege execution roles.
- HTTPS delivery, S3 public-access blocking and CloudFront OAC.
- API abuse controls, request monitoring and CORS configuration.
- No AWS credentials or secrets are stored in Git.

The API is public for this learning project. CORS is a browser policy, not authentication; clients can call the endpoint outside a browser. Add appropriate throttling, monitoring and abuse controls before production use.

## Current status

The Lambda handler, DynamoDB counter operation, unit tests and SAM / CloudFormation template are source-controlled. They have not been deployed or verified in a live AWS account. The template must pass SAM validation and be reviewed for account-specific naming, regional availability, pricing and security before deployment.
