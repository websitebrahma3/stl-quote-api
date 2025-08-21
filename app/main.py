
from fastapi import FastAPI, Request
from pydantic import BaseModel
import requests
import trimesh
import tempfile

app = FastAPI()

class QuoteRequest(BaseModel):
    file_url: str
    material: str = "resin"
    finish: str = "matte"
    process: str = "sla"

@app.post("/quote")
async def get_quote(data: QuoteRequest):
    try:
        # Download STL file
        response = requests.get(data.file_url)
        if response.status_code != 200:
            return {"error": "Failed to download file"}
        
        with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as temp_file:
            temp_file.write(response.content)
            temp_file_path = temp_file.name

        # Load mesh and calculate volume
        mesh = trimesh.load(temp_file_path)
        volume_cm3 = mesh.volume / 1000  # Convert mm³ to cm³

        # Apply basic pricing (e.g., SLA = ₹22/cm³)
        base_rate = {
            "sla": 22,
            "dlp": 20,
            "fdm": 18
        }.get(data.process.lower(), 22)

        price = round(volume_cm3 * base_rate, 2)

        return {
            "volume_cm3": round(volume_cm3, 2),
            "price_inr": price,
            "material": data.material,
            "finish": data.finish,
            "process": data.process
        }
    except Exception as e:
        return {"error": str(e)}
