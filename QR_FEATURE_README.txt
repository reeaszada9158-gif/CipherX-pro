CIPHERX QR ENCRYPTION - BACKEND PATCH

Files:
  encryption/qr_crypto.py
  tests/test_qr_crypto.py

Dependencies to install in the existing .venv:
  python -m pip install "qrcode[pil]" opencv-python

This backend uses the existing encryption/aes_gcm.py AES-256-GCM + Scrypt
implementation. It supports encrypted text QR codes and encrypted file QR
sets split into numbered images. Passwords are never placed in QR data.

This is backend-only. Dashboard integration and GUI pages are the next step.
Do not remove or replace existing CipherX modules.
