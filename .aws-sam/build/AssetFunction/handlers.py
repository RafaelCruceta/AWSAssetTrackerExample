
import json
import os
import uuid
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS"
        },
        "body": json.dumps(body)
    }

def router(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod")
    path = event.get("requestContext", {}).get("http", {}).get("path") or event.get("path")
    # Normalize path for local/sam vs api gateway differences
    if path and "assets" in path and path.startswith("/") is False:
        path = "/" + path

    if method == "OPTIONS":
        return _response(200, {"ok": True})

    if method == "GET" and path == "/assets":
        return list_assets(event, context)
    if method == "GET" and path.startswith("/assets/"):
        asset_id = path.split("/assets/")[1]
        return get_asset(asset_id)
    if method == "POST" and path == "/assets":
        body = {}
        if event.get("body"):
            try:
                body = json.loads(event["body"])
            except Exception:
                pass
        return upsert_asset(body)
    if method == "DELETE" and path.startswith("/assets/"):
        asset_id = path.split("/assets/")[1]
        return delete_asset(asset_id)

    return _response(404, {"message": "Not Found"})

def list_assets(event, context):
    # Simple full table scan for demo purposes (suitable for small demo datasets)
    resp = table.scan(Limit=100)
    items = resp.get("Items", [])
    # Sort by updatedAt desc if present
    items.sort(key=lambda x: x.get("updatedAt", ""), reverse=True)
    return _response(200, {"items": items})

def get_asset(asset_id):
    resp = table.get_item(Key={"assetId": asset_id})
    item = resp.get("Item")
    if not item:
        return _response(404, {"message": "Asset not found"})
    return _response(200, item)

def upsert_asset(body):
    # Generalized asset fields
    asset_id = body.get("assetId") or str(uuid.uuid4())
    name = body.get("name", "Unnamed Asset")
    status = body.get("status", "unknown")
    location = body.get("location", "unspecified")
    metadata = body.get("metadata", {})  # free-form object/map
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).isoformat()

    item = {
        "assetId": asset_id,
        "name": name,
        "status": status,
        "location": location,
        "metadata": metadata,
        "updatedAt": now
    }
    table.put_item(Item=item)
    return _response(200, item)

def delete_asset(asset_id):
    table.delete_item(Key={"assetId": asset_id})
    return _response(200, {"deleted": asset_id})
