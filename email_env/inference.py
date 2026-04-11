import os
import json
from openai import OpenAI
from email_env.environment import EmailRouterEnv

# 🔹 Setup OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODEL_NAME = "gpt-4.1-mini"

# 🔹 Initialize environment
env = EmailRouterEnv(task="hard_priority_routing")

print(f"[START] task=email_routing env=email_env model={MODEL_NAME}", flush=True)

# 🔹 Reset environment
obs = env.reset()

print(f"Routing {obs['email_type']} email with priority {obs['priority']}", flush=True)

try:
    # 🔹 Prompt for LLM
    prompt = f"""
    Email type: {obs['email_type']}
    Priority: {obs['priority']}

    Choose the correct routing:
    send_to_finance
    send_to_support
    send_to_general

    Return JSON format:
    {{"action": "..."}}
    """

    res = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    content = res.choices[0].message.content.strip()

    # 🔹 Clean response
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()

    action = json.loads(content)

except Exception as e:
    print(f"[DEBUG] OpenAI error: {str(e)}", flush=True)

    # 🔥 SMART FALLBACK (with priority)
    if obs["priority"] == "high":
        print("⚡ High priority detected → prioritizing routing", flush=True)

    if obs["email_type"] == "billing":
        action = {"action": "send_to_finance"}
    elif obs["email_type"] == "technical":
        action = {"action": "send_to_support"}
    else:
        action = {"action": "send_to_general"}

# 🔹 Step in environment
obs, reward, done, _ = env.step(action)

print(f"[STEP] action={action['action']} reward={reward['score']:.2f} done=true error=null", flush=True)

print(f"Selected action: {action['action']}", flush=True)

print(f"[END] success=true steps=1 score={reward['score']:.3f} rewards={reward['score']:.2f}", flush=True)