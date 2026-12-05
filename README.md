# Truverion Face Liveness Detection SDK

**Linux developer demo for single-image presentation attack detection.** Evaluate a face image in Streamlit or send it to FastAPI. Both demos use the same native SDK and return a liveness decision and score.

[⬇️ Download Linux SDK engine](https://drive.google.com/file/d/1E2ZuU5vLx5gnpId-ZVM9ag6v6b4GMwVt/view?usp=sharing) · [📚 Developer documentation](https://docs.truverion.tech) · [✉️ SDK and licensing support](mailto:contact@truverion.tech)

[Quick start](#quick-start) · [API reference](#api-reference)

## Demo options

| Demo | Use it to | Local address |
| :--- | :--- | :--- |
| 🖥️ **Streamlit** | Upload or capture a face image and inspect the decision, score, face box, and head pose. | [localhost:8501](http://localhost:8501) |
| 🔌 **FastAPI + Postman** | Submit a file or Base64 image and inspect the JSON response. | [localhost:8000/docs](http://localhost:8000/docs) |

## Quick start

Clone the public demo repository and enter the project directory:

```bash
git clone https://github.com/Truverion/Truverion-Face-Liveness-Detection-Demo.git
cd Truverion-Face-Liveness-Detection-Demo
```

1. On Ubuntu 22.04, [download the Face Liveness Detection SDK engine](https://drive.google.com/file/d/1E2ZuU5vLx5gnpId-ZVM9ag6v6b4GMwVt/view?usp=sharing) and extract `engine/` and `dependency/` into the project root.
2. Run the [installer](#install-on-ubuntu-2204) and [configure your SDK license](#configure-the-sdk-license).
3. From the project root, choose a demo to run:

   ```bash
   ./run_all.sh -s  # Streamlit
   ./run_all.sh -f  # FastAPI
   ```

## Install on Ubuntu 22.04

[Download the SDK engine archive](https://drive.google.com/file/d/1E2ZuU5vLx5gnpId-ZVM9ag6v6b4GMwVt/view?usp=sharing) and extract its `engine/` and `dependency/` folders into the project root. The installer checks for `engine/header.py`, `engine/bin/`, and `dependency/libimutils.so_for_ubuntu22` before requesting sudo.

```bash
./install.sh
```

The installer installs the system packages, copies the native SDK libraries, creates `.venv`, and installs the Python requirements. When present, `dependency/openvino/` is copied to `/usr/lib/openvino/`.

### Configure the SDK license

Set `FL_LICENSE_KEY` in the terminal where you launch the demo, or place your authorized `license.txt` in the project root.

## Demo walkthrough

### Streamlit

**Select an image.** Upload a file, capture a photo with your camera, or choose from your local sample gallery. Preview the image and set the threshold before running the check.

![Streamlit image selection, preview, and threshold controls](assets/streamlit-liveness-input.webp)

**Review the decision.** This example returned **SPOOF** with a score of **0.1572** at a threshold of **0.50**. The result also shows the detected face, head pose, and processing time. Expand the technical response to see the SDK JSON.

![Streamlit spoof result with liveness score, face coordinates, and head pose](assets/streamlit-liveness-result.webp)

### FastAPI with Postman

Send `POST http://localhost:8000/api/check_liveness`. In **Body → form-data**, add an `image` field with type **File**. The screenshot shows an HTTP 200 response with the decision, score, threshold, processing time, and face rectangle.

![Postman sending a face image to FastAPI and displaying the liveness response](assets/fastapi-liveness-postman.webp)

## API reference

| Method and route | Input or purpose |
| :--- | :--- |
| `POST /api/check_liveness` | Multipart `image` file and optional `threshold` (default `0.5`). |
| `POST /api/check_liveness_base64` | JSON with `image` as a Base64 JPEG or PNG and optional `threshold`. |
| `GET /health` | View SDK presence metadata. |

With FastAPI running, replace `face.jpg` with the path to your test image:

```bash
curl --request POST http://localhost:8000/api/check_liveness \
  --form 'image=@face.jpg' \
  --form 'threshold=0.5'
```

## Project structure

| Path | Purpose |
| :--- | :--- |
| `streamlit/app.py` | Interactive demo |
| `fastapi/fastapi_app.py` | REST API |
| `shared/liveness.py` | Shared SDK adapter |
| `examples/` | Optional local sample gallery |

To enable the sample gallery, add your own images named `1.jpg` through `10.jpg` under `examples/`. The Streamlit demo also accepts uploads and camera captures.

[Truverion website](https://truverion.tech)
