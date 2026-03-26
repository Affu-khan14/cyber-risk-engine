import random
from database.mongo_client import get_database


DEVICE_TYPES = ["laptop", "mobile", "tablet"]


def generate_device(device_id, user_id, country):
    device = {
        "device_id": f"D{device_id:06d}",
        "assigned_user": user_id,
        "device_type": random.choice(DEVICE_TYPES),
        "baseline_country": country,
        "device_trust_score": round(random.uniform(0.7, 1.0), 2)
    }
    return device


def main():
    db = get_database()
    users_collection = db["users"]
    devices_collection = db["devices"]

    devices_collection.delete_many({})  # Clear old devices

    users = list(users_collection.find({}))

    device_counter = 1
    all_devices = []

    for user in users:
        user_id = user["user_id"]
        country = user["home_country"]

        # Primary device (100%)
        primary = generate_device(device_counter, user_id, country)
        device_counter += 1
        all_devices.append(primary)

        # Secondary device (60%)
        if random.random() < 0.6:
            secondary = generate_device(device_counter, user_id, country)
            device_counter += 1
            all_devices.append(secondary)

        # Rare device (20%)
        if random.random() < 0.2:
            rare = generate_device(device_counter, user_id, country)
            device_counter += 1
            all_devices.append(rare)

    devices_collection.insert_many(all_devices)

    print(f"{len(all_devices)} devices inserted successfully!")


if __name__ == "__main__":
    main()
