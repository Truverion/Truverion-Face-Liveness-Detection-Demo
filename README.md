# Truverion Face Liveness Detection SDK

**Linux demo for single-image face liveness detection.** Check a face image for signs of a presentation attack and inspect the SDK’s liveness score, decision, and face coordinates. Streamlit and FastAPI use the same SDK adapter.

[📚 Developer documentation](https://docs.truverion.tech) · [⬇️ Download SDK engine](https://drive.google.com/file/d/1E2ZuU5vLx5gnpId-ZVM9ag6v6b4GMwVt/view?usp=sharing) · [🌐 Truverion website](https://truverion.tech) · [✉️ SDK and licensing support](mailto:contact@truverion.tech)

## Demo options

| Demo | What you can do | Run on Linux |
| :--- | :--- | :--- |
| 🖥️ **Streamlit** | Upload or capture a photo, adjust the threshold, and inspect the detected face, liveness decision, score, and head pose. | [`./run_all.sh -s`](#run-the-demos) |
| 🔌 **FastAPI + Postman** | Submit an image as a file or Base64 JSON and inspect the structured SDK response. | [`./run_all.sh -f`](#run-the-demos) · [API reference](#api-reference) |

## Quick start

1. On Ubuntu 22.04, [download the Face Liveness Detection SDK engine](https://drive.google.com/file/d/1E2ZuU5vLx5gnpId-ZVM9ag6v6b4GMwVt/view?usp=sharing) and extract `engine/` and `dependency/` into the project root.
2. Run [the installer](#install-on-ubuntu-2204) and [configure your SDK license](#configure-the-sdk-license).
3. [Start Streamlit or FastAPI](#run-the-demos) from the project root.

## Demo walkthrough

### 🖥️ Streamlit · Select a face image

Upload a photo, capture one with the camera, or choose an image from your local sample gallery. Preview it, set the threshold, and run the liveness check.

![Streamlit liveness demo showing image sources, preview, and threshold](assets/streamlit-liveness-input.webp)

### 🖥️ Streamlit · Inspect the result

The example shows a **SPOOF** decision with a liveness score of **0.1572** at a threshold of **0.50**. The result also displays the face box, head pose, and processing time. Expand the technical response to see the SDK JSON.

![Streamlit liveness result showing a spoof decision and face geometry](assets/streamlit-liveness-result.webp)

### 🔌 FastAPI · Test the endpoint in Postman

Send `POST http://localhost:8000/api/check_liveness`. In **Body → form-data**, add an `image` field with type **File**. The screenshot shows an HTTP 200 response with a `SPOOF` decision, score, threshold, processing time, and face rectangle.

![Postman request to FastAPI with multipart image upload and a structured liveness response](assets/fastapi-liveness-postman.webp)

## Install on Ubuntu 22.04

[Download the SDK engine archive](https://drive.google.com/file/d/1E2ZuU5vLx5gnpId-ZVM9ag6v6b4GMwVt/view?usp=sharing) and extract its `engine/` and `dependency/` folders into the project root. The installer checks for `engine/header.py`, `engine/bin/`, and `dependency/libimutils.so_for_ubuntu22` before requesting sudo.

```bash
./install.sh
```

The installer installs the system packages, copies the native SDK libraries, creates `.venv`, and installs the Python requirements. When present, `dependency/openvino/` is copied to `/usr/lib/openvino/`.

### Configure the SDK license

Set `FL_LICENSE_KEY` in the terminal where you launch the demo, or place your authorized `license.txt` in the project root.

## Run the demos

```bash
./run_all.sh -s  # Streamlit
./run_all.sh -f  # FastAPI
```

- **Streamlit:** [localhost:8501](http://localhost:8501)
- **FastAPI interactive docs:** [localhost:8000/docs](http://localhost:8000/docs)

## API reference

| Method and route | Input or purpose |
| :--- | :--- |
| `POST /api/check_liveness` | Multipart `image` file and optional `threshold` (default `0.5`). |
| `POST /api/check_liveness_base64` | JSON with `image` as a Base64 JPEG or PNG and optional `threshold`. |
| `GET /health` | View SDK presence metadata. |

## Project structure

| Path | Purpose |
| :--- | :--- |
| `streamlit/app.py` | Interactive demo |
| `fastapi/fastapi_app.py` | REST API |
| `shared/liveness.py` | Shared SDK adapter |
| `examples/` | Optional local sample gallery |

To enable the sample gallery, add your own images named `1.jpg` through `10.jpg` under `examples/`. The Streamlit demo also accepts uploads and camera captures.
