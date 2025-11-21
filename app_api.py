import pickle
import uvicorn
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import numpy as np
from enum import Enum, IntFlag, auto

app = FastAPI()

try:
    with open('satisfaction_model.pkl', 'rb') as f:
        model = pickle.load(f)
    print("Модель успешно загружена")
except Exception as e:
    print(f"Ошибка загрузки модели: {e}")
    model = None

'''
class PredictionInput(BaseModel):
    Dept: str
    Level: str
    Workload: str
    EmploymentYears: int
    LastYearViolations: str
    SupervisorEvaluation: int
    Salary: int
'''

class DeptEnum(str, Enum):
    HR = "hr"
    TECHNOLOGY = "technology"
    PURCHASING = "purchasing"
    MARKETING = "marketing"
    SALES = "sales"
    

class LevelEnum(str, Enum):
    JUNIOR = "junior"
    MIDDLE = "middle"
    SENIOR = "sinior"   

class WorkloadEnum(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class LastYearViolationsEnum(str, Enum):
    NO = "no"
    YES = "yes"

class PredictionInput(BaseModel):
    Dept: DeptEnum
    Level: LevelEnum
    Workload: WorkloadEnum
    EmploymentYears: int = Field(ge=0, le=50, description="Years of employment")
    LastYearViolations: LastYearViolationsEnum
    SupervisorEvaluation: int = Field(ge=1, le=5, description="Evaluation score from 1 to 5")
    Salary: int = Field(ge=30000, description="Salary amount")

@app.get("/")
def root():
    return {"message": "Satisfaction Prediction API"}

@app.get("/health")
def health():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "OK", "model_loaded": model is not None}

@app.post('/predict_model')
def predict_model(input_data: PredictionInput):

    new_data = pd.DataFrame({
        'dept': [input_data.Dept.value],
        'level': [input_data.Level.value],
        'workload': [input_data.Workload.value],
        'employment_years': [input_data.EmploymentYears],
        'last_year_violations': [input_data.LastYearViolations.value],
        'supervisor_evaluation': [input_data.SupervisorEvaluation],
        'salary': [input_data.Salary]
    })

    probabilities = model.predict_proba(new_data)
    prob_class_1 = probabilities[0, 1]

    result = "Satisfied" if prob_class_1 >= 0.5 else "Not satisfied"
    
    return {
        'prediction': result
    }

if __name__ == '__main__':
    uvicorn.run(app, host="0.0.0.0", port=5000)