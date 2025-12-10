from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from controller.app_controller import AppController
import uvicorn

app = FastAPI(title="SmartApp IoT System")

# Templates & static
templates = Jinja2Templates(directory="web/templates")
app.mount("/static", StaticFiles(directory="web/static"), name="static")

# Controller
controller = AppController()


# MAIN DASHBOARD
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status}
    )


# SPEAKER
@app.post("/toggle_speaker")
async def toggle_speaker(request: Request):
    speaker_status = controller.toggle_speaker()
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status, "updated_device": speaker_status}
    )


@app.post("/set_volume")
async def set_volume(request: Request, volume: int = Form(...)):
    controller.set_speaker_volume(volume)
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status}
    )


# LIGHT
@app.post("/toggle_light")
async def toggle_light(request: Request):
    light_status = controller.toggle_light()
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status, "updated_device": light_status}
    )


@app.post("/set_brightness")
async def set_brightness(request: Request, brightness: int = Form(...)):
    controller.set_light_brightness(brightness)
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status}
    )


# CURTAINS 

@app.post("/toggle_curtains")
async def toggle_curtains(request: Request):
    curtains_status = controller.toggle_curtains()
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status, "updated_device": curtains_status}
    )


@app.post("/set_position")
async def set_position(request: Request, position: int = Form(...)):
    controller.set_curtains_position(position)
    status = controller.get_all_status()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "devices": status}
    )


# RUN
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
