import random
from datetime import datetime, timedelta
from database.mongo_client import get_database


def generate_logs():
    db = get_database()
    users = list(db["users"].find({}))
    devices = list(db["devices"].find({}))
    logs_collection = db["logs"]

    logs_collection.delete_many({})  # Clear old logs

    # Map user -> devices
    user_devices = {}
    for device in devices:
        user_devices.setdefault(device["assigned_user"], []).append(device)

    all_logs = []

    start_date = datetime.now() - timedelta(days=30)

    for day in range(30):
        current_day = start_date + timedelta(days=day)

        for user in users:
            user_id = user["user_id"]
            home_country = user["home_country"]
            start_hour = user["working_hours"]["start"]
            end_hour = user["working_hours"]["end"]

            daily_login_count = random.randint(8, 20)

            for _ in range(daily_login_count):

                # 95% from home country
                if random.random() < 0.95:
                    country = home_country
                else:
                    country = random.choice(
                        ["India", "US", "UK", "Germany", "Singapore"]
                    )

                # Mostly during working hours
                hour = random.randint(start_hour, end_hour)
                minute = random.randint(0, 59)

                timestamp = current_day.replace(
                    hour=hour,
                    minute=minute,
                    second=0
                )

                # 98% success rate
                login_success = random.random() < 0.98

                # Random device from user’s devices
                device = random.choice(user_devices[user_id])

                log = {
                    "user_id": user_id,
                    "device_id": device["device_id"],
                    "timestamp": timestamp,
                    "country": country,
                    "login_success": login_success,
                    "ip_type": random.choice(
                        ["corporate", "home", "public"]
                    )
                }

                all_logs.append(log)

    logs_collection.insert_many(all_logs)

    print(f"{len(all_logs)} logs inserted successfully!")


if __name__ == "__main__":
    generate_logs()
