import database as db
from main import Patient

SAMPLE_PATIENTS = [
    {"id": "P002", "name": "Priya Verma", "city": "Mumbai", "age": 25, "gender": "female", "height": 1.6, "weight": 55.0},
    {"id": "P003", "name": "Rahul Gupta", "city": "Jaipur", "age": 32, "gender": "male", "height": 1.78, "weight": 80.0},
    {"id": "P004", "name": "Sneha Patel", "city": "Ahmedabad", "age": 29, "gender": "female", "height": 1.65, "weight": 60.0},
    {"id": "P005", "name": "Vikram Singh", "city": "Chandigarh", "age": 35, "gender": "male", "height": 1.8, "weight": 85.0},
    {"id": "P006", "name": "Neha Singh", "city": "Lucknow", "age": 30, "gender": "female", "height": 1.62, "weight": 58.0},
    {"id": "P007", "name": "Arjun Mehta", "city": "Pune", "age": 27, "gender": "male", "height": 1.73, "weight": 68.0},
    {"id": "P008", "name": "Kavita Reddy", "city": "Hyderabad", "age": 31, "gender": "female", "height": 1.58, "weight": 54.0},
    {"id": "P009", "name": "Rohit Kumar", "city": "Patna", "age": 33, "gender": "male", "height": 1.76, "weight": 78.0},
    {"id": "P010", "name": "Anjali Das", "city": "Kolkata", "age": 26, "gender": "female", "height": 1.63, "weight": 57.0},
]


def seed() -> int:
    db.init_db()
    inserted = 0
    for item in SAMPLE_PATIENTS:
        patient = Patient(**item)
        if db.create_patient(patient.id, patient.model_dump(exclude={"id"})):
            inserted += 1
    return inserted


if __name__ == "__main__":
    count = seed()
    print(f"Seeded {count} new patient record(s) into {db.DB_FILE.name}.")
