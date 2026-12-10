import streamlit as st
from PIL import Image
from io import BytesIO
from crypto_utils import encrypt_document, decrypt_document
from stego import hide_bytes, extract_bytes, add_visible_watermark, max_payload_bytes, StegoError

st.set_page_config(page_title="Secure Document Sharing", page_icon="🔐", layout="centered")

st.title("🔐 Secure Document Sharing")
st.write("Encrypt a document, hide it inside a PNG image, and recover it with the correct password.")
st.info("Use only sample or synthetic documents while testing. Do not upload real confidential records.")

protect_tab, recover_tab, guide_tab = st.tabs(["Protect a document", "Recover a document", "Beginner guide"])

with protect_tab:
    st.subheader("1. Hide and protect a document")
    doc = st.file_uploader("Choose a document (PDF or TXT)", type=["pdf", "txt"], key="doc")
    cover = st.file_uploader("Choose a cover image (PNG recommended)", type=["png"], key="cover")
    password = st.text_input("Create a password", type="password", key="protect_password")
    password2 = st.text_input("Enter the password again", type="password", key="protect_password2")
    owner = st.text_input("Watermark / owner name", placeholder="Example: ABC College - Project Team")

    if cover is not None:
        try:
            preview = Image.open(cover).convert("RGB")
            st.image(preview, caption="Selected cover image", use_container_width=True)
            st.caption(f"Approximate maximum hidden data: {max_payload_bytes(preview):,} bytes")
        except Exception as e:
            st.error(f"Could not read this image: {e}")

    if st.button("Encrypt and hide document", type="primary", use_container_width=True):
        if not doc or not cover:
            st.error("Please select both a document and a PNG cover image.")
        elif not password:
            st.error("Please enter a password.")
        elif password != password2:
            st.error("The two passwords do not match.")
        elif len(password) < 8:
            st.error("For this project demo, use a password with at least 8 characters.")
        else:
            try:
                document_bytes = doc.getvalue()
                encrypted_package = encrypt_document(document_bytes, doc.name, password)
                cover_image = Image.open(BytesIO(cover.getvalue())).convert("RGB")
                if owner.strip():
                    cover_image = add_visible_watermark(cover_image, owner.strip())
                stego_image = hide_bytes(cover_image, encrypted_package)
                output = BytesIO()
                stego_image.save(output, format="PNG")
                st.success("Success! Your document is encrypted and hidden inside the image.")
                st.image(stego_image, caption="Protected PNG image", use_container_width=True)
                st.download_button(
                    "Download protected PNG",
                    data=output.getvalue(),
                    file_name="protected_image.png",
                    mime="image/png",
                    use_container_width=True
                )
                st.caption("Keep your password safe. The receiver needs the PNG and the same password.")
            except StegoError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"Something went wrong: {e}")

with recover_tab:
    st.subheader("2. Recover the hidden document")
    hidden_image = st.file_uploader("Upload the protected PNG image", type=["png"], key="hidden")
    recover_password = st.text_input("Enter the password", type="password", key="recover_password")
    if st.button("Extract and decrypt document", use_container_width=True):
        if not hidden_image or not recover_password:
            st.error("Please upload the protected PNG and enter the password.")
        else:
            try:
                image = Image.open(BytesIO(hidden_image.getvalue())).convert("RGB")
                package = extract_bytes(image)
                original_bytes, original_name = decrypt_document(package, recover_password)
                st.success("Document recovered successfully. AES-GCM authentication passed.")
                st.download_button(
                    "Download recovered document",
                    data=original_bytes,
                    file_name=original_name,
                    mime="application/pdf" if original_name.lower().endswith(".pdf") else "text/plain",
                    use_container_width=True
                )
            except StegoError as e:
                st.error(f"Could not extract the document: {e}")
            except ValueError as e:
                st.error(str(e))
            except Exception:
                st.error("Recovery failed. Check that this is the original protected PNG and that the password is correct. The image may have been modified.")

with guide_tab:
    st.subheader("How to use this application")
    st.markdown("""
1. Open **Protect a document**.
2. Select a small PDF or TXT sample document.
3. Select a PNG image. A larger image can hold more data.
4. Create and confirm a password (at least 8 characters for this demo).
5. Optionally enter an owner name for the visible watermark.
6. Click **Encrypt and hide document**.
7. Download `protected_image.png`.
8. On the receiver side, open **Recover a document**.
9. Upload the exact PNG and enter the same password.
10. Download the recovered document.

### What the security features mean
- **Encryption:** AES-256-GCM protects the document contents.
- **Steganography:** LSB stores the encrypted bytes in the least significant bits of image colour values.
- **Watermark:** A visible owner label is drawn onto the cover image before the data is hidden.
- **Integrity check:** AES-GCM authentication detects incorrect passwords and changes to the encrypted payload.

### Limitations
- This is an educational prototype, not a certified secure file-transfer product.
- Use PNG throughout. Do not resize, crop, edit, screenshot, or convert the protected image; these actions can destroy hidden bits.
- The visible watermark can be cropped or removed and is not a robust forensic watermark.
- The application does not transmit files. Share the downloaded PNG through a channel you trust.
""")
