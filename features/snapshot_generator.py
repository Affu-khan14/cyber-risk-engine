from datetime import timedelta
from collections import deque
from database.mongo_client import get_database


def generate_snapshots():
    db = get_database()
    logs_collection = db["logs"]
    snapshots_collection = db["risk_snapshots"]

    snapshots_collection.delete_many({})
    print("Previous snapshots cleared.")

    users = logs_collection.distinct("user_id")

    for user_id in users:
        user_logs = list(
            logs_collection.find({"user_id": user_id})
            .sort("timestamp", 1)
        )

        if not user_logs:
            continue

        window = deque()
        failed_count = 0

        for log in user_logs:
            current_time = log["timestamp"]
            window_start_time = current_time - timedelta(hours=24)

            # Add current log to window
            window.append(log)
            if not log["login_success"]:
                failed_count += 1

            # Remove logs outside 24h window
            while window and window[0]["timestamp"] < window_start_time:
                old_log = window.popleft()
                if not old_log["login_success"]:
                    failed_count -= 1

            unique_countries = len(set(l["country"] for l in window))
            login_count_1h = sum(
                1 for l in window
                if l["timestamp"] >= current_time - timedelta(hours=1)
            )

            attack_present = any(
                l.get("attack_label") == 1 for l in window
            )

            snapshot = {
                "user_id": user_id,
                "snapshot_time": current_time,
                "failed_logins_24h": failed_count,
                "unique_countries_24h": unique_countries,
                "login_count_1h": login_count_1h,
                "attack_present": 1 if attack_present else 0
            }

            snapshots_collection.insert_one(snapshot)

    print("Snapshot generation completed.")


if __name__ == "__main__":
    generate_snapshots()
