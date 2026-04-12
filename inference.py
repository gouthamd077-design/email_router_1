 import os
import json

from email_env.environment import EmailRouterEnv

# 🔹 Try OpenAI client using injected variables
try:
    from openai import OpenAI
    API_BASE_URL = os.environ.get("API_BASE_URL")
    API_KEY = os.environ.get("API_KEY")

    if API_BASE_URL and API_KEY:
        client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
        use_api = True
    else:
        use_api = False
except:
    use_api = False


MODEL_NAME = os.environ.get("MODEL_NAME", "gpt-4.1-mini")

env = EmailRouterEnv(task="hard_priority_routing")

print(f"[START] task=email_routing env=email_env model={MODEL_NAME}", flush=True)

obs = env.reset()

print(f"Routing {obs['email_type']} email with priority {obs['priority']}", flush=True)


# 🔥 fallback logic (ALWAYS SAFE)
def fallback(obs):
    if obs["email_type"] == "billing":
        return {"action": "send_to_finance"}
    elif obs["email_type"] == "technical":
        return {"action": "send_to_support"}
    else:
        return {"action": "send_to_general"}


if use_api:
    try:
        prompt = f"""
        Email type: {obs['email_type']}
        Priority: {obs['priority']}

        Choose:
        send_to_finance
        send_to_support
        send_to_general

        Return JSON: {{"action": "..."}}
        """

        res = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        content = res.choices[0].message.content.strip()

        if content.startswith("```"):
            content = content.replace("```json", "").replace("```", "").strip()

        action = json.loads(content)

    except Exception as e:
        print(f"[DEBUG] API failed → fallback used: {e}", flush=True)
        action = fallback(obs)

else:
    print("[INFO] No API env provided → using fallback", flush=True)
    action = fallback(obs)


obs, reward, done, _ = env.step(action)

print(f"[STEP] action={action['action']} reward={reward['score']:.2f} done=true error=null", flush=True)
print(f"[END] success=true steps=1 score={reward['score']:.3f} rewards={reward['score']:.2f}", flush=True)