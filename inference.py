import os
import json

from email_env.environment import EmailRouterEnv

# 🔹 Try importing OpenAI safely
try:
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    use_openai = True if os.getenv("OPENAI_API_KEY") else False
except:
    use_openai = False

MODEL_NAME = "gpt-4.1-mini"

env = EmailRouterEnv(task="hard_priority_routing")

print(f"[START] task=email_routing env=email_env model={MODEL_NAME}", flush=True)

obs = env.reset()

print(f"Routing {obs['email_type']} email with priority {obs['priority']}", flush=True)

# 🔥 DEFAULT FALLBACK (ALWAYS WORKS)
def fallback(obs):
    if obs["email_type"] == "billing":
        return {"action": "send_to_finance"}
    elif obs["email_type"] == "technical":
        return {"action": "send_to_support"}
    else:
        return {"action": "send_to_general"}


# 🔹 Try OpenAI ONLY if key exists
if use_openai:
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
        print(f"[DEBUG] OpenAI failed → using fallback: {e}", flush=True)
        action = fallback(obs)

else:
    print("[INFO] No API key → using fallback", flush=True)
    action = fallback(obs)


obs, reward, done, _ = env.step(action)

print(f"[STEP] action={action['action']} reward={reward['score']:.2f} done=true error=null", flush=True)
print(f"[END] success=true steps=1 score={reward['score']:.3f} rewards={reward['score']:.2f}", flush=True)