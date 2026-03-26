import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
import matplotlib.pyplot as plt
from database.mongo_client import get_database


def train_model_v2():

    db = get_database()
    collection = db["ml_training_data_v2"]

    print("Loading V2 training dataset...")

    data = list(collection.find({}, {"_id": 0}))

    df = pd.DataFrame(data)

    print(f"Dataset loaded: {len(df)} rows")

    X = df[
        [
            "failed_logins_24h",
            "unique_countries_24h",
            "login_count_1h",
            "failure_ratio_24h",
            "public_ip_ratio_24h",
            "off_hours_logins_24h",
        ]
    ]

    y = df["future_attack"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print("Training RandomForest model...")

    model = RandomForestClassifier(
    n_estimators=300,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

    model.fit(X_train, y_train)
    import joblib

    joblib.dump(model, "ml/cyber_risk_model.pkl")
    print("Model saved successfully.")


    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print("\nClassification Report:\n")
    print(classification_report(y_test, y_pred))

    auc = roc_auc_score(y_test, y_prob)

    print(f"\nROC-AUC Score: {auc:.4f}")

    importances = model.feature_importances_

    plt.bar(X.columns, importances)
    plt.title("Feature Importance")
    plt.xticks(rotation=45)
    plt.show()


if __name__ == "__main__":
    train_model_v2()
    