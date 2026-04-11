# Email Router AI Environment

## Problem
Customer emails are not routed efficiently → delays + wrong handling.

## Solution
AI-powered email routing using OpenEnv environment + LLM agent.

## How it works
- Environment simulates email routing
- Agent (OpenAI) decides action
- System evaluates correctness via reward

## Tech Stack
- FastAPI
- OpenEnv
- OpenAI API
- Docker
- Hugging Face Spaces

## Architecture
Environment ↔ Agent ↔ API

## Demo
(HF link)

## Features
- Real-time routing simulation
- Robust fallback (no API failure crash)
- Deployable API system