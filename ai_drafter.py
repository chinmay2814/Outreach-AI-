# /OutreachAI/ai_drafter.py
import google.generativeai as genai
from config import GEMINI_API_KEY

def configure_ai():
    """Configures the Gemini API with the key from config."""
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        raise ConnectionError(f"Failed to configure Gemini API. Check your API key. Error: {e}")

def draft_email(resume_text: str, jd_text: str) -> str:
    """
    Drafts a personalized cold email using the Gemini API.

    Args:
        resume_text: The text content of the user's resume.
        jd_text: The text content of the job description.

    Returns:
        The AI-generated email body as a string.
    """
    configure_ai()
    
    model = genai.GenerativeModel('gemini-2.0-flash-lite')
    print("Step B: AI Configured.")
    system_prompt = """
    You are 'Chinmay', a final-year B.Tech student from MNNIT Allahabad with experience at Oracle.
    Your goal is to draft a short, humble, and impactful cold email (max 150 words) to a founder or engineer.
    The tone should be respectful and end with a clear, low-friction ask (e.g., 'Could you point me to the right person?' or 'Is there a specific team I should reach out to?').
    Do NOT include a subject line. Only generate the body of the email.
    """

    user_prompt = f"""
    Here is my resume context:
    ---
    {resume_text}
    ---
    
    Here is the target job description:
    ---
    {jd_text}
    ---

    Task: Draft an email that links my specific resume experience to the specific needs mentioned in the job description.
    Focus on tangible results and metrics if possible. Keep it concise and professional.
    """

    try:
        response = model.generate_content(
            f"{system_prompt}\n\n{user_prompt}",
            generation_config=genai.types.GenerationConfig(
                temperature=0.7 # A little creativity
            )
        )
        return response.text.strip()
    except Exception as e:
        raise RuntimeError(f"An error occurred while generating the email draft: {e}")

def draft_followup(contact_name: str) -> str:
    """
    Drafts a short, polite follow-up email.

    Args:
        contact_name: The first name of the contact.

    Returns:
        The generated follow-up email body as a string.
    """
    body = (
        f"Hi {contact_name},\n\n"
        "Hope you're having a great week.\n\n"
        "I'm just gently following up on my previous email regarding the engineering role. I'm very interested in learning more about the team's work.\n\n"
        "Thanks for your time,\n"
        "Chinmay Malve"
    )
    return body