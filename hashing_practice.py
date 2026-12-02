from fastapi import FastAPI , HTTPException
from pydantic import BaseModel,Field,EmailStr  #클라이언트가 보낸 데이터 검증.
#Field는 변수에 추가적인 데이터 검증 조건을 설정할 수 있게 해주는 기능.


#12.01 벡엔드 추가코드
from pydantic import BaseModel
from pwdlib import PasswordHash
from mysql.connector import Error,IntegrityError

password_hash = PasswordHash.recommended()

import mysql.connector
import os

app = FastAPI()


# password = "hello123"

# #솔트 자동 생성 및 비밀번호 해싱
# hash1 = password_hash.hash(password) 
# hash2 = password_hash.hash(password) 

# # print(hash1)
# # print(hash2)
# # print(hash1 == hash2)

# #verify(입력한 비빌번호,저장된 해시값)
# print(password_hash.verify("hello123",hash1))
# print(password_hash.verify("wrong123",hash1))

# hashed = password_hash.hash("hello123")

# password = input("비밀번호를 입력하세요: ")

# if password_hash.verify(password,hashed):
#     print("로그인 성공")
# else:
#     print("로그인 실패")

from pydantic import BaseModel,Field,EmailStr
from pwdlib import PasswordHash
from mysql.connector import Error,IntegrityError
 

class UserCreate(BaseModel):
    username:str = Field(min_length=2,max_length=10)
    passsword:str = Field(min_length=8,max_length=20)
    email: EmailStr = Field(max_length=100)

#객체 생성
password_hash = PasswordHash.recommended()

@app.post("/register",status_code=201)
def register(user:UserCreate):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.excute("select id from users where username = %s or email = %s",(user.username,user.email))
        get_user = cursor.fetchone()

        if get_user is not None:
            raise HTTPException(
                status_code= 409,
                detail="이미 있는 것"
            )

        hashed = password_hash.hash(user.passsword)

        cursor.excute("insert into users(username,password_hash,email values (%s,%s,%s))",(user.username,hashed,user.email))

        conn.commit()

        return {"message":"회원가입 성공"}

    except IntegrityError as e:
        conn.rollback()

        if e.errno==1062:
            raise HTTPException(
                status_code=500,
                detail="데이터 저장 오류"
            )
    except Error:
        conn.rollback()

        raise HTTPException(
            status_code=500,
            detail="데이터베이스 오류"
        )


#12.02 추가된 코드들
import jwt
from datetime import datetime,timedelta,timezone

SECRET_KEY = os.environ["jwt_secret_key"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_TIME = 30

#토큰 생성 함수

def create_access_token(data:dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc)+timedelta(minutes= ACCESS_TOKEN_EXPIRE_TIME)

    to_encode.update({"exp":expire})

    encoded_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

    return encoded_jwt

#인증
def verify_access_token(token:str):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require":["exp","sub"]}
        )

        return payload

    except jwt.ExpiredSignatureError: #구체적 예외 처리
        raise HTTPException(
            status_code= 401,
            detail="토큰이 만료되었습니다"
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="유효하지 않은 토큰입니다."
        )




#로그인

@app.post("/login")
def login(user: UserLogin):
    conn = get_connection()
    cursor = conn.cursor(dictionary= True)

    try:

        cursor.excute("""select id,username,password_hash,role 
                            from users 
                            where username = %s""",(user.username,))

        db_user = cursor.fetchone()

        if db_user is not None:
            raise HTTPException(
                status_code= 401,
                detail= "아이디 또는 비번이 옳지 않습니다."
            )

        if not password_hash.verify(user.password,db_user["password_hash"]):
            raise HTTPException(
                status_code=401,
                detail="아이디 또는 비번이 옳지 않습니다."
            )

        access_token = create_access_token(
            data = {
                "sub": str(db_user["id"]),
                "username": db_user["username"],
                "role":db_user["role"]
            }
        )

        return {"message":"로그인 성공",
                "access_token": access_token,
                "token_type":"bearer", #이후 api요청에서 토큰 전달할 때 사용하는 인증방식.
                "id": db_user["id"],
                "username":db_user["username"],
                "role":db_user["role"]}

    except Error:
        raise HTTPException(
            status_code=500,
            detail="database error"
        )

    finally:
        cursor.close()
        conn.close()

security = HTTPBearer()

@app.get("/verity")
def verify_token(cre)