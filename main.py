from fastapi import FastAPI ,HTTPException,Path,Query
import json
from pydantic import BaseModel,Field,EmailStr,field_validator,computed_field
app = FastAPI()
@app.get('/')
def greet():
    return {"hello this is fast api"}
def get_data():
    with open("students.json","r") as file:
        return json.load(file)
def save_data(data):
    with open("students.json","w") as file:
        json.dump(data,file,indent=4)

@app.get('/student')    
def student():
    return get_data()    
@app.get("/student/{student_id}")
def get_id(student_id:str= Path(...,description ="this is id of student",
                    examples=["1"]    )
                                ):
    data = get_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail = f"student with id '{student_id}' doesnot found"
        )

    return data[student_id]
@app.get('/filter')
def filter_student(course:str):
    data =get_data()
sort_fields =["marks","age","name"]
sort_order=["asc","dsc"]
@app.get('/sort')
def sort_students(    
    sort_by:str=Query(None,description ="sort by names,age",examples=["marks"]),
    order:str=Query(None,description ="sort by asc or dsc",examples=["asc"])
):
    if sort_by not in sort_fields:
        raise HTTPException(
            status_code=404,
            detail=f"invaild sort by ,choose from '{sort_fields}'"
        )
         
    if order not in sort_order:
        raise HTTPException(
            status_code=404,
            detail=f"invaild order,choose from this'{sort_order}'"
        )
    data =get_data()
    student =[]
    for student_id,info in data.items():
        info["id"] =student_id
        student.append(info)
    reverse =(order=="dsc")
    sorted_student = sorted(student,key=lambda s:s[sort_by],reverse=reverse)
    return sorted_student    
@app.get('/paginate')
def paginate_student(page:int= Query(1,ge=1,description="which page do you want")
                     ,limit:int= Query(2,ge=1,le=100,description="limit of page")):
    data= get_data()
    student =[]
    for student_id,info in data.items():
        info["id"] =student_id
        student.append(info)
    start = (page-1)*limit
    end = start+limit
    page_student=student[start:end]
    total_student =len(student)
    return{
        "page":page,
        "limit":limit,
        "page_student":page_student,
         "total_student":total_student   
    }
#this is for field validator
class Student(BaseModel):
    id :str=Field(...,examples=["S001"])
    name:str =Field(...,min_length=0,max_length=100)
    age: int
    course:str
    marks:int
    email:EmailStr
    @field_validator('name')
    @classmethod
    def check_name(cls,value):
        if not value.replace(" ","").isalpha:
            raise ValueError("name must contian only letter and spaces")
        return value.title()
    @computed_field
    @property
    def grade(self)->str:
        if self.marks>=90:
            return "a+"
        elif self.marks>=60:
            return "a"
        else:
            return "fail"

    
s =Student(id="S001",
           name="arrrav",
           age=22,
           course="cs",
           marks=97,
           email="kae@gmail.com")
print(s.name)
print(s.id)
print(s.course)    
print(s.grade)

"""
model_dumpp()
"""
data= s.model_dump()
print(data)
print(type(data))



"""
crud operations
"""

    
@app.post("/create",status_code=201)
def create_student(student:Student):
    data =get_data()
    data[student.id] = student.model_dump(exclude={"id","grade"})
    save_data(data)
    return {"message:stuent created sucessfully",student}
#update
class StudentUpdate(BaseModel):
    name: str|None = Field(None,min_length=2, max_length=50)
    age : int|None  = Field(None,gt=0,lt=100)
    course :str|None = Field(None,max_length=50)
    marks: int|None  =Field(None,ge=0,le=100)
    email:EmailStr|None = None     

@app.put("/update/{student_id}")
def update_student(
    student_update:StudentUpdate,
    student_id: str= Path(..., description= "The id of the student",example=["S001"])
):
    data = get_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"student with id {student_id} not found"                )
    existing= data[student_id]
   
    update= student_update.model_dump

    for key,value in update.items():
        existing[key]= value
    student= Student(id =student_id,**existing )
    data[student_id]= student.model_dump(exclude=["id","grade"])
    save_data(data) 
    return {"message:student update successfully"}    

    
