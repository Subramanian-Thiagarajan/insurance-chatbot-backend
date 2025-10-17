from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI with uv and Python 3.14!"}

@app.get("/hello/{name}")
def read_name(name: str):
    return {"greeting": f"Hello, {name}!"}
