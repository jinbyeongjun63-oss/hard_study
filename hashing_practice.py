from pwdlib import PasswordHash

#권장 해싱 설정을 사용하는 객체 생성
password_hash = PasswordHash.recommended()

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

hashed = password_hash.hash("hello123")

password = input("비밀번호를 입력하세요: ")

if password_hash.verify(password,hashed):
    print("로그인 성공")
else:
    print("로그인 실패")