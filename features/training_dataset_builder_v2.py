from datetime import timedelta
import random
from pymongo import InsertOne
from database.mongo_client import get_database


def build_training_dataset_v2():
    db = get_database()
    snapshots = db["risk_snapshots_v2"]
    training_collection = db["ml_training_data_v2"]

    print("Building ML training dataset V2...")

    training_collection.delete_many({})

    users = snapshots.distinct("user_id")

    batch = []
    batch_size = 5000

    total_positive = 0
    total_negative = 0

    for user_id in users:

        user_snaps = list(
            snapshots.find({"user_id": user_id})
            .sort("snapshot_time", 1)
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
                "failed_logins_24h": user_snaps[i]["failed_logins_24h"],
                "unique_countries_24h": user_snaps[i]["unique_countries_24h"],
                "login_count_1h": user_snaps[i]["login_count_1h"],
                "failure_ratio_24h": user_snaps[i]["failure_ratio_24h"],
                "public_ip_ratio_24h": user_snaps[i]["public_ip_ratio_24h"],
                "off_hours_logins_24h": user_snaps[i]["off_hours_logins_24h"],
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

    print("Training dataset V2 completed.")
    print(f"Positive samples: {total_positive}")
    print(f"Negative samples: {total_negative}")


if __name__ == "__main__":
    build_training_dataset_v2()