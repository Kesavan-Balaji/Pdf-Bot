import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class GeminiService:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("⚠️ WARNING: GOOGLE_API_KEY not found in environment.")
        
        # Initialize client with a safety check
        self.client = genai.Client(api_key=api_key)
        self.model_id = "gemini-2.5-flash"

    def upload_to_gemini(self, file_path, display_name):
        """Uploads the PDF to Google's File API."""
        file_ref = self.client.files.upload(
            file=file_path, 
            config=dict(display_name=display_name)
        )
        return file_ref

    def summarize_pdf(self, file_ref):
        """Generates a summary strictly limited to the document context."""
        prompt = """
        RESTRICTION: You are a strict document-bound assistant. 
        Your task is to summarize the attached PDF. 
        - DO NOT use any external knowledge. 
        - If the information is not in the document, do not mention it.
        - If asked about something outside the document, state: 'This information is not available in the provided document.'
        - Provide a high-level summary and 5 key insights found ONLY in the text.
        """
        
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=[file_ref, prompt],
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(include_thoughts=True),
                temperature=0.0
            )
        )
        return response.text

    def chat_with_pdf(self, file_uri, user_query):
        """Answers questions ONLY using the provided PDF context via URI."""
        system_instruction = """
        You are an AI assistant that ONLY answers questions based on the provided PDF.
        STRICT RULES:
        1. Base every sentence ONLY on the provided document.
        2. If the user asks something NOT in the document, say: 'I'm sorry, but I can only provide information found within the uploaded document.'
        3. Never use outside training data or hallucinate.
        """
        
        # We rebuild the file reference object from the URI stored in the session
        file_ref = types.Content(
            role="user",
            parts=[types.Part.from_uri(file_uri=file_uri, mime_type="application/pdf")]
        )

        response = self.client.models.generate_content(
            model=self.model_id,
            contents=[file_ref, system_instruction, user_query],
            config=types.GenerateContentConfig(
                temperature=0.0
            )
        )
        return response.text