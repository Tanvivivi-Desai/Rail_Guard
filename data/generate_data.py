import pandas as pd
import random

random.seed(42)

records = []

for _ in range(2500):
    month = random.choice([11, 12, 1, 2, 3])
    hour = random.randint(0, 23)

    visibility_km = round(random.uniform(0.1, 10.0), 2)
    previous_delay = random.randint(0, 240)

    # Synthetic demonstration logic
    fog_effect = max(0, 4 - visibility_km) * 18
    previous_effect = previous_delay * 0.35

    night_effect = 20 if hour <= 6 else 0
    winter_effect = 15 if month in [12, 1] else 0

    actual_delay = (
        fog_effect
        + previous_effect
        + night_effect
        + winter_effect
        + random.uniform(-10, 15)
    )

    actual_delay = max(0, round(actual_delay, 2))

    records.append({
        "month": month,
        "hour": hour,
        "visibility_km": visibility_km,
        "previous_delay": previous_delay,
        "actual_delay": actual_delay
    })

df = pd.DataFrame(records)

df.to_csv("train_delays.csv", index=False)

print("Dataset generated successfully!")
print("Total records:", len(df))
print(df.head())