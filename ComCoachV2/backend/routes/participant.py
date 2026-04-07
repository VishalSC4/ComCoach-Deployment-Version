from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import os
import uuid
from io import BytesIO

from backend.database import get_db
from backend.models import Participant, Test
from backend.schemas import ParticipantResponse
from backend.services.audio_processing import convert_audio_to_wav, validate_audio_file
from backend.services.speech_to_text import transcribe_audio
from backend.services.ai_evaluation import evaluate_communication, validate_transcript_quality
from backend.services.audio_analyzer import analyze_audio_quality
from backend.config import get_settings
from backend.utils.s3_service import upload_file

# ✅ Router MUST be defined first
router = APIRouter(prefix="/participant", tags=["Participant"])

settings = get_settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


# ---------------- GET TEST ----------------
@router.get("/test/{test_code}")
def get_test_for_participant(test_code: str, db: Session = Depends(get_db)):
    test = db.query(Test).filter(Test.test_code == test_code).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")

    return {
        "test_id": test.id,
        "test_title": test.test_title,
        "training_name": test.training_name,
        "scenario": test.scenario,
        "difficulty_level": test.difficulty_level
    }


# ---------------- START TEST ----------------
@router.post("/start")
def start_test(
    test_code: str = Form(...),
    name: str = Form(...),
    email: str = Form(None),
    db: Session = Depends(get_db)
):
    test = db.query(Test).filter(Test.test_code == test_code).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")

    participant = Participant(
        name=name,
        email=email,
        test_id=test.id
    )
    db.add(participant)
    db.commit()
    db.refresh(participant)

    return {
        "participant_id": participant.id,
        "message": "Registration successful"
    }


# ---------------- SUBMIT AUDIO ----------------
@router.post("/submit-audio/{participant_id}")
async def submit_audio(
    participant_id: int,
    audio_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    participant = db.query(Participant).filter(
        Participant.id == participant_id
    ).first()
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")

    test = db.query(Test).filter(Test.id == participant.test_id).first()

    try:
        # ✅ VALIDATE FILE
        if not audio_file or not audio_file.filename:
            raise HTTPException(status_code=400, detail="Invalid file upload")

        # ✅ READ FILE ONCE
        file_bytes = await audio_file.read()

        if not file_bytes:
            raise HTTPException(status_code=400, detail="Empty file")

        # ✅ CREATE STREAM FOR S3
        file_stream = BytesIO(file_bytes)

        # ✅ STEP 1 — Upload to S3
        file_url = upload_file(file_stream, audio_file.filename)

        if not file_url:
            raise HTTPException(status_code=500, detail="Failed to upload file to S3")

        # ✅ STEP 2 — Save locally for processing
        file_extension = audio_file.filename.split('.')[-1].lower() if '.' in audio_file.filename else 'wav'
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        audio_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

        with open(audio_path, "wb") as f:
            f.write(file_bytes)

        participant.status = "completed"
        db.commit()

        # ✅ STEP 3 — Convert to WAV
        wav_path = audio_path.replace(f".{file_extension}", ".wav")
        if file_extension != "wav":
            try:
                convert_audio_to_wav(audio_path, wav_path)
                os.remove(audio_path)
                audio_path = wav_path
            except Exception as e:
                print(f"Audio conversion warning: {e}")
                wav_path = audio_path

        # ✅ VALIDATE AUDIO
        if not validate_audio_file(audio_path):
            raise HTTPException(status_code=400, detail="Invalid audio file")

        # ✅ STEP 4 — Audio Analysis
        print(f"🎙️ Analyzing audio: {audio_path}")
        audio_metrics = analyze_audio_quality(audio_path)

        # ✅ STEP 5 — Speech to Text
        print("📝 Transcribing audio...")
        transcript = transcribe_audio(audio_path)

        # ✅ STEP 6 — Validate transcript
        is_valid, error_msg = validate_transcript_quality(transcript)

        if not is_valid:
            scores = {skill: 0 for skill in test.rubric.keys()}
            total_score = 0.0
            strengths = "No valid speech detected in the audio."
            improvements = (
                f"{error_msg}\n\n"
                f"🎙️ Audio Analysis: "
                f"Duration {audio_metrics['duration_seconds']:.1f}s | "
                f"Active speech {audio_metrics['speech_ratio_percent']:.0f}%\n"
                f"{audio_metrics['feedback']}"
            )
        elif audio_metrics and audio_metrics.get('speech_ratio_percent', 0) < 5:
            scores = {skill: 0 for skill in test.rubric.keys()}
            total_score = 0.0
            strengths = "No speech detected."
            improvements = (
                f"Only {audio_metrics['speech_ratio_percent']:.1f}% speech detected. Record again."
            )
        else:
            print("🤖 Evaluating with AI...")
            scores, total_score, strengths, improvements = evaluate_communication(
                transcript=transcript,
                scenario=test.scenario,
                rubric=test.rubric,
                rubric_descriptions=test.rubric_descriptions,
                difficulty_level=test.difficulty_level,
                audio_metrics=audio_metrics
            )

        # ✅ STEP 7 — Save results
        participant.audio_path = file_url
        participant.transcript = transcript
        participant.scores = scores
        participant.total_score = total_score
        participant.strengths = strengths
        participant.improvements = improvements
        participant.retake_allowed = False

        db.commit()
        db.refresh(participant)

        # ✅ STEP 8 — Return response
        return {
            "participant_id": participant.id,
            "transcript": transcript,
            "scores": scores,
            "total_score": round(total_score, 2),
            "strengths": strengths,
            "improvements": improvements,
            "audio_url": file_url
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Processing failed: {str(e)}"
        )