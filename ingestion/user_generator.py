import random
from database.mongo_client import get_database


ROLES = ["USER", "MANAGER", "ADMIN"]
COUNTRIES = ["India", "US", "UK", "Germany", "Singapore"]


def generate_user(user_id):
    role = random.choices(
        ROLES,
        weights=[70, 20, 10],
        k=1
    )[0]

    country = random.choice(COUNTRIES)

    start_hour = random.randint(8, 10)
    work_duration = random.randint(8, 10)

    user = {
        "user_id": f"U{user_id:05d}",
        "role": role,
        "home_country": country,
        "working_hours": {
            "start": start_hour,
            "end": start_hour + work_duration
        },
        "devices": []
    }

    return user


def main():
    db = get_database()
    users_collection = db["users"]

    users_collection.delete_many({})  # clear old data

    users = [generate_user(i) for i in range(1, 5001)]

    users_collection.insert_many(users)

    print("5000 users inserted successfully!")


if __name__ == "__main__":
    main()
