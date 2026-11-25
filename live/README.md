# Live API integration

These files connect the twin to the team's FastAPI anomaly service, so every reading is scored live by the Isolation Forest and LSTM autoencoder instead of replayed.

## Files

| File | What it does |
| --- | --- |
| `run_twin.bat` | Windows launcher. Starts the API if it isn't running, waits for `/health`, then starts the twin server. |
| `digital_twin/run_twin.py` | Serves the twin at `http://localhost:8600` and forwards `/api/*` to the API at `http://127.0.0.1:8000`. Standard library only. |
| `digital_twin/twin.html` | The twin page. Same as the hosted one; it switches to live mode when it finds the API. |

## Setup

1. Copy `run_twin.bat` and the `digital_twin` folder into the root of the `ggs-petroleum-anomaly-detection` project (next to `src/`).
2. Install the project's requirements in `.venv` as usual.
3. Windows: double-click `run_twin.bat`.
   Mac/Linux: start the API with `python -m uvicorn src.api:app --port 8000`, then run `python digital_twin/run_twin.py`.

The page says "scored live on this laptop" when it's connected.

## Endpoints used

| Call | When |
| --- | --- |
| `GET /health` | On load, to check both models are loaded |
| `POST /telemetry/reset_buffer?stream_id=…` | When a run starts or you jump on the timeline |
| `POST /telemetry/batch` | To catch up the LSTM's 30-reading window (up to 60 readings per call) |
| `POST /telemetry/reading` | For each new reading during playback |

Each browser session uses its own `stream_id`, so LSTM buffers don't mix.

Set `GGS_API_URL` or `TWIN_PORT` to change the API address or the twin's port.
