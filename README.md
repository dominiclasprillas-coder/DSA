# Fieldwork DSA

An interactive web companion for five Python data-structure and algorithm case studies:

- Stack-based parking garage
- Queue-based parking line
- Binary expression tree
- Binary search tree
- Tower of Hanoi

The browser interface is served by a small Python web server. The app uses only the Python standard library; no package installation or `.env` file is required.

## Run locally

Use Python 3.9 or newer:

```powershell
python server.py
```

Open <http://127.0.0.1:8000/>. Stop the server with `Ctrl+C`.

By default, the server listens only on your computer (`127.0.0.1:8000`). You can override this with the `HOST` and `PORT` environment variables.

## Deploy to Render

This project includes a `render.yaml` Blueprint configuration:

1. Push the project files to a GitHub repository.
2. In Render, choose **New +** → **Blueprint** and connect that repository.
3. Deploy the `fieldwork-dsa` service described by `render.yaml`.
4. Open the public URL Render provides.

Render supplies `PORT`; the Blueprint sets `HOST` to `0.0.0.0` so the service is reachable through Render. If creating a Render Web Service manually instead, use `python -m compileall -q .` as the build command, `python server.py` as the start command, and set `HOST` to `0.0.0.0`.

GitHub Pages cannot host this app as-is because it needs the Python server for its API. The application keeps session data in memory, so sessions are temporary and can reset when the service restarts. Do not use it to store private or sensitive data.
