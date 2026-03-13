"""AI service for product descriptions (Gemini API or mock)."""
import os
from typing import Optional

from app.schemas import AIDescriptionRequest, AIDescriptionResponse
from app.database import settings


def _mock_generate_description(product_name: str, category: str) -> str:
    """Fallback when no API key or on error."""
    return (
        f"{product_name} is a high-quality offering in the {category or 'General'} category, "
        "designed to meet professional and consumer needs with reliability and value."
    )


def generate_product_description(request: AIDescriptionRequest) -> AIDescriptionResponse:
    """
    Generate a professional two-sentence marketing description using Gemini API.
    Falls back to mock response if API key is missing or request fails.
    """
    product_name = request.product_name or "Product"
    category = request.category or "General"
    prompt = (
        f"Generate a professional two sentence marketing description for a product "
        f"called {product_name} in the {category} category. "
        "Keep it concise and suitable for a B2B catalog."
    )

    api_key = getattr(settings, "GEMINI_API_KEY", None) or os.getenv("GEMINI_API_KEY", "")

    if not api_key:
        return AIDescriptionResponse(description=_mock_generate_description(product_name, category))

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-pro")
        response = model.generate_content(prompt)
        if response and response.text:
            text = response.text.strip()
            if len(text) > 500:
                text = text[:497] + "..."
            return AIDescriptionResponse(description=text)
    except Exception:
        pass

    return AIDescriptionResponse(description=_mock_generate_description(product_name, category))
