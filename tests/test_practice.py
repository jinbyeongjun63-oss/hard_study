from practice import add,multiply,divide,is_valid_score
import pytest
# practice.py 모듈을 찾는다. 2. 해당 모듈 내부에서 add라는 이름을 찾는다. 3.발견하면 현재 파일로 가져온다. 4. 발견 못하면 importerror가 나타난다.
# assert란? 조건이 참인지 검사하는 파이선 명령문.
# def test_add():
#     assert add(2,3)==5

# def test_score_minimum():
#     assert is_valid_score(0) is True

# def test_score_minimum():
#     assert is_valid_score(100) is True

# def test_score_minimum():
#     assert is_valid_score(75) is True

# def test_score_minimum():
#     assert is_valid_score(-1) is False

# def test_score_minimum():
#     assert is_valid_score(101) is False

# def test_multiply():
#     assert multiply(2,3) == 6

# def test_multiply():
#     assert multiply(2,3) == 0

def test_divide():
    assert divide(10,2) == 5

def test_divide_zero():
    with pytest.raises(ValueError):
        divide(10,0)



@pytest.mark.parametrize("score,expected",[
    (0,True),
    (100,True),
    (75,True),
    (-1,False),
    (101,False)
])
def test_score(score,expected):
    assert is_valid_score(score) is expected


@pytest.mark.parametrize("a,b,expected",[
    (2,3,6),
    (4,3,12)
])
def test_multipl_cases(a,b,expected):
    assert multiply(a,b) == expected