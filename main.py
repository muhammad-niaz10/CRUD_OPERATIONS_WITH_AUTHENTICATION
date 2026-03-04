from fastapi import FastAPI,HTTPException
import json
from pydantic import BaseModel,validator,Field,EmailStr


app = FastAPI()
import re



class adding_user(BaseModel):
    name:str=Field(min_length=4,max_length=20)
    father_name:str=Field(min_length=4,max_length=20)
    phone:str
    email:EmailStr
    age:int=Field(gt=17)
    review:str

    @validator("phone")
    def phone_number(cls,value):
        if not re.fullmatch(r"^03\d{9}$",value):
            raise ValueError("must be a valid pakistani number starts with 03 and must contain 11 digits")
        return value

    @validator("name")
    def user_name(cls,value):
        if not re.fullmatch(r"[A-Za-z ]+",value):
            raise ValueError("must contain only charcaters")
        return value

    @validator("father_name")
    def user_father_name(cls,value):
        if not re.fullmatch(r"[A-Za-z ]+",value):
            raise ValueError("must contain only charcaters")
        return value





from typing import Optional

class updating_user(BaseModel):
    name: Optional[str] = Field(None, min_length=4, max_length=20, example=None)
    father_name: Optional[str] = Field(None, min_length=4, max_length=20, example=None)
    phone: Optional[str] = Field(None, example=None)
    email: Optional[EmailStr] = Field(None, example=None)
    age: Optional[int] = Field(None, gt=17, example=None)
    review: Optional[str] = Field(None, example=None)

    @validator("name")
    def name_must_be_letters(cls,value):
        if not re.fullmatch(r"[A-Za-z ]+",value):
            raise ValueError("name must be characters")
        return value

    @validator("father_name")
    def user_father_name(cls,value):
        if not re.fullmatch(r"[A-Za-z ]+",value):
            raise ValueError("must contain only charcaters")
        return value
    
    @validator("phone")
    def name_must_be_letters(cls,value):
        if not re.fullmatch(r"^03\d{9}$",value):
            raise ValueError("must be a valid pakistani number starts with 03 and must contain 11 digits")
        return value







def load_data():
    with open("user.json","r") as f:
        return json.load(f)


def save_data(user):
    with open("user.json","w") as f:
        return json.dump(user,f)







@app.get("/")
def home():
    return load_data()




@app.get("/get_user/{id}")
def get_user(id:int):
    user = load_data()
    for i in user:
        if i["id"] == id:
            
            count_upper_case=0
            count_special_characters=0
            for r in i["review"]:
                if r.isupper():
                    count_upper_case+=1
                elif not r.isalnum()  and r != " ":
                    count_special_characters+=1
                
            return (i)
    
    raise HTTPException(status_code=404, detail="User not found")
    




@app.get("/filter_users")
def filter_users(age:int=18):
    data = load_data()

    if age is not None and age <= 0:
        raise HTTPException(status_code=400,detail="agr must be a valid number")

    filtered_data=data

    if age is not None:
        filtered_age=[i for i in filtered_data if i["age"] == age]
    
        if not filtered_age:
            raise HTTPException(status_code=400,detail="no user found")

        return filtered_age



@app.get("/filter_users_minwords")
def filter_users_minwords(minwords:int=4):
    data = load_data()
    if not data:
         raise HTTPException(status_code=400,detail="data not found")
    if minwords <=0:
         raise HTTPException(status_code=400,detail="minwords must be +")
    filtered_data=[i for i in data if len(i["review"].split()) >= minwords]
    if filtered_data:
        return filtered_data
    else:
         raise HTTPException(status_code=400,detail="not found")
















@app.get("/sorting_users")
def sorting_users(sort_by:str="id",order:str="asc"):
    data=load_data()
    if not data:
        raise HTTPException(status_code=400,detail="data not found")
    keys=data[0].keys()
    if sort_by not in keys:
        raise HTTPException(status_code=400,detail="key not found")
    if order not in ["asc","desc"]:
        raise HTTPException(status_code=400, detail="Order must be asc or desc")
    if order == "asc":
        filtered_data=sorted(data,key=lambda x : x[sort_by])
        return filtered_data
    if order == "desc":
        filtered_data = sorted(data,key=lambda x : x[sort_by], reverse=True)
        return filtered_data



@app.get("/pagination_user")
def pagination_user(limit:int=3,offset:int=0):
    data=load_data()
    if not data:
        raise HTTPException(status_code=400,detail="data not found")
    if limit <= 0:
        raise HTTPException(status_code=400,detail="limit will be greater than 0")
    if offset < 0:
        raise HTTPException(status_code=400,detail="offset must be 0 or greater than 0")
    if offset > len(data):
        return {}
    paginated_data = data[offset:offset+limit]
    return {
        "total_users":len(data),
        "returned_users":len(paginated_data),
        "limit":limit,
        "offset":offset,
        "users":paginated_data
    }





