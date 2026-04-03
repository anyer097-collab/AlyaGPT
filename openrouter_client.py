import requests
import json
import os

class OpenRouterClient:
    def __init__(self, api_keys_file):
        self.api_keys = self._load_keys(api_keys_file)
        self.current_key_index = 0
        self.model = "nvidia/nemotron-3-super-120b-a12b:free"
        self.site_url = "https://github.com/anyer/AlyaGPT"
        self.site_name = "AlyaGPT"

    def _load_keys(self, file_path):
        keys = []
        if not os.path.exists(file_path):
            return []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if "sk-or-v1-" in line:
                    # Extract key from line like "1. sk-or-v1-..."
                    parts = line.split("sk-or-v1-")
                    if len(parts) > 1:
                        keys.append("sk-or-v1-" + parts[1].strip())
        return keys

    def _get_current_key(self):
        if not self.api_keys:
            return None
        return self.api_keys[self.current_key_index]

    def _switch_key(self):
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)

    def send_message(self, system_prompt, history, user_message):
        messages = [{"role": "system", "content": system_prompt}]
        for role, content in history:
            messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_message})

        for _ in range(len(self.api_keys)):
            api_key = self._get_current_key()
            if not api_key:
                return "Error: No hay llaves de API disponibles."

            try:
                response = requests.post(
                    url="https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "HTTP-Referer": self.site_url,
                        "X-Title": self.site_name,
                    },
                    data=json.dumps({
                        "model": self.model,
                        "messages": messages,
                    }),
                    timeout=15
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                elif response.status_code == 429: # Rate limit
                    self._switch_key()
                    continue
                else:
                    self._switch_key()
                    continue
            except Exception as e:
                self._switch_key()
                continue
        
        return "Lo siento, todas mis llaves están agotadas o hubo un error de conexión. Por favor, intenta más tarde."
