import random
from datetime import timedelta
from database.mongo_client import get_database


def inject_impossible_travel():
    db = get_database()
    logs_collection = db["logs"]
    users_collection = db["users"]

    users = list(users_collection.find({}))
    total_users = len(users)

    # Select 5% of users
    target_users = random.sample(users, int(0.05 * total_users))

    print(f"Injecting attacks for {len(target_users)} users...")

    for user in target_users:
        user_id = user["user_id"]

        # Get last 7 days logs
        recent_logs = list(
            logs_collection.find(
                {"user_id": user_id}
            ).sort("timestamp", -1).limit(20)
        )

        if not recent_logs:
            continue

        base_log = recent_logs[0]

        # Create impossible travel log 10 mins later
        attack_log = base_log.copy()

        attack_log.pop("_id", None)
  # Let Mongo generate new ID
        attack_log["timestamp"] = base_log["timestamp"] + timedelta(minutes=10)

        # Change country to something different
        possible_countries = ["India", "US", "UK", "Germany", "Singapore"]
        possible_countries.remove(base_log["country"])
        attack_log["country"] = random.choice(possible_countries)

        attack_log["attack_type"] = "impossible_travel"
        attack_log["attack_label"] = 1

        logs_collection.insert_one(attack_log)

    print("Impossible travel attacks injected successfully!")
import random
from datetime import datetime, timedelta
from database.mongo_client import get_database


def inject_credential_stuffing():
    db = get_database()
    logs_collection = db["logs"]
    users_collection = db["users"]

    users = list(users_collection.find({}))
    total_users = len(users)

    # Select 4% of users
    target_users = random.sample(users, int(0.04 * total_users))

    print(f"Injecting credential stuffing for {len(target_users)} users...")

    attacker_ip_type = "public"
    attack_start_time = datetime.now() - timedelta(days=3)

    all_attack_logs = []

    for user in target_users:
        user_id = user["user_id"]
        home_country = user["home_country"]

        # Each user gets 15–30 failed attempts
        attempts = random.randint(15, 30)

        for i in range(attempts):
            log = {
                "user_id": user_id,
                "device_id": "unknown_attacker_device",
                "timestamp": attack_start_time + timedelta(minutes=i),
                "country": home_country,
                "login_success": False,
                "ip_type": attacker_ip_type,
                "attack_type": "credential_stuffing",
                "attack_label": 1
            }

            all_attack_logs.append(log)

        # 5% chance attacker succeeds
        if random.random() < 0.05:
            success_log = {
                "user_id": user_id,
                "device_id": "unknown_attacker_device",
                "timestamp": attack_start_time + timedelta(minutes=attempts + 1),
                "country": home_country,
                "login_success": True,
                "ip_type": attacker_ip_type,
                "attack_type": "credential_stuffing_success",
                "attack_label": 1
            }
            all_attack_logs.append(success_log)

    logs_collection.insert_many(all_attack_logs)

    print(f"{len(all_attack_logs)} credential stuffing logs inserted!")
def inject_account_takeover():
    db = get_database()
    logs_collection = db["logs"]
    users_collection = db["users"]

    users = list(users_collection.find({}))
    total_users = len(users)

    target_users = random.sample(users, int(0.03 * total_users))

    print(f"Injecting account takeover for {len(target_users)} users...")

    base_time = datetime.now() - timedelta(days=2)
    all_attack_logs = []

    for user in target_users:
        user_id = user["user_id"]
        home_country = user["home_country"]

        failure_count = random.randint(8, 15)

        # Failure burst
        for i in range(failure_count):
            log = {
                "user_id": user_id,
                "device_id": "ato_attacker_device",
                "timestamp": base_time + timedelta(minutes=i),
                "country": home_country,
                "login_success": False,
                "ip_type": "public",
                "attack_type": "account_takeover",
                "attack_label": 1
            }
            all_attack_logs.append(log)

        # Successful takeover at off-hours
        success_time = base_time.replace(hour=random.randint(1, 4), minute=random.randint(0, 59))

        success_log = {
            "user_id": user_id,
            "device_id": "ato_attacker_device",
            "timestamp": success_time,
            "country": home_country,
            "login_success": True,
            "ip_type": "public",
            "attack_type": "account_takeover",
            "attack_label": 1
        }

        all_attack_logs.append(success_log)

    logs_collection.insert_many(all_attack_logs)

    print(f"{len(all_attack_logs)} ATO logs inserted!")
def inject_behavioral_drift():
    db = get_database()
    logs_collection = db["logs"]
    users_collection = db["users"]

    users = list(users_collection.find({}))
    target_users = random.sample(users, int(0.02 * len(users)))

    print(f"Injecting behavioral drift for {len(target_users)} users...")

    all_drift_logs = []

    for user in target_users:
        user_id = user["user_id"]
        home_country = user["home_country"]

        base_time = datetime.now() - timedelta(days=10)

        for day in range(10):
            drift_time = base_time + timedelta(days=day)

            # Gradually shift login hour
            hour_shift = day // 2  # increases every 2 days
            login_hour = (user["working_hours"]["start"] + hour_shift) % 24

            drift_log = {
                "user_id": user_id,
                "device_id": "drift_device",
                "timestamp": drift_time.replace(
                    hour=login_hour,
                    minute=random.randint(0, 59)
                ),
                "country": home_country if random.random() > 0.2 else random.choice(
                    ["India", "US", "UK", "Germany", "Singapore"]
                ),
                "login_success": random.random() > 0.1,  # slight failure increase
                "ip_type": "home",
                "attack_type": "behavioral_drift",
                "attack_label": 1
            }

            all_drift_logs.append(drift_log)

    logs_collection.insert_many(all_drift_logs)

    print(f"{len(all_drift_logs)} behavioral drift logs inserted!")

if __name__ == "__main__":
    db = get_database()
    logs_collection = db["logs"]

    logs_collection.delete_many({"attack_type": {"$exists": True}})
    print("Previous attack logs cleared.")

    inject_impossible_travel()
    inject_credential_stuffing()
    inject_account_takeover()
    inject_behavioral_drift()



