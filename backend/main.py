from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import json
from pydantic import BaseModel, Field, computed_field
from typing import Literal, Annotated, Optional


app= FastAPI()

# GET REQUEST----->

@app.get("/")
def first():
  return {"message": "Hello duniya"}

@app.get("/about")
def about():
  return{"message:my name is AKSHAT JAIN"}


def load_data():
  with open("patients.json", "r") as file:
    patients_data = json.load(file)
  return patients_data

@app.get("/view")
def view():
  data=load_data()
  return data

# PATH PARAMETER------>

@app.get("/patients/{patient_id}")
def view_patients(patient_id:str=Path(...,description='Id of the patient',examples='P001')):
  data=load_data()
  if patient_id in data:
    return data[patient_id]
  raise HTTPException(status_code=404, detail='patient not found')

# QUERY PARAMETER------->

@app.get("/sort")
def sort(sort_by:str=Query(...,description='sort by height, weight or age'),
         order:str=Query('asc',description='sort by desc or asc')):
  valid_fields=['height','weight','age']
  if sort_by not in valid_fields:
    raise HTTPException(status_code=400,detail='invalid field')
  valid_order=['asc','desc']
  if order not in valid_order:
    raise HTTPException(status_code=400,detail='invalid field')
  
  data=load_data()
  sort_order=True if order=='desc' else False 
  sorted_data=sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=sort_order)

  return sorted_data


# POST REQUEST------>

# now we will create the post request---->
# now we will add the new patients----->
# use of pydantic here--->

def save_data(data):
  with open('patients.json','w') as f:
    json.dump(data,f)

# pydentic model---->

class patient(BaseModel):
  id:Annotated[str,Field(...,description='id of the patient',example='P001')]
  name:Annotated[str,Field(...,description='full name of the patient')]
  city:Annotated[str,Field(...,description='name of the city')]
  age:Annotated[int,Field(...,gt=0,lt=120,description='age of the patient')]
  gender:Annotated[str,Field(...,description='gender of the patient')]
  height:Annotated[float,Field(...,description='height of the patient in mtrs')]
  weight:Annotated[float,Field(...,description='weight of the patient in kg')]

  @computed_field
  @property
  def bmi(self)->float:
    bmi=round(self.weight/(self.height**2),2)
    return bmi
  
  @computed_field
  @property
  def verdict(self)->str:
    if(self.bmi<18.5):return 'UnderWeight'
    elif(self.bmi<25):return 'Normal'
    else: return 'OverWeight'

# api router--->

@app.post("/create")
def create(patient:patient):

  # load the existing data
  data=load_data()

  # if added patient is already exist
  if patient.id in data:
    raise HTTPException(status_code=400,detail="patient is already exist")
  
  # otherwise add the patient
  data[patient.id]=patient.model_dump(exclude=['id'])

  save_data(data)

  return JSONResponse(status_code=201, content={'message':'patient created successfully'})

# PUT REQUEST-------->
# update endpoint----->

class user_input(BaseModel):
  name:Annotated[Optional[str], Field(default=None)]
  city:Annotated[Optional[str], Field(default=None)]
  age:Annotated[Optional[int], Field(default=None,gt=0,lt=120)]
  gender:Annotated[Optional[Literal['Male','Female']], Field(default=None)]
  height:Annotated[Optional[float],Field(default=None)]
  weight:Annotated[Optional[float], Field(default=None)]

@app.put("/update/{patient_id}")
def update_patient(patient_id:str,user_input:user_input):
  data=load_data()

  if patient_id not in data:
    raise HTTPException(status_code=400,detail='patient not found')
  
  patient_info=data[patient_id]
  updated_user_info=user_input.model_dump(exclude_unset=True)

  for key,value in updated_user_info.items():
    patient_info[key]=value

  patient_info['id'] = patient_id
  patient_pydandic_obj = patient(**patient_info)
  #-> pydantic object -> dict
  patient_info = patient_pydandic_obj.model_dump(exclude='id')

  # add this dict to data
  data[patient_id] = patient_info

  # save data
  save_data(data)

  return JSONResponse(status_code=201,content=({'message':'patient updated'}))


# delete endpoint---->

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id:str):
  data=load_data()

  if patient_id not in data:
    raise HTTPException(status_code=400, detail='patient not found')
  
  del data[patient_id]

  save_data(data)

  return JSONResponse(status_code=200, content=({'message':'patient deleted'}))
