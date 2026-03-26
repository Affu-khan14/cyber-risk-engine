from datetime import datetime, timedelta
import random
from pymongo import InsertOne
from database.mongo_client import get_database


def build_training_dataset():
    db = get_database()
    snapshots = db["risk_snapshots"]
    training_collection = db["ml_training_data"]

    print("Building ML training dataset (batched insert)...")

    training_collection.delete_many({})

    cutoff_date = datetime.now() - timedelta(days=30)

    users = snapshots.distinct("user_id")

    batch = []
    batch_size = 5000

    total_positive = 0
    total_negative = 0

    for user_id in users:

        user_snaps = list(
            snapshots.find({
                "user_id": user_id,
                "snapshot_time": {"$gte": cutoff_date}
            }).sort("snapshot_time", 1)
        )

        n = len(user_snaps)
        future_pointer = 0
        future_attack_count = 0

        for i in range(n):

            current_time = user_snaps[i]["snapshot_time"]
            future_window_end = current_time + timedelta(hours=24)

            while future_pointer < n and user_snaps[future_pointer]["snapshot_time"] <= future_window_end:
                if user_snaps[future_pointer]["attack_present"] == 1:
                    future_attack_count += 1
                future_pointer += 1

            if user_snaps[i]["attack_present"] == 1:
                future_attack_count -= 1

            future_attack = 1 if future_attack_count > 0 else 0

            row = {
                "user_id": user_snaps[i]["user_id"],
                "snapshot_time": user_snaps[i]["snapshot_time"],
                "failed_logins_24h": user_snaps[i]["failed_logins_24h"],
                "unique_countries_24h": user_snaps[i]["unique_countries_24h"],
                "login_count_1h": user_snaps[i]["login_count_1h"],
                "future_attack": future_attack
            }

            if future_attack == 1:
                total_positive += 1
                batch.append(InsertOne(row))

            else:
                if random.random() < 0.1:
                    total_negative += 1
                    batch.append(InsertOne(row))

            if len(batch) >= batch_size:
                training_collection.bulk_write(batch)
                batch = []

    if batch:
        training_collection.bulk_write(batch)

    print("Training dataset completed.")
    print(f"Positive samples: {total_positive}")
    print(f"Negative samples: {total_negative}")


if __name__ == "__main__":
    build_training_dataset()