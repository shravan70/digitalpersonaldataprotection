from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime, timedelta
import uuid

app = FastAPI(title="DPDP Consent API")

# DATA MODELS
class ConsentRequest(BaseModel):
    data_principal: str          # user identifying entity
    data_processor: str          # org/app requesting data access
    purpose: str                 # why data is being used
    data_type: str               # personal data category
    duration_days: int = 30      # default consent validity


class ConsentRecord(ConsentRequest):
    id: str
    status: str = "ACTIVE"
    created_at: datetime
    expires_at: datetime


# In-memory DB 
consent_db: Dict[str, ConsentRecord] = {}

# API ROUTES
@app.post("/consent")
def create_consent(consent: ConsentRequest):
    cid = str(uuid.uuid4())  # generate unique consent ID
    record = ConsentRecord(
        **consent.dict(),
        id=cid,
        created_at=datetime.now(),
        expires_at=datetime.now() + timedelta(days=consent.duration_days)
    )
    consent_db[cid] = record
    return {"message": "Consent Successfully Recorded", "consent_id": cid}


@app.get("/consent/{consent_id}")
def get_consent(consent_id: str):
    record = consent_db.get(consent_id)
    if not record:
        raise HTTPException(status_code=404, detail="Consent Not Found")
    return record


@app.put("/consent/{consent_id}")
def update_consent(consent_id: str, update: ConsentRequest):
    if consent_id not in consent_db:
        raise HTTPException(status_code=404, detail="Consent Not Found")
    
    updated = ConsentRecord(
        id=consent_id,
        created_at=consent_db[consent_id].created_at,
        expires_at=datetime.now() + timedelta(days=update.duration_days)
    )
    consent_db[consent_id] = updated
    return {"message": "Consent Updated", "consent": updated}


@app.delete("/consent/{consent_id}")
def revoke_consent(consent_id: str):
    if consent_id not in consent_db:
        raise HTTPException(status_code=404, detail="Consent Not Found")
    
    consent_db[consent_id].status = "REVOKED"
    return {"message": "Consent Revoked Successfully"}


@app.get("/consents")
def list_all_consents():
    return list(consent_db.values())
