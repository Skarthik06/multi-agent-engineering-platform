
import os
import sys
# Add parent dir to path to allow imports if needed, though here we use installed packages
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# We need to install langchain-openai and langchain-google-genai in the environment
# They are in requirements.txt

try:
    from langchain_openai import ChatOpenAI
except ImportError:
    ChatOpenAI = None

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
    ChatGoogleGenerativeAI = None

from langchain_core.messages import HumanMessage

def validate():
    print("Validating Environment for Live Agents...", flush=True)
    
    openai_key = os.getenv("OPENAI_API_KEY")
    google_key = os.getenv("GOOGLE_API_KEY")
    
    # Check for empty strings
    if openai_key == "": openai_key = None
    if google_key == "": google_key = None
    
    if not openai_key and not google_key:
        print("ERROR: No API keys found. System is in MOCK MODE.", flush=True)
        print("Action Required: Set GOOGLE_API_KEY or OPENAI_API_KEY in .env", flush=True)
        return False
        
    if google_key:
        print("Found GOOGLE_API_KEY. Testing connectivity...", flush=True)
        if not ChatGoogleGenerativeAI:
             print("ERROR: langchain_google_genai not installed.", flush=True)
             return False
        import google.generativeai as genai
        genai.configure(api_key=google_key)
        
        print("Listing available Gemini models...", flush=True)
        try:
            available_models = []
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    available_models.append(m.name)
            
            print(f"Found {len(available_models)} models supported for generateContent:", flush=True)
            for m in available_models:
                print(f" - {m}", flush=True)
                
            if not available_models:
                print("ERROR: No models found with 'generateContent' capability. Check API key permissions/region.", flush=True)
                return False
                
            # Try the first available model
            model_to_use = available_models[0]
            # prefer gemini-1.5-flash if available
            for m in available_models:
                if "gemini-1.5-flash" in m:
                    model_to_use = m
                    break
            
            print(f"Testing connectivity with '{model_to_use}'...", flush=True)
            # Langchain expects model name without "models/" prefix sometimes? 
            # Actually ChatGoogleGenerativeAI handles it. 
            # But let's strip "models/" if present just in case implementation differs.
            model_name = model_to_use
            if model_name.startswith("models/"):
                 model_name = model_name.replace("models/", "")

            llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=google_key)
            llm.invoke([HumanMessage(content="Hello")])
            print(f"SUCCESS: Gemini API is accessible using model '{model_name}'.", flush=True)
            return True
            
        except Exception as e:
            print(f"ERROR: Gemini API probe failed: {e}", flush=True)
            return False

    if openai_key:
        print("Found OPENAI_API_KEY. Testing connectivity...", flush=True)
        if not ChatOpenAI:
             print("ERROR: langchain_openai not installed.", flush=True)
             return False
        try:
            llm = ChatOpenAI(model="gpt-4o-mini", api_key=openai_key)
            llm.invoke([HumanMessage(content="Hello")])
            print("SUCCESS: OpenAI API is accessible.", flush=True)
            return True
        except Exception as e:
            print(f"ERROR: OpenAI API probe failed: {e}", flush=True)
            return False
            
    return False

if __name__ == "__main__":
    if not validate():
        sys.exit(1)
