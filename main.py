import os
import sys
import time
import subprocess
import math

from typing import Union

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


git_dir = os.getenv("GIT_BORED_DIR") or "."
day_length = 86400
grid_height = 7
grid_size = int(math.ceil(365 / grid_height)) * grid_height
grid_width = grid_size // grid_height


def git_log():
    result = subprocess.run(["git", "log", "--since", "1 year ago", "--pretty=format:%at"], capture_output=True, text=True, cwd=git_dir)

    assert(result.returncode == 0)

    return result.stdout.splitlines()


app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    # Unix timestamp started on a Thursday
    offset_to_next_saturday = 3
    start_date = math.ceil(time.time() / day_length / grid_height) * grid_height - grid_size + offset_to_next_saturday

    dates = [int(date) // day_length - start_date for date in git_log()]
    grid_data = [0] * grid_size

    for date in dates:
        grid_data[int(date)] += 1

    max_day = max(grid_data)

    return templates.TemplateResponse(
        request=request, name="index.html",
        context={ "grid_width": grid_width, "grid_height": grid_height, "grid_data": grid_data, "max_day": max_day }
    )


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}