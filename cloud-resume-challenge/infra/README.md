# Azure infrastructure plan

This folder records the intended infrastructure design before any Azure resources are provisioned.

## Target architecture

1. **Azure Storage static website** serves the HTML, CSS and JavaScript frontend.
2. **Azure Functions (Python v2 programming model)** exposes the anonymous HTTP visitor-count endpoint.
3. **Azure Cosmos DB for NoSQL** stores one counter document, partitioned by the fixed key `resume`.
4. **Bicep** will define the Storage account, Function App hosting plan, Function App settings, Cosmos DB account, database and container.
5. **GitHub Actions** runs repository checks on pushes and pull requests. A deployment workflow is intentionally withheld until the resource configuration, secrets and budget controls are reviewed.

## Configuration contract

The Function App expects these application settings:

| Setting | Purpose |
|---|---|
| `COSMOS_DB_CONNECTION_STRING` | Cosmos DB connection string; store as a secret app setting, never in Git |
| `COSMOS_DB_DATABASE` | Database name; default `resume` |
| `COSMOS_DB_CONTAINER` | Container name; default `visitorCounts` |
| `ALLOWED_ORIGIN` | Exact static website origin allowed by the API |

The Cosmos DB container must use partition-key path `/partitionKey`. The counter document uses id `visitor-counter` and partition-key value `resume`.

## Deployment gates

Do not provision resources until all of the following have been checked by the account owner:

- The chosen Azure region supports every selected service and hosting tier.
- Pricing, free-grant eligibility, quota limits and possible data-transfer charges are understood.
- A spending budget and alert are configured where available.
- The API's public access, CORS origin and abuse controls are reviewed.
- No secrets are committed to the repository.
- The Bicep template has been compiled and validated in the target subscription.

The visitor endpoint is public by design for this learning project. CORS is a browser access policy, not authentication or abuse prevention. A public endpoint can be called outside a browser; add appropriate rate limiting and monitoring before treating it as a production service.

## Current status

A starter Bicep template is present in `main.bicep` for the two Storage accounts, Linux Consumption Function App, serverless Cosmos DB account, database and counter container. The template is not yet compiled or deployed. Region support, resource-name uniqueness, quotas, pricing and security settings must be checked before deployment. This document does not claim that any Azure resources exist.
