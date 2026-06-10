from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from openai import OpenAI
import uvicorn
import base64
from io import BytesIO
from PIL import Image

import logging
import os
from dotenv import load_dotenv

load_dotenv() # To ładuje zmienne z pliku .env


app = FastAPI(title="3D Print Diagnoser API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "3D Print Diagnoser API is running!"}

@app.post("/diagnose")
async def diagnose_print_endpoint(file: UploadFile = File(...)):
    try:
        print("here1")
        contents = await file.read()
        
        image = Image.open(BytesIO(contents))
        
        resized_image = image.resize((512, 512), Image.Resampling.LANCZOS)
        
        buffered = BytesIO()
        resized_image.save(buffered, format="PNG")
        print("here2")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        endpoint = "https://3dprinterapp.openai.azure.com/openai/v1/"
        deployment_name = "gpt-4.1-2025-04-14.ft-2e73a004a364460bb3ccb06a019380f4-photosm"
        api_key = os.getenv("AZURE_AI_KEY")
        print("here3")
        client = OpenAI(
            base_url=endpoint,
            api_key=api_key
        )
        completion = client.chat.completions.create(
        model=deployment_name,
        messages= [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{img_str}"
                        }
                    }
                ]
            }
        ],
        temperature=0.7)
        print("here4")
        return JSONResponse(content=completion.model_dump())
    
    except Exception as e:
        logging.error(f"❌ Błąd przetwarzania obrazu: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)