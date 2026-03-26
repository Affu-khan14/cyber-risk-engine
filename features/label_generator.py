from datetime import timedelta
from pymongo import UpdateOne
from database.mongo_client import get_database


def generate_future_labels():
    db = get_database()
    snapshots = db["risk_snapshots"]

    print("Generating future attack labels (optimized)...")

    users = snapshots.distinct("user_id")

    for user_id in users:
        user_snaps = list(
            snapshots.find({"user_id": user_id})
            .sort("snapshot_time", 1)
        )

        n = len(user_snaps)
        updates = []

        future_pointer = 0
        future_attack_count = 0

        for i in range(n):

            current_time = user_snaps[i]["snapshot_time"]
            future_window_end = current_time + timedelta(hours=24)

            # Move future pointer forward
            while future_pointer < n and user_snaps[future_pointer]["snapshot_time"] <= future_window_end:
                if user_snaps[future_pointer].get("attack_present") == 1:
                    future_attack_count += 1
                future_pointer += 1

            # Remove current snapshot if it was counted
            if user_snaps[i].get("attack_present") == 1:
                future_attack_count -= 1

            future_attack = 1 if future_attack_count > 0 else 0

            updates.append(
                UpdateOne(
                    {"_id": user_snaps[i]["_id"]},
                    {"$set": {"future_attack": future_attack}}
                )
            )

        if updates:
            snapshots.bulk_write(updates)

    print("Future labels generated successfully.")


if __name__ == "__main__":
    generate_future_labels()
