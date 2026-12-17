import pytest
from fastapi.testclient import TestClient
from main import app
import jwt
from datetime import datetime,timedelta,timezone
from main import SECRET_KEY
client = TestClient(app)

def test_no_token():
    response = client.get("/students")
    # 토큰 없으니까 인증 실패.(401)
    assert response.status_code == 401

def test_invalid_token():
    response = client.get("/students",
                          headers = {"Authorization":"Bearer invalid_token"})
                            # HTTP 요청 헤더에 인증 정보를 추가하는 코드.
                            # swagger에서 직접 토큰을 입력했던 걸 코드로 수행
    assert response.status_code == 401


def test_valid_token():
    #1. 로그인 요청
    login_response = client.post("/login",
                                 json={ # http요청 본문에 json 데이터 "전달".
                                     "username":"minsu",
                                     "password":"practice1234"
                                })

    # 로그인 성공 여부 검사
    print(login_response.status_code)
    print(login_response.json())

    assert login_response.status_code == 200

    # jwt만 추출
    token = login_response.json()["access_token"]

    # jwt를 포함한 학생 조회 요청
    response = client.get("/students",
                        # http 요청 헤더에 부가 정보를 담아 전달하는 매개변수.
                        headers={"Authorization": f"Bearer {token}"})

    # 인증 성공 여부 검사
    print(response.status_code)
    print(response.json())

    assert response.status_code == 200


def test_user_permission():
    #일반 회원 로그인
    login_response = client.post("/login",
                                 json={
                                     "username":"minsu",
                                     "password": "practice1234"})

    assert login_response.status_code == 200 
    assert login_response.json()["role"] == "user"

    #jwt 추출
    token = login_response.json()["access_token"]

    #관리자 전용 API 접근
    response = client.post( # main.py에서 알아서 걸러줌.(user or admin)
        "/students",
        headers={"Authorization":f"Bearer {token}"},
        json = {
            "name":"korea",
            "score": 80,
            "department_id": 1
        }
    )

    assert response.status_code == 403 #인증은 됐지만 인가 실패


def test_admin_permission():
    #1. 관리자 로그인
    login_response = client.post("/login",
                                 json={
                                        "username":"admin_practice",
                                        "password":"strings1234"})

    #2. 로그인 성공 및 관리자 권한 확인
    assert login_response.status_code==200 #로그인
    assert login_response.json()["role"] == "admin"

    #3. jwt추출
    token = login_response.json()["access_token"]

    #4. 학생 등록 요청
    response = client.post("/students",
                           headers = {"Authorization": f"Bearer {token}"},
                           json={
                               "name":"choco",
                               "score":80,
                               "department_id":1
                           })

    #5. 학생 등록성공 확인

    assert response.status_code == 201 # 학생 등록


#jwt만료 테스트
def test_expired_token():
    #1. 만료된 jwt 생성
    token = jwt.encode(
        {
            "sub":"13",
            "role":"user",
            "exp":datetime.now(timezone.utc) - timedelta(minutes=10)
        },
        SECRET_KEY,
        algorithm="HS256"
    )

    #만료된 jwt로 학생 조회 요청
    response = client.get("/students",
                          headers = {"Authorization":f"Bearer {token}"})

    assert response.status_code==401
    