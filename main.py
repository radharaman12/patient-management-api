from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import database as db

app = FastAPI(title="Patient Management API")


class Patient(BaseModel):
    id: Annotated[str, Field(..., description="ID of the patient", examples=["P001"])]
    name: Annotated[str, Field(..., description="Name of the patient")]
    city: Annotated[str, Field(..., description="Patient city")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of the patient")]
    gender: Annotated[Literal['male', 'female', 'other'], Field(..., description="Gender of the patient")]
    height: Annotated[float, Field(..., gt=0, description="Height of the patient in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight of the patient in kg")]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"


class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=120)]
    gender: Annotated[Optional[Literal['male', 'female', 'other']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


@app.get("/")
def hello():
    return {"message": "Patient Management System API"}


@app.get("/about")
def about():
    return {"message": "A FastAPI CRUD API to manage patient records."}


@app.get("/view")
def view():
    return db.get_all_patients()


@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="ID of the patient")):
    patient = db.get_patient(patient_id)
    if patient is not None:
        return patient
    raise HTTPException(status_code=404, detail="Patient not found")


@app.get("/sort")
def sort_patient(
    sort_by: str = Query(..., description="Sort by height, weight, or bmi"),
    order: str = Query("asc", description="Sort order: asc or desc"),
):
    valid_fields = ["height", "weight", "bmi"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid field, select from {valid_fields}")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order, select between asc and desc")

    return db.get_sorted_patients(sort_by, order)


@app.post("/create")
def create_patient(patient: Patient):
    created = db.create_patient(patient.id, patient.model_dump(exclude={"id"}))
    if not created:
        raise HTTPException(status_code=400, detail="Patient already exists")

    return JSONResponse(status_code=201, content={"message": "Patient created successfully"})


@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):
    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    def build_updated(existing_patient_info: dict) -> dict:
        existing_patient_info.update(updated_patient_info)
        # Re-validate via Patient so computed fields (bmi, verdict) stay in sync.
        return Patient(id=patient_id, **existing_patient_info).model_dump(exclude={"id"})

    if not db.update_patient(patient_id, build_updated):
        raise HTTPException(status_code=404, detail="Patient not found")

    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})


@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    if not db.delete_patient(patient_id):
        raise HTTPException(status_code=404, detail="Patient not found")

    return {"message": f"Patient {patient_id} deleted successfully"}