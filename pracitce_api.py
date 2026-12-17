from fastapi import FastAPI,HTTPException

app = FastAPI()

@app.get("/hello")
def hello():
    return {"message": "hello"}

@app.get("/score/{score}")
def check_score(score:int):
    if not 0 <= score <= 100:
        raise HTTPException(
            status_code=400,
            detail="invalid score"
        )
    return {"score": score}