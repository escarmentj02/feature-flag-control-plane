# Feature Flag Control Plane

A compact HTTP API for managing feature flags and evaluating percentage rollouts consistently for a given user.

## Run

```powershell
python server.py
# In another terminal
Invoke-RestMethod http://localhost:8080/flags/recommendations?user_id=ada
```

## API

- `GET /health` — liveness endpoint.
- `GET /flags/{key}?user_id={id}` — evaluates a flag for a user.
- `POST /flags/{key}` — changes a flag definition in memory.

The rollout bucket uses SHA-256 rather than randomness, so the same user gets a stable treatment.
