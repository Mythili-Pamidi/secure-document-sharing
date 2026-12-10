SECURE DOCUMENT SHARING - BEGINNER PROJECT

FILES
- app.py: the Streamlit user interface
- crypto_utils.py: AES-256-GCM encryption and decryption
- stego.py: LSB image hiding/extraction and visible watermark
- requirements.txt: Python packages to install

WINDOWS SETUP
1. Install Python 3.11 or newer from https://www.python.org/downloads/
   During installation, tick "Add Python to PATH".
2. Extract this ZIP file into a folder, for example Desktop\secure_document_sharing_project.
3. Open that folder in File Explorer.
4. Click the folder address bar, type cmd, and press Enter.
5. In the command window run:
      py -m venv .venv
      .venv\Scripts\activate
      py -m pip install --upgrade pip
      pip install -r requirements.txt
      streamlit run app.py
6. A browser tab should open. If it does not, copy the Local URL shown in the terminal (usually http://localhost:8501) into your browser.
7. To stop the app, return to the terminal and press Ctrl+C.

MAC / LINUX SETUP
Open Terminal in the project folder and run:
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    streamlit run app.py

FIRST TEST
- Create a small TXT file with harmless text, e.g. "This is my secret demo document."
- Use a PNG image large enough to hold the encrypted file.
- Protect it with a password, download the protected PNG.
- Go to Recover a document, upload that exact PNG, enter the same password.
- Download and open the recovered TXT file.

IMPORTANT
This is a learning prototype. Do not use real confidential information.
Keep the password separate from the PNG. Do not edit, resize, crop, screenshot,
or convert the protected PNG. AES-GCM authenticates the encrypted payload;
the visible watermark is only a basic ownership label, not tamper-proof
forensic watermarking.
