<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Truverion/.github/c2adb4bb4ab4314185fb13701be2771d1ad6f2c1/profile/assets/truverion-logo-dark.svg">
  <img src="assets/truverion-logo.svg" alt="Truverion" width="240">
</picture>

# Face Liveness Detection SDK for Linux with Python

Test passive face anti-spoofing with Truverion’s Linux SDK. Submit a single face image and inspect the liveness score, decision threshold, and result for signs of a printed photo or screen replay.

Use Streamlit to review individual captures or FastAPI to integrate the check into a Python application. The SDK runs offline on your own infrastructure.

[Face Liveness Detection SDK](https://truverion.tech/face-liveness-detection-sdk/) · [Face Liveness Lab](https://truverion.tech/face-verification-lab/) · [Linux Liveness API](https://docs.truverion.tech/face-biometrics/face-liveness-detection-sdk/desktop-and-server/linux/api-reference)

## Download the demo

Demo downloads are available by request.

1. **[Request access](mailto:contact@truverion.tech?subject=Demo%20access%20request%20%E2%80%94%20Truverion-Face-Liveness-Detection-Demo.zip).** Include the email address associated with the Google account you’ll use to download the demo.
2. **[Download Truverion-Face-Liveness-Detection-Demo.zip](https://drive.google.com/file/d/1Y_I8enkbjQ1gRm2rn1BrAIdKkf_44xsO/view?usp=sharing).** Once access is granted, sign in with that account, extract the ZIP, and follow the [setup instructions](#setup).

[Platform guide](https://docs.truverion.tech/face-biometrics/face-liveness-detection-sdk/desktop-and-server/linux/sample-application) · [Requirements](#requirements) · [Setup](#setup) · [Walkthrough](#walkthrough) · [Support](#contact--support)

## Features

- Passive face liveness detection
- Facial anti-spoofing
- Printed photograph and screen replay detection
- Liveness scoring and configurable decision thresholds
- Offline face liveness processing
- On-premises deployment
- Python integration
- Streamlit demonstration interface
- FastAPI REST endpoints
- Hardware-based offline license activation
## Requirements

- Ubuntu 22.04, sudo access for installation, and network access for system and Python packages.
- Matching native SDK files and a license valid for the target machine.

## Setup

### Add the native SDK

Extract the ZIP. Place the v7 Face Liveness SDK folders beside `run_all.sh`. Check for `engine/header.py`, `engine/bin/`, and `dependency/libimutils.so_for_ubuntu22`. Keep `dependency/openvino/` if supplied.

### Install and activate

```bash
chmod +x install.sh run_all.sh
./install.sh
./run_all.sh --hwid
```

Run the installer as your regular user with sudo available. It creates a project-local `.venv`. Create that environment on the destination device if you move the demo to a new machine.

Use the hardware ID to request an offline license, then save the issued `license.txt` beside `run_all.sh`. Truverion provides offline licenses for Linux demos. `-h` is also accepted.

## Sample application

| Mode | Command | Open locally |
| --- | --- | --- |
| Streamlit | `./run_all.sh -s` | [localhost:8501](http://127.0.0.1:8501) |
| FastAPI | `./run_all.sh -f` | [localhost:8000/docs](http://127.0.0.1:8000/docs) |

Use separate terminals to run both services. The entry points are `streamlit/app.py` and `fastapi/app.py`.

Upload or capture a face image and review the liveness score. FastAPI provides `POST /api/check_liveness` and `POST /api/check_liveness_base64`.

### Walkthrough

For local testing, send `POST http://127.0.0.1:8000/api/check_liveness`. Use this loopback address in place of `0.0.0.0` shown in Postman.

The screenshots show a threshold of `0.50`. The Python demo defaults to `0.70`. Check the `threshold` returned with your result when comparing runs.

![Face liveness request and response in Postman](assets/fastapi-liveness-postman.webp)

![Streamlit liveness input](assets/streamlit-liveness-input.webp)

![Streamlit liveness result](assets/streamlit-liveness-result.webp)

## Troubleshooting

- **Python cannot start after moving the demo.** Move the copied `.venv` aside and run `./install.sh` in the extracted project on the destination machine.
- **SDK activation fails.** Confirm the license matches the target device and that `license.txt` is beside `run_all.sh`.
- **Native SDK fails to load.** If OpenVINO reports `file too short` or a library is missing, re-extract the matching SDK on Linux so symbolic links are preserved, then rerun the installer.

## Related Linux demos

To compare a capture with a reference portrait, use [1:1 Face Recognition](https://github.com/Truverion/Truverion-Face-Recognition-Demo). For screen replays or printed copies of an ID, see [ID Document Liveness Detection](https://github.com/Truverion/Truverion-ID-Document-Liveness-Detection-Demo).

## Licensing and Evaluation

The Truverion Face Liveness Detection SDK is available for evaluation and commercial deployment.

- 30-day free evaluation license
- Perpetual commercial license
- One-time payment
- Unlimited verification within licensed deployments
- No per-verification fees

[View Pricing and Licensing](https://truverion.tech/pricing/) · [Request a Free Trial](https://truverion.tech/contact-us/)

## Contact & Support

Contact us for SDK access, offline licensing, or Linux integration help.

<p>
  <img src="https://api.iconify.design/material-symbols/mail-rounded.svg?color=%23526473" width="16" height="16" alt="Email"> : <a href="mailto:contact@truverion.tech">contact@truverion.tech</a><br>
  <img src="https://api.iconify.design/logos/whatsapp-icon.svg" width="16" height="16" alt="WhatsApp"> : <a href="https://wa.me/17062541372">+1 (706) 254-1372</a><br>
  <img src="https://api.iconify.design/logos/telegram.svg" width="16" height="16" alt="Telegram"> : <a href="https://t.me/truverion">@truverion</a>
</p>

[Demo documentation](https://docs.truverion.tech/face-biometrics/face-liveness-detection-sdk/desktop-and-server/linux/sample-application) · [Support request guide](https://docs.truverion.tech/resources-and-support/contact-and-support)

<p>
  <a href="https://truverion.tech"><img src="https://raw.githubusercontent.com/Truverion/.github/75998e612f209fe737915818ab7ba93ee8af9c24/profile/assets/contact/truverion-mark.svg" width="24" height="24" alt="Truverion website"></a>
  &emsp;
  <a href="https://www.linkedin.com/company/truverion"><img src="https://api.iconify.design/devicon/linkedin.svg" width="24" height="24" alt="Truverion on LinkedIn"></a>
  &emsp;
  <a href="https://www.facebook.com/truverion"><img src="https://api.iconify.design/logos/facebook.svg" width="24" height="24" alt="Truverion on Facebook"></a>
  &emsp;
  <a href="https://x.com/Truverion"><img src="https://api.iconify.design/fa6-brands/square-x-twitter.svg" width="24" height="24" alt="Truverion on X"></a>
</p>
