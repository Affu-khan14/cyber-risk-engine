from datetime import datetime, timedelta
from pymongo import InsertOne
from database.mongo_client import get_database


def generate_snapshots_v2():
    db = get_database()
    logs_collection = db["logs"]
    snapshots_v2 = db["risk_snapshots_v2"]

    print("Generating V2 snapshots (last 45 days only)...")

    snapshots_v2.delete_many({})

    cutoff_date = datetime.now() - timedelta(days=45)

    users = logs_collection.distinct("user_id")

    batch = []
    batch_size = 5000

    for user_id in users:

        user_logs = list(
            logs_collection.find({
                "user_id": user_id,
                "timestamp": {"$gte": cutoff_date}
            }).sort("timestamp", 1)
        )

        if len(user_logs) == 0:
            continue

        for i in range(len(user_logs)):

            current_time = user_logs[i]["timestamp"]

            window_24h_start = current_time - timedelta(hours=24)
            window_1h_start = current_time - timedelta(hours=1)

            logs_24h = [
                l for l in user_logs
                if window_24h_start <= l["timestamp"] <= current_time
            ]

            logs_1h = [
                l for l in user_logs
                if window_1h_start <= l["timestamp"] <= current_time
            ]

            total_24h = len(logs_24h)
            failed_24h = sum(1 for l in logs_24h if not l.get("login_success", True))
            unique_countries = len(set(l["country"] for l in logs_24h))
            public_ip_count = sum(1 for l in logs_24h if l.get("ip_type") == "public")
            off_hours = sum(
                1 for l in logs_24h
                if l["timestamp"].hour >= 0 and l["timestamp"].hour <= 5
            )

            failure_ratio = failed_24h / total_24h if total_24h > 0 else 0
            public_ip_ratio = public_ip_count / total_24h if total_24h > 0 else 0

            login_1h = len(logs_1h)

            snapshot = {
                "user_id": user_id,
                "snapshot_time": current_time,
                "failed_logins_24h": failed_24h,
                "unique_countries_24h": unique_countries,
                "login_count_1h": login_1h,
                "failure_ratio_24h": failure_ratio,
                "public_ip_ratio_24h": public_ip_ratio,
                "off_hours_logins_24h": off_hours,
                "attack_present": user_logs[i].get("attack_label", 0)
            }

            batch.append(InsertOne(snapshot))

            if len(batch) >= batch_size:
                snapshots_v2.bulk_write(batch)
                batch = []

    if batch:
        snapshots_v2.bulk_write(batch)

    print("V2 snapshot generation completed.")


if __name__ == "__main__":
    generate_snapshots_v2()