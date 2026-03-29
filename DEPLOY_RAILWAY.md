# ChemGurd Railway Deploy

This repository is prepared for a Railway dashboard deployment using Docker and GitHub.

## Services to create in Railway

Create one Railway project with four services:

1. `frontend` from this GitHub repo
2. `backend` from this GitHub repo
3. PostgreSQL using Railway's Postgres template
4. Redis using Railway's Redis template

## Service roots and Dockerfiles

### Frontend service

- Root directory: `/frontend`
- Dockerfile: `frontend/Dockerfile`
- Public domain: yes

### Backend service

- Root directory: `/`
- Dockerfile path variable: `backend/Dockerfile`
- Public domain: yes

The backend uses the repo root as its source so the Docker build can include both `backend/` and `ml/`.

## Backend variables

In the Railway `backend` service variables tab, set:

```env
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
RAILWAY_DOCKERFILE_PATH=backend/Dockerfile
RAILWAY_HEALTHCHECK_TIMEOUT_SEC=300
```

If you rename your database services, replace `Postgres` and `Redis` with the actual Railway service names.

## Frontend variables

In the Railway `frontend` service variables tab, set:

```env
API_URL=https://${{backend.RAILWAY_PUBLIC_DOMAIN}}
```

Replace `backend` with the actual backend service name if you rename it.

## Dashboard steps

1. Push this repository to GitHub.
2. In Railway, create a new empty project.
3. Add a PostgreSQL service.
4. Add a Redis service.
5. Add an empty service named `backend`.
6. Add an empty service named `frontend`.
7. Connect both services to this GitHub repo.
8. Set the `backend` root directory to `/`.
9. Set the `frontend` root directory to `/frontend`.
10. Add the backend variables listed above.
11. Add the frontend variable listed above.
12. Generate a public domain for `backend`.
13. Generate a public domain for `frontend`.
14. Set the backend healthcheck path to `/health`.
15. Deploy both services.

## Expected result

After Railway finishes deploying:

- the frontend should open on the frontend service domain
- the backend health route should return healthy status on `/health`
- predictions should work from the UI without extra setup
- batch and history pages should work using the same backend service

## What is included in the deployed backend

The backend Docker image installs:

- FastAPI and runtime dependencies
- PyTorch CPU build
- Torch Geometric
- torch-scatter
- torch-sparse
- torch-cluster
- scikit-learn
- RDKit
- the local `ml/` model code
- the checked-in model checkpoint and graph data files

## Practical note about ML on Railway

This setup is configured for CPU inference, not GPU inference.

That makes it much more suitable for Railway, but it also means:

- cold starts and first model load will be heavier than a simple API
- inference may be slower than on your local CUDA environment
- the backend service may need a larger Railway machine if memory is tight

## Local smoke test

You can run the same stack locally with:

```powershell
docker compose up -d --build
```

Then open:

- `http://localhost:3000`
- `http://localhost:8000/health`
