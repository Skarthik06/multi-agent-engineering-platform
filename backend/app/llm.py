import os
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from .callbacks.token_cb import TokenCallbackHandler

def get_chat_model(model_name: str = None, agent_name: str = "unknown", execution_id: int = None) -> Optional[BaseChatModel]:
    """
    Returns a configured Chat Model based on available API keys.
    Prioritizes OpenAI, then Gemini.
    Attaches TokenCallbackHandler for observability.
    """
    openai_key = os.getenv("OPENAI_API_KEY")
    google_key = os.getenv("GOOGLE_API_KEY")
    
    callbacks = [TokenCallbackHandler(agent_name, execution_id)] if execution_id else []

    if openai_key:
        return ChatOpenAI(
            model=model_name or "gpt-4o-mini",
            api_key=openai_key,
            temperature=0,
            callbacks=callbacks
        )
    elif google_key:
        # Map generic names to Gemini equivalents if needed
        # But 'model_name' might be 'gpt-4o-mini' from default calls.
        # We should map it to 'gemini-2.0-flash-exp' (or similar) if switching provider.
        gemini_model = "gemini-2.5-flash"
        if model_name and "gpt-4" in model_name:
             gemini_model = "gemini-2.5-pro" # upgrades for complexity
        
        return ChatGoogleGenerativeAI(
            model=gemini_model,
            google_api_key=google_key,
            temperature=0,
            callbacks=callbacks
        )
    
    return None
