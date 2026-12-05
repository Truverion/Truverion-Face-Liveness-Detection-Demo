# TRUVERION Face Liveness Detection Demo

Two separate apps in one folder: **Streamlit** and **FastAPI**. They use the same liveness SDK adapter. No Flask, no Gradio, and no `run_demo.sh` are included.

```text
TRUVERION-Face-Liveness-Demo/
├── streamlit/app.py          # Streamlit demo UI
├── fastapi/fastapi_app.py    # FastAPI backend
├── shared/liveness.py        # SDK adapter; REAL/SPOOF, score and face geometry
├── examples/                 # optional, bring your own 1.jpg ... 10.jpg (NOT bundled)
├── install.sh
├── requirements.txt
└── run_all.sh
```

## Images
No example images or `examples/` folder are shipped in this ZIP. Keep your own `examples/` folder containing `1.jpg` through `10.jpg` in the project root. The app automatically reads those images when present; otherwise, upload or capture a photo directly. When extracting an update, keep your existing `examples/` folder.

## Install on Ubuntu 22.04

Extract the Truverion Face Liveness SDK's `engine/` and `dependency/` folders into the demo root. The installer checks for `engine/header.py`, `engine/bin/`, and `dependency/libimutils.so_for_ubuntu22` before requesting sudo.

```bash
cd TRUVERION-Face-Liveness-Demo
./install.sh
```

The installer runs these system setup commands:

```bash
sudo apt-get update -y && sudo apt-get install -y python3 python3-pip python3-venv libcurl4-openssl-dev libssl-dev libtbb-dev
sudo cp -f dependency/libimutils.so_for_ubuntu22 /usr/lib/libimutils.so
```

If the SDK includes `dependency/openvino/`, the installer copies it to `/usr/lib/openvino/`. It then creates `.venv` and installs the Python dependencies for both apps. Before launching, set `FL_LICENSE_KEY` or place your authorized `license.txt` in the demo root.

## Run

```bash
./run_all.sh -s   # Streamlit: http://localhost:8501
./run_all.sh -f   # FastAPI:   http://localhost:8000
```

FastAPI interactive docs: http://localhost:8000/docs

## Postman

* `POST http://localhost:8000/api/check_liveness` — Body > form-data: `image` (File), optional `threshold` (Text, default `0.5`).
* `POST http://localhost:8000/api/check_liveness_base64` — JSON `{ "image": "<base64 JPEG/PNG>", "threshold": 0.5 }`.
* `GET http://localhost:8000/health` — SDK presence metadata.
