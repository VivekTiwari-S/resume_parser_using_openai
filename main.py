from fastapi import FastAPI, UploadFile, File, HTTPException
from openai import OpenAI
from pypdf import PdfReader
from docx import Document
import io
import os
import json
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

app = FastAPI()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_text(file_content, filename):
    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_content))
        return "\n".join([page.extract_text() for page in reader.pages])
    elif filename.endswith(".docx"):
        doc = Document(io.BytesIO(file_content))
        return "\n".join([p.text for p in doc.paragraphs])
    else:
        raise ValueError("Unsupported format")

# @app.post("/parse-resume")
# async def parse_resume(file: UploadFile = File(...)):
#     try:
#         content = await file.read()
#         text = extract_text(content, file.filename)
        
#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[
#                 {"role": "system", "content": "Extract resume details into JSON."},
#                 {"role": "user", "content": text}
#             ],
#             response_format={
#                 "type": "json_schema", 
#                 "json_schema": {
#                     "name": "resume",
#                     "strict": True,
#                     "schema": {
#                         "type": "object",
#                         "properties": {
#                             "full_name": {"type": "string"},
#                             "skills": {"type": "array", "items": {"type": "string"}},
#                             "summary": {"type": "string"}
#                         },
#                         "required": ["full_name", "skills", "summary"],
#                         "additionalProperties": False
#                     }
#                 }
#             }
#         )
#         return json.loads(response.choices[0].message.content)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

@app.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    try:
        content = await file.read()
        text = extract_text(content, file.filename)
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Extract complete resume data into a structured JSON. Accuracy is critical. Use 'N/A' for missing fields."},
                {"role": "user", "content": text}
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "full_user_profile",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "full_name": {"type": "string"},
                            "contact_info": {
                                "type": "object",
                                "properties": {
                                    "email": {"type": "string"},
                                    "phone": {"type": "string"},
                                    "linkedin": {"type": "string"}
                                },
                                "required": ["email", "phone", "linkedin"],
                                "additionalProperties": False
                            },
                            "location": {"type": "string"},
                            "summary": {"type": "string"},
                            "skills": {"type": "array", "items": {"type": "string"}},
                            "experience": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "job_title": {"type": "string"},
                                        "company": {"type": "string"},
                                        "duration": {"type": "string"},
                                        "responsibilities": {"type": "array", "items": {"type": "string"}}
                                    },
                                    "required": ["job_title", "company", "duration", "responsibilities"],
                                    "additionalProperties": False
                                }
                            },
                            "projects": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "name": {"type": "string"},
                                        "description": {"type": "string"},
                                        "tech_used": {"type": "array", "items": {"type": "string"}}
                                    },
                                    "required": ["name", "description", "tech_used"],
                                    "additionalProperties": False
                                }
                            },
                            "education": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "degree": {"type": "string"},
                                        "institution": {"type": "string"},
                                        "year": {"type": "string"}
                                    },
                                    "required": ["degree", "institution", "year"],
                                    "additionalProperties": False
                                }
                            },
                            "certifications_and_publications": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "issuer": {"type": "string"}
                                    },
                                    "required": ["title", "issuer"],
                                    "additionalProperties": False
                                }
                            }
                        },
                        "required": [
                            "full_name", "contact_info", "location", "summary", 
                            "skills", "experience", "projects", "education", 
                            "certifications_and_publications"
                        ],
                        "additionalProperties": False
                    }
                }
            }
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)