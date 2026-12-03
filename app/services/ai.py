import os
from urllib import response
from dotenv import load_dotenv
from groq import Groq, APIStatusError, APIConnectionError
import time


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT= """
You are a helpful learning assistant.
Explain concepts clearly and simply.
Use examples when useful.
If you are unsure, say that you are.
"""
MODELS = [
    "llama-3.3-70b-versatile",      # principal
    "openai/gpt-oss-120b",      # secours 1
    "openai/gpt-oss-20b",       # secours 2
    "llama-3.1-8b-instant",     # secours 3
]
# Erreurs temporaires : ça vaut la peine de réessayer
RETRY_CODES = (429, 500, 502, 503, 504)

class LLMServiceError(Exception):
    pass

def ask_with_retry(model, messages):
    for attempt in range(3):                          # 3 essais maximum :compteur 0,1,2
        try:
            return client.chat.completions.create(    # succès : on sort avec la réponse
                model=model,
                messages=messages,
                max_tokens=1000,
            )
        except APIStatusError as error:
            if error.status_code in (401, 403):       # clé invalide
                raise                                 # on arrête tout et raise APIStatusError
            if error.status_code not in RETRY_CODES:  # erreur définitive pour ce modèle
                print("  Erreur", error.status_code, "→ inutile de réessayer")
                return None
            wait = 2 * (attempt + 1)                  # 2 s, puis 4 s, puis 6 s
            print("  Erreur", error.status_code, "→ nouvel essai dans", wait, "s")
            time.sleep(wait)
        except APIConnectionError:                    # réseau coupé
            wait = 2 * (attempt + 1)
            print("  Problème de connexion → nouvel essai dans", wait, "s")
            time.sleep(wait)
    return None                                       # 3 échecs

def ask_with_fallback(messages, models=MODELS):
    for model in models:
        print("Attempt with :", model)
        response = ask_with_retry(model, messages)
        if response is not None:
            return response
        print("!", model, "indisponible -> next model")
    raise LLMServiceError("All models failed")
 
def chatsvs(user_message, system_prompt=SYSTEM_PROMPT):
    messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]
    response = ask_with_fallback(messages)

    return {
        "answer": response.choices[0].message.content,
        "model": response.model,
        "tokens_used": response.usage.total_tokens,
    }

def summarise(text: str, max_bullets: int):

    messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional summarisation assistant. "
                    "Summarise the provided text using clear bullet points. "
                    f"Use at most {max_bullets} bullet points. "
                    "Keep the important information. "
                    "Do not add information that is not in the original text. "
                    "Answer in French."
                )
            },
            {
                "role": "user",
                "content": text
            }
        ]
    response = ask_with_fallback(messages) 
    return {"summary": response.choices[0].message.content,
            "model": response.model,
            "tokens_used": response.usage.total_tokens}



def quiz(text: str, num_questions: int):

    messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional quiz generator. "
                    f"Create a quiz on the provided topic with exactly {num_questions} questions with multiple choice options. "
                    "Keep the questions clear and relevant. "
                    "Provide the answers to the questions. "
                    "Do not add information that is not in the original text. "
                    "Answer in French."
                )
            },
            {
                "role": "user",
                "content": text
            }
        ]

    response = ask_with_fallback(messages)
    
    return {
        "quiz": response.choices[0].message.content,
        "model": response.model,
        "tokens_used": response.usage.total_tokens
    }
