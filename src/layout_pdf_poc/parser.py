from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from layout_pdf_poc.schemas import ParsedDocument

# API load hoti hain
load_dotenv()

# ye ek multimodal llm hain jo chart, table aur text ko understand karta hain
PARSER_MODEL = "gemini-3.5-flash-lite"
# gemini se baat karne ke liye connection banana 
client = genai.Client()


# is promot mein hum LLM ko uska role aur instructions de rhe hain ki kaise kaise break karna hain
PARSING_PROMPT = """
You are a precision Layout-Aware Document Parser.
Analyze the attached PDF visually and structurally, then split it into clean semantic blocks:
1. For narrative paragraphs -> block_type='text', preserve key facts.
2. For tables -> block_type='table', convert the ENTIRE table into a valid Markdown table without losing rows/columns.
3. For charts/graphs -> block_type='chart', extract ALL data points, axis labels, and the key trend in clear text.
Never merge a table or chart with unrelated text. Keep each block atomic.
"""



# ye pdf ko visually dekh kar schemas.py ke clean format mein convert karti hain
def parse_pdf_layout(pdf_path: Path) -> ParsedDocument:
    """Complex PDF ko layout-aware Text, Table, aur Chart blocks mein parse karta hai."""
    # pdf_path.read_bytes(): PDF file ko raw bytes mein padhta hai
    pdf_bytes = pdf_path.read_bytes()

    response = client.models.generate_content(
        model=PARSER_MODEL,
        contents=[
            # mime_type="application/pdf" ka matlab real pdf
            types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
            # uper wala parsing prompt
            PARSING_PROMPT,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ParsedDocument,
            temperature=0.0,  # Zero creativity -> 100% factual extraction
        ),
    )
    # Gemini se aaye JSON text ko Pydantic se check (validate) karta hain 
    # Validate ke baad ek asli Python ParsedDocument object bana kar return kar deta hai.
    return ParsedDocument.model_validate_json(response.text)



