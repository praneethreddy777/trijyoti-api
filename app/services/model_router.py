import os
from groq import AsyncGroq
import google.generativeai as genai
from app.core.config import settings

# Initialize Clients
groq_client = AsyncGroq(api_key=settings.GROQ_API_KEY)
genai.configure(api_key=settings.GEMINI_API_KEY)

async def generate_ai_response(prompt: str, task_complexity: str = "low") -> str:
    """
    Dynamic model routing to optimize unit economics.
    - Low complexity (Formatting, grammar, quick facts) -> Groq (Llama 3)
    - High complexity (Mains evaluation, Study Planning) -> Gemini Pro / Claude
    """
    
    if task_complexity == "low":
        # Fast, cheap inference for basic queries
        try:
            chat_completion = await groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama3-8b-8192",
                temperature=0.3,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            print(f"Groq fallback triggered: {e}")
            # Fall through to Gemini if Groq fails
            
    # Complex reasoning pipeline
    try:
        model = genai.GenerativeModel('gemini-1.5-pro-latest')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI Service Error: {str(e)}"