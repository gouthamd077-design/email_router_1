from fastapi import FastAPI
from email_env.environment import EmailRouterEnv

app = FastAPI()

env = EmailRouterEnv()


@app.get("/")
def root():
    return {"status": "running"}


@app.post("/reset")
def reset():
    return env.reset()


@app.post("/step")
def step(action: dict):
    obs, reward, done, info = env.step(action)
    return {
        "observation": obs,
        "reward": reward,
        "done": done,
        "info": info
    }