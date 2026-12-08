# Vehicle Service API — Python implementation

A Flask implementation of the contract defined by the **Vehicle Service Collection**
in Postman. Responses mirror the documented examples and the collection's mock.

## Endpoints

| Operation    | Method   | Path             | Success | Errors        |
|--------------|----------|------------------|---------|---------------|
| Create       | `POST`   | `/vehicles`      | 201     | 400, 409      |
| Retrieve all | `GET`    | `/vehicles`      | 200     | —             |
| Retrieve one | `GET`    | `/vehicles/<id>` | 200     | 404           |
| Update       | `PATCH`  | `/vehicles/<id>` | 200     | 400, 404      |
| Delete       | `DELETE` | `/vehicles/<id>` | 204     | 404           |

## Authentication

Every request must include an `X-API-Key` header, matching the collection's API Key
auth config. The expected key is read from the `API_KEY` environment variable — it is
never hardcoded in the repo. Requests without a valid key get `401`.

## Setup

```bash
cd app
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run

Set your API key and start the service (defaults to port 4501, matching the Postman
"Mock Environment"):

```bash
# Windows (PowerShell)
$env:API_KEY="your-secret-key"; python vehicle_service.py
# macOS/Linux
API_KEY=your-secret-key python vehicle_service.py
```

Then point the collection's `{{baseUrl}}` at `http://localhost:4501`, set the API
key in the collection auth, and run the requests.

> **Note:** The repo README mentions JWT Bearer auth, but the collection's actual
> auth config uses an API Key (`X-API-Key` header). This implementation follows the
> collection config. If you want JWT instead, let me know and I'll switch it.

## Storage

Vehicles are stored in memory and seeded with the two vehicles from the mock, so
`GET /vehicles/1` works immediately. Data resets on restart.