@app.get("/users")
def users(sort_by:str="id",order:str="asc",limit:int=3,offset:int=0):
    data = load_data()
    if not data:
        raise HTTPException(status_code=400,detail="data not found")
    
    keys=data[0].keys()
    if sort_by not in keys:
        raise HTTPException(status_code=400,detail="key not founnd")

    if order not in ["asc","desc"]:
        raise HTTPException(status_code=400,detail="order must be asc or desc")

    if order == 'asc':
        sorted_data = sorted(data,key=lambda x : x[sort_by])

    
    if order == 'desc':
        sorted_data = sorted(data,key=lambda x : x[sort_by],reverse=True)
        

    if limit  <= 0:
        raise HTTPException(status_code=400,detail="limit must be +")
    
    if offset < 0:
        raise HTTPException(status_code=400,detail="offset must be +")
    
    if offset > len(data):
        return []
    

    paginated_data = sorted_data[offset:offset+limit]

    return{
        "total_users":len(data),
        "return_users":len(paginated_data),
        "offset":offset,
        "limti":limit,
        "users":paginated_data
    }

















@app.get("/analyze_review/{id}")
def analyze_review(id:int):
    users = load_data()
    count_upper=0
    count_special=0
    length_of_text=0
    for u in users:
        if u["id"] == id:
            length_of_text=len("".join(u["review"].split()))
            for r in u["review"]:
                if r.isupper():
                    count_upper +=1
                elif not r.isalnum() and r != " ":
                    count_special+=1
            users_text_analyzer={

                "id":id,
                "text":u["review"],
                "upper case":count_upper,
                "special characters":count_special,
                "length of text":length_of_text
        }
            u["analyzer"] = users_text_analyzer
            save_data(users)
            
            if (d["id"]!=id for d in data):
                data.append(users_text_analyzer)
                with open("analyze.json","w") as f:
                    json.dump(data,f)

            return users_text_analyzer

    raise HTTPException(status_code=404, detail="User not found")

    















@app.post("/add_user")
def add_user(newuser:adding_user):
    user=load_data()
    new_user={
        "id":max([i["id"] for i in user],default=0)+1,
        **newuser.dict()
    }
    user.append(new_user)
    save_data(user)

    return load_data()


@app.delete("/delete_user/{id}")
def delete_user(id:int):
    user = load_data()
    for i in user:
        if i["id"] == id:
            user.remove(i)
            save_data(user)
            
            return (f"the user with id : {i["id"]} has been deleted {i}")

    return (f"user with id : {id} not found here are the total users {load_data()}")



@app.put("/update_user/{id}")
def update_user(id:int,user_model:updating_user):
    user = load_data()

    
    for i in user:
        if i["id"] == id:
            
            if user_model is None:
                return {"message": "No update data provided"}
                
            updated_user=user_model.dict(exclude_unset=True)

            i.update(updated_user)
            save_data(user)
            return load_data()  
    
    return (f"user with id : {id} not found")





def convert_old_structure():
    users = load_data()
    for u in users:
        if  "review" in u:
            u["review"] = [u["review"]]
        if "analyzer" in u:
            u["analyzer"] = [u["analyzer"]]
            del u["analyzer"]
        else:
            u["analyzer"] = []
    save_data(users)



@app.post("/add_new_review")
def add_new_review(id:int,review:str):
    users=load_data()
    for u in users:
        if u["id"] == id:
            u["review"].append(review)
    save_data(users)        
    return load_data()


@app.post("/review_analyzer/{id}")
def review_analyzer(id:int):
    users = load_data()
    count_special_characters=0
    count_upper_case=0
    for u in users:
        if u["id"] == id:
             if "analyzer" not in u:
                u["analyzer"] =[]
            
             for review in u["review"]:
                already_analyzed = any(d["text"] == review for d in u["analyzer"])
                if already_analyzed:
                    continue
                total_length=len("".join(review.split()))
                for r in review:

                
                    if not r.isalnum() and r != " ":
                        count_special_characters+=1
                    if r.isupper():
                        count_upper_case+=1
                
                    analyzing_data = {
                    "analyzer_id": len(u["analyzer"]) + 1,
                    "text": review,
                    "upper_case": count_upper_case,
                    "special_characters": count_special_characters,
                    "length_of_text": total_length
                }
                
                if r != analyzing_data["text"]:

                    u["analyzer"].append(analyzing_data)
        
        
    save_data(users)
    return load_data()
            


@app.get("/user/{id}/analyze")
def analyze(id:int,minwords:int=4,sort_by:str="analyzer_id",order:str="asc",limit:int=3,offset:int=0):
    users = load_data()
    for u in users:
        if u["id"] == id:
            if "analyzer" in u:
                analyze_data = u["analyzer"]


    if minwords <= 0:
        raise HTTPException(status_code=400,detail="minwords must be > 0")
    filtered_data=[i for i in analyze_data if len(i["text"].split()) >= minwords]
    
    if not filtered_data:
        raise HTTPException(status_code=400,detail="no analyze data found")



    if order == "asc":
        sorted_data=sorted(filtered_data,key=lambda x:x[sort_by])
        
                
    
    if order == "desc":
        sorted_data=sorted(filtered_data,key=lambda x:x[sort_by],reverse=True)
        

    paginated_data = filtered_data[offset:offset+limit]

    return {
        "total reviews":len(analyze_data),
        "returned reviews":len(paginated_data),
        "offset":offset,
        "limit":limit,
        "reviews":paginated_data
    }