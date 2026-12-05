import io
import zipfile
from pathlib import Path

from docx import Document
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pypdf import PdfReader

from api.dependencies import get_current_user
from database.db import get_connection

router = APIRouter()

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_TYPES = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".txt": "txt",
}



def validate_file_content(content: bytes, extension: str):
    if extension == ".pdf":
        if b"%PDF-" not in content[:1024]:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid PDF."
            )

    elif extension == ".docx":
        if not zipfile.is_zipfile(io.BytesIO(content)):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid DOCX document."
            )

    elif extension == ".txt":
        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="TXT files must use UTF-8 encoding."
            )
def extract_document_text(content: bytes, extension: str) -> str:
    try:
        if extension == ".pdf":
            reader = PdfReader(io.BytesIO(content))

            if reader.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Password-protected PDFs are not supported."
                )

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif extension == ".docx":
            document = Document(io.BytesIO(content))
            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        else:
            text = content.decode("utf-8-sig")

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read this document. Please check the file."
        )

    text = text.strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in this document."
        )

    return text


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if not filename or extension not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The selected document is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum document size is 10 MB."
        )

    validate_file_content(content, extension)
    extracted_text = extract_document_text(content, extension)

    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO uploaded_documents
                (user_id, filename, file_type, file_size, extracted_text)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, filename, file_type, file_size, created_at
            """,
            (
                current_user["id"],
                filename,
                ALLOWED_TYPES[extension],
                len(content),
                extracted_text,
            )
        )

        document = cur.fetchone()
        conn.commit()

        return {
            "success": True,
            "document_id": document["id"],
            "filename": document["filename"],
            "file_type": document["file_type"],
            "file_size": document["file_size"],
            "created_at": document["created_at"].isoformat(),
            "message": "Document uploaded and processed successfully."
        }

    except Exception:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail="Document could not be saved."
        )

    finally:
        conn.close()
        await file.close()
