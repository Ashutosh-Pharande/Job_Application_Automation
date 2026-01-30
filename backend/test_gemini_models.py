import google.generativeai as genai
from app.config import settings

# Configure API
genai.configure(api_key=settings.GEMINI_API_KEY)

print("🔍 Checking available Gemini models...\n")

try:
    # List all available models
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"✅ {model.name}")
    
    print("\n💡 Use one of the models listed above in gemini_service.py")
    
except Exception as e:
    print(f"❌ Error: {e}")