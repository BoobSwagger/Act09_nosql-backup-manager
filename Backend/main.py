import subprocess
import os
import shutil
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# STEP 1: ENABLE CORS
# This allows your Flutter Web app to trigger the download without being blocked by the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permits all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root route to check if server is alive
@app.get("/")
async def root():
    return {"message": "Database Backup Server is Running"}

# STEP 2: THE BACKUP ROUTE
@app.get("/download-student-backup") 
async def backup_student_db():
    # 1. Automatically find the mongodump tool path
    tool = r"C:\Program Files\MongoDB\Tools\100\bin\mongodump.exe"
    if not tool:
        raise HTTPException(
            status_code=500,
            detail="mongodump not found. Ensure MongoDB Database Tools are installed and in your PATH."
        )

    # 2. Define the filename and absolute path
    backup_filename = "student_backup.gz"
    full_path = os.path.join(os.getcwd(), backup_filename)

    # Clean up any existing old backup file before starting
    if os.path.exists(full_path):
        os.remove(full_path)

    try:
        # 3. Build the command
        command = [
            tool,
            "--db", "student",
            f"--archive={full_path}",
            "--gzip"
        ]
        
        # 4. Execute the system command
        subprocess.run(command, check=True)

        # 5. Serve the file to the Flutter app/Browser
        if os.path.exists(full_path):
            return FileResponse(
                path=full_path,
                filename="student_backup.gz",
                media_type="application/gzip"
            )
        else:
            raise HTTPException(status_code=500, detail="Backup file was not created.")

    except subprocess.CalledProcessError as e:
        raise HTTPException(status_code=500, detail=f"Mongodump internal error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")