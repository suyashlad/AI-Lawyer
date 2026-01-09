import os
import requests
from dotenv import load_dotenv
import time
import google.generativeai as genai

load_dotenv()

# class AILLM:
#     def __init__(self):
#         self.api_key = os.getenv("AI_TOKEN")
#         if not self.api_key:
#             raise ValueError("AI_TOKEN not found in .env")

#         self.model_name = "mistralai/Mistral-7B-Instruct-v0.3"
#         self.api_url = "https://router.huggingface.co/inference"

#         self.headers = {
#             "Authorization": f"Bearer {self.api_key}",
#             "Content-Type": "application/json"
#         }

#     def generate(self, prompt):
#         payload = {
#             "model": self.model_name,
#             "inputs": prompt,
#             "parameters": {
#                 "max_new_tokens": 256,
#                 "temperature": 0.2
#             }
#         }

#         response = requests.post(self.api_url, headers=self.headers, json=payload)

#         if response.status_code != 200:
#             raise RuntimeError(
#                 f"HF API error {response.status_code}: {response.text}"
#             )

#         data = response.json()

#         # Router API response format
#         if "generated_text" in data:
#             return data["generated_text"].strip()

#         # Fallback if router returns list
#         if isinstance(data, list) and "generated_text" in data[0]:
#             return data[0]["generated_text"].strip()

#         return str(data)


import os
import time
import requests
from dotenv import load_dotenv
import google.generativeai as genai
import json
load_dotenv()

class AILLM:
    def __init__(self):
        self.pricing = {
            "gemini-2.5-flash": {"prompt": 0.35, "completion": 0.70},
            "gemini-2.5-pro": {"prompt": 3.50, "completion": 7.00},
            "gemini-2.5-nano": {"prompt": 0.08, "completion": 0.50},
        }

        self.total_cost = 0.0

        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY missing in .env")

        genai.configure(api_key=self.api_key)

    def _extract_text(self, response):
        try:
            parts = response.candidates[0].content.parts
            return "".join(p.text for p in parts if hasattr(p, "text")).strip()
        except Exception:
            return ""

    def generate(self, prompt, model="gemini-2.5-flash-lite", temperature=0.7, top_p=0.1):
        start = time.time()

        try:
            model_client = genai.GenerativeModel(model)
            response = model_client.generate_content(
                prompt,
                generation_config={
                    "temperature": temperature,
                    "top_p": top_p
                }
            )
        except Exception as e:
            return f"Error: {str(e)}"

        elapsed = time.time() - start

        # Token usage
        usage = getattr(response, "usage_metadata", None)
        prompt_tokens = getattr(usage, "prompt_token_count", 0)
        completion_tokens = getattr(usage, "candidates_token_count", 0)

        # Billing calculation
        model_pricing = self.pricing.get(model, {"prompt": 0, "completion": 0})
        cost = (prompt_tokens / 1e6) * model_pricing["prompt"] + \
               (completion_tokens / 1e6) * model_pricing["completion"]

        self.total_cost += cost

        # Extract text safely
        return self._extract_text(response)

    def generate_json(self,prompt):

        json_prompt = f"""
        You are an API. You must return ONLY valid JSON.
        No explanations. No markdown. No comments. No text outside JSON.

        {prompt}

        Return JSON only:
        """

        raw = self.generate(json_prompt)

        if not raw:
            raise ValueError("Gemini returned empty output when JSON was required.")

        cleaned = raw.strip()

        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        try:
            return json.loads(cleaned)
        except Exception:
            raise ValueError("Model did not return valid JSON. Prompt needs adjustment or content is ambiguous.")
