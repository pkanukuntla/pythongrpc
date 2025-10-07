from faker import Faker
import pandas as pd
import random

# Initialize Faker
fake = Faker()

# Number of records and features
num_patients = 100000

# Define the base features from Faker
def generate_patient():
    return {
        'patient_id': fake.uuid4(),
        'first_name': fake.first_name(),
        'last_name': fake.last_name(),
        'gender': random.choice(['Male', 'Female', 'Other']),
        'dob': fake.date_of_birth(minimum_age=0, maximum_age=100),
        'email': fake.email(),
        'phone_number': fake.phone_number(),
        'address': fake.address().replace("\n", ", "),
        'city': fake.city(),
        'state': fake.state(),
        'zip_code': fake.zipcode(),
        'country': fake.country(),
        'ssn': fake.ssn(),
        'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        'height_cm': round(random.uniform(140, 200), 1),
        'weight_kg': round(random.uniform(45, 150), 1),
        'bmi': round(random.uniform(18.5, 40.0), 1),
        'smoker': random.choice(['Yes', 'No']),
        'alcohol_consumption': random.choice(['None', 'Low', 'Moderate', 'High']),
        'exercise_frequency': random.choice(['None', 'Occasional', 'Regular']),
        'chronic_conditions': random.randint(0, 5),
        'medications': random.randint(0, 10),
        'allergies': random.choice(['None', 'Mild', 'Severe']),
        'insurance_provider': fake.company(),
        'insurance_policy_number': fake.bothify(text='??########'),
        'last_visit': fake.date_this_year(),
        'next_appointment': fake.date_between(start_date='today', end_date='+90d'),
    }

# Generate remaining dummy features
def generate_dummy_features():
    return {f'feature_{i}': round(random.uniform(0, 100), 2) for i in range(28, 101)}

# Generate all patient records
data = []
for _ in range(num_patients):
    patient_data = generate_patient()
    patient_data.update(generate_dummy_features())
    data.append(patient_data)

# Convert to DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv("dummy_patients_data.csv", index=False)
print("CSV file saved as dummy_patients_data.csv")