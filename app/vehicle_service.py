"""Vehicle Service API.

A minimal implementation of the Vehicle Service contract defined in the Postman
"Vehicle Service Collection". Pure standard library + Flask, in-memory storage.

Endpoints (all require the X-API-Key header):
    POST   /vehicles        -> 201 | 400 | 409
    GET    /vehicles        -> 200
    GET    /vehicles/<id>   -> 200 | 404
    PATCH  /vehicles/<id>   -> 200 | 400 | 404
    DELETE /vehicles/<id>   -> 204 | 404

Auth: the collection defines API Key auth via the X-API-Key header. The expected
key is read from the API_KEY environment variable (never hardcoded).
"""

import os
import uuid

from flask import Flask, jsonify, request

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Storage - seeded with the same two vehicles the Postman mock returns so the
# collection's example requests (e.g. GET /vehicles/1) work out of the box.
# ---------------------------------------------------------------------------
vehicles = [
    {"id": 1, "nickName": "The Lisa Marie", "vin": "4M2DV11W4RDJ53329",
     "make": "Mercury", "model": "Villager", "year": "1994", "miles": 159864},
    {"id": 2, "nickName": "Dolly", "vin": "JN8AZ2KR1AT169594",
     "make": "Nissan", "model": "Cube", "year": "2010", "miles": 59000},
]


def find_vehicle(vehicle_id):
    """Return the vehicle whose id matches (string-compared), or None."""
    return next((v for v in vehicles if str(v["id"]) == str(vehicle_id)), None)


# ---------------------------------------------------------------------------
# Authentication - API Key in the X-API-Key header (collection auth config).
# ---------------------------------------------------------------------------
@app.before_request
def require_api_key():
    expected = os.environ.get("API_KEY")
    if not expected:
        # Fail closed: refuse to serve if the server was started without a key.
        return jsonify({"error": "Server misconfigured",
                        "message": "API_KEY environment variable is not set."}), 500
    if request.headers.get("X-API-Key") != expected:
        return jsonify({"error": "Unauthorized",
                        "message": "Missing or invalid X-API-Key header."}), 401


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/vehicles")
def list_vehicles():
    return jsonify(vehicles), 200


@app.post("/vehicles")
def create_vehicle():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not body.get("vin"):
        return jsonify({"message": "Request body missing required attribute: vin"}), 400

    existing = next((v for v in vehicles if v["vin"] == body["vin"]), None)
    if existing:
        return jsonify({
            "message": f"Vehicle with VIN {body['vin']} already exists. "
                       f"Existing vehicle ID: {existing['id']}"
        }), 409

    created = {
        "id": str(uuid.uuid4()),
        "nickName": body.get("nickName"),
        "vin": body["vin"],
        "make": body.get("make"),
        "model": body.get("model"),
        "year": body.get("year"),
        "miles": body.get("miles"),
    }
    vehicles.append(created)
    return jsonify(created), 201


@app.get("/vehicles/<vehicle_id>")
def retrieve_vehicle(vehicle_id):
    vehicle = find_vehicle(vehicle_id)
    if vehicle is None:
        return jsonify({"message": f"Vehicle with id: {vehicle_id} not found."}), 404
    return jsonify(vehicle), 200


@app.patch("/vehicles/<vehicle_id>")
def update_vehicle(vehicle_id):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"message": "Bad request body."}), 400

    vehicle = find_vehicle(vehicle_id)
    if vehicle is None:
        return jsonify({"message": f"Vehicle with id: {vehicle_id} not found."}), 404

    for key, value in body.items():
        if key != "id":  # id is immutable
            vehicle[key] = value
    return jsonify(vehicle), 200


@app.delete("/vehicles/<vehicle_id>")
def delete_vehicle(vehicle_id):
    vehicle = find_vehicle(vehicle_id)
    if vehicle is None:
        return jsonify({"message": f"Vehicle with id: {vehicle_id} not found."}), 404
    vehicles.remove(vehicle)
    return "", 204


@app.errorhandler(500)
def internal_error(_err):
    return jsonify({"error": "Internal Server Error",
                    "message": "An unexpected error occurred."}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "4501"))
    app.run(host="127.0.0.1", port=port)
