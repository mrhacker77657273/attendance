from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

try:
    from backend.config.local_storage import get_bucket
except ModuleNotFoundError:
    from config.local_storage import get_bucket

try:
    from backend.routes import auth, students, attendance, recognition, reports
except ModuleNotFoundError:
    from routes import auth, students, attendance, recognition, reports

app = FastAPI(
    title="Face Attendance System API",
    description="Face-recognition based student attendance system",
    version="1.0.0",
)

# Allow the local frontend origins used during development to call the API.
# Restrict these values in production to your actual deployment domain.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(students.router)
app.include_router(attendance.router)
app.include_router(recognition.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "face-attendance-system"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/photos/{photo_name}")
def get_photo(photo_name: str):
    bucket = get_bucket()
    if photo_name not in bucket.blobs:
        raise HTTPException(status_code=404, detail="Photo not found")
    return Response(content=bucket.blobs[photo_name], media_type="image/jpeg")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
