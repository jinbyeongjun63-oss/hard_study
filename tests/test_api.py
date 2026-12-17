from fastapi.testclient import TestClient
from pracitce_api import app
import pytest
# testclient 객체 생성.(테스트할 fastapi 애플리케이션 연결)
# API가 반환하는 HTTP 응답을 검사
# fastapi가 httpexception을 http 오류응답으로 변환해주기 때문에 pytest.raises() 사용 x
client = TestClient(app)

# def test_hello():
#     # 반환된 http 응답 객체를 response에 저장.
#     response = client.get("/hello")

#     assert response.status_code ==200
#     # 메서드를 호출하여 json 데이터를 반환.
#     assert response.json() == {"message":"hello"}


# # 유효할 때
# def test_score_valid():
#     response = client.get("/scores/80")

#     assert response.status_code == 200
#     assert response.json() == {"score":80}

# # 유효하지 않을 때
# def test_score_invalid():
#     response = client.get("/scores/101")

#     assert response.status_code == 400
#     assert response.json() == {"detail":"Invalid score"}


@pytest.mark.parametrize("score,expected",[
    (80,200),
    (101,400),
    ("abd",422)
])

def test_scores_case(score,expected):
    response = client.get(f"/score/{score}")
    assert response.status_code == expected