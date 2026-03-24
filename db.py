import os
import subprocess
import time
from datetime import datetime

import pymongo
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://127.0.0.1:27017")
DB_NAME = "civic_echo"
REPORTS_COLLECTION = "reports"

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "db")
LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "mongod.log")


def _ensure_mongo_running():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=1000)
        client.admin.command("ping")
        return True
    except Exception:
        pass

    os.makedirs(DATA_DIR, exist_ok=True)
    subprocess.Popen(
        [
            "mongod",
            "--dbpath", DATA_DIR,
            "--fork",
            "--logpath", LOG_PATH,
            "--bind_ip", "127.0.0.1",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(10):
        time.sleep(1)
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=1000)
            client.admin.command("ping")
            return True
        except Exception:
            pass
    return False


def get_db():
    _ensure_mongo_running()
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    return client[DB_NAME]


def get_reports_collection():
    db = get_db()
    collection = db[REPORTS_COLLECTION]
    collection.create_index([("created_at", pymongo.DESCENDING)])
    collection.create_index([("issue_type", pymongo.ASCENDING)])
    collection.create_index([("status", pymongo.ASCENDING)])
    return collection


def insert_report(report_data: dict) -> str:
    collection = get_reports_collection()
    report_data["created_at"] = datetime.utcnow()
    report_data["status"] = "Pending"
    result = collection.insert_one(report_data)
    return str(result.inserted_id)


def get_all_reports(issue_type: str = None, status: str = None, search: str = None) -> list:
    collection = get_reports_collection()
    query = {}

    if issue_type and issue_type != "All":
        query["issue_type"] = issue_type

    if status and status != "All":
        query["status"] = status

    if search:
        query["$or"] = [
            {"address": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
        ]

    reports = list(collection.find(query).sort("created_at", pymongo.DESCENDING))
    for r in reports:
        r["_id"] = str(r["_id"])
        if isinstance(r.get("created_at"), datetime):
            r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M")
    return reports


def update_report_status(report_id: str, new_status: str) -> bool:
    from bson import ObjectId
    collection = get_reports_collection()
    result = collection.update_one(
        {"_id": ObjectId(report_id)},
        {"$set": {"status": new_status, "updated_at": datetime.utcnow()}},
    )
    return result.modified_count > 0


def delete_report(report_id: str) -> bool:
    from bson import ObjectId
    collection = get_reports_collection()
    result = collection.delete_one({"_id": ObjectId(report_id)})
    return result.deleted_count > 0


def get_counts() -> dict:
    collection = get_reports_collection()
    total = collection.count_documents({})
    resolved = collection.count_documents({"status": "Resolved"})
    pending = collection.count_documents({"status": "Pending"})
    in_progress = collection.count_documents({"status": "In Progress"})
    return {
        "total": total,
        "resolved": resolved,
        "pending": pending,
        "in_progress": in_progress,
    }
