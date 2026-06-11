from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, oauth2
from ..database import get_db
from ..config import settings
from groq import Groq

router = APIRouter(prefix="/ai", tags=["AI"])

@router.post("/analyse")
def analyse(request: schemas.AnalyseRequest, db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)):
    app = db.query(models.Application).filter(
        models.Application.id == request.application_id,
        models.Application.owner_id == current_user.id
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    client = Groq(api_key=settings.groq_api_key)
    prompt = f"""You are a recruitment expert. Analyse this resume against the job description.

RESUME:
{request.resume_text}

JOB DESCRIPTION:
{app.jd_text or 'Not provided'}

Respond in this exact format:
FIT_SCORE: (a number from 0 to 100)
STRENGTHS:
- (strength 1)
- (strength 2)
- (strength 3)
GAPS:
- (gap 1)
- (gap 2)
SUMMARY: (2 sentence summary of fit)"""

    message = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    result = message.choices[0].message.content

    try:
        score_line = [l for l in result.split("\n") if l.startswith("FIT_SCORE")][0]
        score = int(score_line.split(":")[1].strip())
    except:
        score = None

    app.ai_fit_score = score
    app.ai_analysis = result
    db.commit()
    return {"fit_score": score, "analysis": result}