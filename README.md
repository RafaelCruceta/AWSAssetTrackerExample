
# Serverless Asset Tracking Portal (Generalized Demo)

A minimal, interview-ready demo you can deploy quickly:

- **Backend**: AWS Lambda (Python) + DynamoDB + API Gateway (HTTP API)
- **Frontend**: Static site (HTML/JS/CSS) for S3 hosting
- **CI/CD**: GitHub Actions workflow included (optional)

> "Assets" are intentionally **general**: equipment, inventory, parts, documents—any record with a name, status, location, and free-form metadata.

---

## 1) Prereqs
- AWS account with IAM permissions to deploy SAM stacks
- AWS CLI & SAM CLI installed and configured
- (Optional) GitHub repo + AWS credentials as repo secrets for CI/CD

## 2) Deploy the backend (SAM)
```bash
sam build
sam deploy --guided
# choose a stack name, region, and accept creation of roles
```
After deploy, note the output value **ApiUrl** (e.g., `https://abc123.execute-api.us-east-1.amazonaws.com`).

## 3) Wire up the frontend
Edit `frontend/app.js` and replace:
```js
const API_BASE_URL = "<<API_URL>>";
```
with your actual ApiUrl.

### Quick S3 static hosting (optional)
```bash
aws s3 mb s3://<your-unique-bucket-name>
aws s3 website s3://<your-unique-bucket-name>/ --index-document index.html
aws s3 sync frontend/ s3://<your-unique-bucket-name>/
# Make the files public via S3 static website OR serve locally with:
# python -m http.server --directory frontend 8080
```

## 4) Try it
- Open the site
- Create a few assets ("Laptop A", status "active", location "Shelf 2", metadata `{"owner":"team-1"}`)
- Refresh to see the list update
- Delete one to test end-to-end

## 5) API quick tests (curl)
```bash
curl "$API_BASE_URL/assets"
curl -X POST "$API_BASE_URL/assets" -d '{"name":"Demo Item","status":"active","location":"A1","metadata":{"priority":"low"}}' -H "Content-Type: application/json"
curl "$API_BASE_URL/assets"
```

## 6) CI/CD (optional)
Push this repo to GitHub and add repo secrets `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and (if needed) `AWS_REGION`. The included workflow deploys on push to `main`.

## Architecture
- **API Gateway (HTTP API)** exposes `/assets` endpoints
- **Lambda** routes requests and handles CRUD
- **DynamoDB** stores records with keys: `assetId`, `name`, `status`, `location`, `metadata`, `updatedAt`
- **CloudWatch** captures logs and errors automatically

---
### Notes for interviews
- CORS enabled for quick demos
- Table scan used for simplicity; in production, you'd add GSIs or queries
- Can easily extend with auth (Cognito), pagination, and validation
