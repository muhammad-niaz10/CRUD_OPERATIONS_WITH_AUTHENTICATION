from fastapi import FastAPI,HTTPException,Depends
from passlib.context import CryptContext
import json
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime, timedelta
from jose import jwt, JWTError



app=FastAPI()

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def load_registered_data():
    with open("registered_users.json","r") as f:
        return json.load(f)


def save_registered_data(registered_user):
    with open("registered_users.json","w") as f:
        return json.dump(registered_user,f,indent=4)

def load_users_data():
    with open("user.json","r") as f:
        return json.load(f)


pwd_context = CryptContext(schemes=['bcrypt'],deprecated='auto')


@app.get("/")
def registered_users_data():
    return load_registered_data()



@app.post("/register")
def register_user(email:str,password:str):
    load_users=load_users_data()
    registerd_data = load_registered_data()

    if not any(u["email"] == email for u in load_users):
        raise HTTPException(status_code=400,detail="EMAIL NOT FOUND IN SYSTEM")

    for u in load_users:
        if u["email"] == email:
            hash_pass = pwd_context.hash(password)

            new_registration ={
        "id" : u["id"],
        "user_email":email,
        "password":hash_pass 
        }
    registerd_data.append(new_registration)
    save_registered_data(registerd_data)
    return registerd_data



@app.post("/login")
def login_user(form_data:OAuth2PasswordRequestForm=Depends()):
    registered_users = load_registered_data()

    user=next((u for u in registered_users if u['user_email'] == form_data.username),None)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email")
    
    if not pwd_context.verify(form_data.password,user["password"]):
        raise HTTPException(status_code=401, detail="Invalid password")

    data={
        "sub":user["user_email"],
        "exp":datetime.utcnow() + timedelta(minutes=30)
    }


    token=jwt.encode(data,SECRET_KEY,algorithm=ALGORITHM)
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }

@app.get("/users")
def get_users(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    users = load_users_data()

    user_data = next((u for u in users if u["user_email"] == email), None)

    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")

    return user_data
