import requests
import os

API_KEY = "sk_6603993b1d071563dd72b17e6054bce1a42b810d7b075b8b"
VOICE_ID = "goT3UYdM9bhm0n2lmKQx"  # هتجيبه من GET /voices

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"

headers = {
    "xi-api-key": API_KEY,
    "Content-Type": "application/json"
}

payload = {
    "text": "Good morning, sir.",
    "voice_settings": {
        "stability": 0.45,
        "similarity_boost": 0.85
    }
}

response = requests.post(url, json=payload, headers=headers)

with open("jarvis_test.mp3", "wb") as f:
    f.write(response.content)

print("Audio generated: jarvis_test.mp3")
