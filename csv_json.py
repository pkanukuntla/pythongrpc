
import pandas as pd

csv_file = 'dummy_patients_data.csv'
json_file = 'dummy_patients_data.json'

# Load CSV into DataFrame
df = pd.read_csv(csv_file)

# Convert to JSON list of dicts
df.to_json(json_file, orient='records', indent=2)

print(f"✅ Converted {csv_file} to {json_file}")
