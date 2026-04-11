import os
import json
from openai import OpenAI
from email_env.environment import EmailRouterEnv

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

env = EmailRouterEnv()

print("[START]")

obs = env.reset()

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
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    content = res.choices[0].message.content.strip()

    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()

    action = json.loads(content)

except:
    # fallback
    if obs["email_type"] == "billing":
        action = {"action": "send_to_finance"}
    elif obs["email_type"] == "technical":
        action = {"action": "send_to_support"}
    else:
        action = {"action": "send_to_general"}

obs, reward, done, _ = env.step(action)

print(f"[STEP] action={action['action']} reward={reward['score']}")
print("[END]")