def calculate_risk_level(probability):

    score = int(probability * 100)

    if score < 30:
        level = "LOW"

    elif score < 60:
        level = "MEDIUM"

    elif score < 80:
        level = "HIGH"

    else:
        level = "CRITICAL"

    return score, level