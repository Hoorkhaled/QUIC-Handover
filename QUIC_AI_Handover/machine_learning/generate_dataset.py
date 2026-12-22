
import pandas as pd
import random
from pathlib import Path

random.seed(42)

data = []

# Generate simulated network measurements
for _ in range(200):

    # Stable network
    data.append({
        "latency": random.uniform(5, 30),
        "packet_loss": random.uniform(0, 0.5),
        "jitter": random.uniform(0, 5),
        "throughput": random.uniform(30, 100),
        "network_status": "Stable"
    })

    # Degrading network
    data.append({
        "latency": random.uniform(50, 120),
        "packet_loss": random.uniform(0.5, 3),
        "jitter": random.uniform(5, 20),
        "throughput": random.uniform(10, 30),
        "network_status": "Degrading"
    })

    # Critical network
    data.append({
        "latency": random.uniform(130, 300),
        "packet_loss": random.uniform(3, 10),
        "jitter": random.uniform(20, 60),
        "throughput": random.uniform(1, 10),
        "network_status": "Critical"
    })

df = pd.DataFrame(data)

project_folder = Path(__file__).resolve().parents[1]
output_folder = project_folder / "data"
output_folder.mkdir(exist_ok=True)

output_file = output_folder / "network_dataset.csv"

df.to_csv(output_file, index=False)

print("Dataset generated successfully!")
print("\nDataset preview:")
print(df.head())

print("\nClass distribution:")
print(df["network_status"].value_counts())

print(f"\nSaved to: {output_file}")
