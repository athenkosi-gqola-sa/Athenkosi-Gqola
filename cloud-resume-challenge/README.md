# Azure Cloud Resume Challenge

**Owner:** Athenkosi Gqola  
**Pathway:** Microsoft Azure  
**Status:** Frontend foundation complete; backend prototype and automated checks added

This project is the practical starting point for my Microsoft Azure Cloud Resume Challenge. The first stage is a responsive CV website. Later stages will add the cloud architecture and automation components, with each feature documented and tested before it is described as complete.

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
│   ├── host.json
│   └── tests/
├── infra/
│   ├── main.bicep
│   └── README.md
├── scripts/
│   └── validate_frontend.py
└── README.md
```

## Run locally

1. Clone the repository.
2. Open the `cloud-resume-challenge/frontend/` folder in Visual Studio Code.
3. Open `index.html` in a browser, or use the VS Code Live Server extension.
4. Edit the HTML, CSS and JavaScript files as the project develops.

## Current implementation

- Semantic HTML structure and accessible navigation.
- Responsive layout for desktop and mobile screens.
- CV sections for profile, experience, education, skills, projects and contact.
- Small JavaScript enhancement for the current footer year.
- Print stylesheet for a cleaner paper/PDF layout.
- Python Azure Functions v2 visitor-counter API prototype using an atomic Cosmos DB increment.
- Unit tests for counter creation, increments, concurrent first-time creation and unexpected storage errors.
- A Python validation script for duplicate HTML IDs, broken page anchors and missing local assets.
- GitHub Actions workflow to run frontend validation and backend unit tests on pushes and pull requests.

## Planned stages

1. **CV website:** complete and review the frontend content and responsive behaviour.
2. **Azure hosting:** publish the static website using Azure Storage static website hosting.
3. **Visitor counter:** create an API using Azure Functions and persist the count in Azure Cosmos DB.
4. **Infrastructure as code:** define repeatable cloud resources using Bicep.
5. **CI/CD:** configure GitHub Actions to test and deploy changes.
6. **Testing and documentation:** verify the application and record architecture, deployment steps and evidence.

Planned stages are not yet implemented. No Azure deployment, API, database or automated deployment is claimed at this stage.

## Run backend tests locally

From the backend directory, create a virtual environment, install `requirements.txt`, and run `python -m unittest discover -s tests -v`. The unit tests use a fake container and do not require Azure credentials.

For local Azure Functions execution, install Azure Functions Core Tools, copy `local.settings.sample.json` to `local.settings.json`, and set a valid Cosmos DB connection string in the local file. Never commit `local.settings.json` or real credentials.

## Accuracy and privacy

The CV distinguishes professional employment from learning projects. Simulated work is labelled as such. No confidential employer, customer or personal information is included. Contact details on the public CV are intentionally published as professional contact information.

## Repository

[ Athenkosi-Gqola — GitHub ](https://github.com/athenkosi-gqola-sa/Athenkosi-Gqola)
