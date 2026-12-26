# AWS Cloud Resume Challenge

**Owner:** Athenkosi Gqola  
**Pathway:** Amazon Web Services (AWS)  
**Status:** Responsive frontend and Lambda visitor-counter prototype implemented; AWS infrastructure template and automated checks included

This project is my practical AWS Cloud Resume Challenge. It combines a responsive CV website with an API-based visitor counter, a serverless data store, infrastructure as code and automated validation. The source code and infrastructure definitions are maintained as a learning project; no AWS deployment is claimed until resources have been provisioned and independently verified.

## Target architecture

1. **Amazon S3** stores the static CV website.
2. **Amazon CloudFront** distributes the website over HTTPS, using Origin Access Control to keep the S3 bucket private.
3. **Amazon API Gateway HTTP API** exposes the visitor-count endpoint.
4. **AWS Lambda (Python)** handles requests and increments the visitor counter.
5. **Amazon DynamoDB** stores the counter using an atomic update.
6. **AWS SAM / CloudFormation** defines the infrastructure.
7. **GitHub Actions** validates frontend assets, Python code, tests and the infrastructure template.

## Project structure

```text
cloud-resume-challenge/
├── frontend/
│   ├── index.html
│   ├── 404.html
│   ├── styles.css
│   └── script.js
├── backend/
│   ├── function_app.py
│   ├── counter_store.py
│   ├── requirements.txt
│   └── tests/
├── infra/
│   ├── template.yaml
│   └── README.md
├── scripts/
│   └── validate_frontend.py
└── README.md
```

## Run the frontend locally

1. Clone the repository.
2. Open `cloud-resume-challenge/frontend/` in Visual Studio Code.
3. Open `index.html` in a browser or use the VS Code Live Server extension.
4. The visitor counter remains in its not-deployed state until an API Gateway URL is configured in the `visitor-api-url` meta tag.

## Run backend tests locally

From the backend directory:

```bash
python -m venv .venv
# Activate the virtual environment for your operating system.
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The unit tests use a fake DynamoDB table and do not require AWS credentials or a live AWS account.

## Infrastructure validation

The AWS SAM template is in `infra/template.yaml`. Install the AWS SAM CLI and run:

```bash
sam validate --lint --template-file infra/template.yaml
```

A deployment requires an AWS account, a configured AWS CLI profile, reviewed cost limits and an explicit deployment decision. The template creates billable cloud resources. Do not deploy it until the pricing, regional availability, security settings and budget controls have been checked.

## Deployment sequence

1. Review the AWS architecture, region, pricing and account budget.
2. Validate the SAM / CloudFormation template.
3. Build and deploy the stack using AWS SAM.
4. Publish the frontend files to the provisioned private S3 bucket.
5. Set the Lambda `ALLOWED_ORIGIN` to the CloudFront distribution origin and verify CORS behaviour.
6. Configure the frontend `visitor-api-url` meta tag with the deployed API Gateway endpoint.
7. Test the visitor counter, HTTPS delivery, error handling and CloudFront distribution.
8. Record deployment evidence and actual resource configuration without publishing secrets.

## Security and cost controls

- The S3 bucket is private; CloudFront accesses it through Origin Access Control.
- The Lambda execution role receives access to the visitor-counter DynamoDB table through a scoped SAM policy.
- The visitor endpoint is public by design for this learning project. CORS is not authentication or abuse prevention; rate limiting, monitoring and abuse controls should be reviewed before production use.
- DynamoDB uses on-demand billing in the starter template. Other AWS resources may incur charges, including CloudFront requests and data transfer.
- Never commit AWS access keys, session tokens, deployment credentials or local environment files.
- Use least-privilege IAM, enable budget alerts and review the AWS Free Tier or current pricing before deployment.

## Accuracy and privacy

The CV distinguishes employment from learning projects. Simulated work is labelled as such. No confidential employer, customer or personal information is included. The project documentation distinguishes implemented local code from infrastructure that has not been deployed.

## Repository

[Athenkosi-Gqola — GitHub](https://github.com/athenkosi-gqola-sa/Athenkosi-Gqola)
