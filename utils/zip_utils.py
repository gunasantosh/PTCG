import io
import zipfile
 
 
def create_zip(files: dict) -> bytes:
    """
    files: Dict[filename, content]
    returns: zip bytes
    """
    zip_buffer = io.BytesIO()
 
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, content in files.items():
            zf.writestr(filename, content)
 
    zip_buffer.seek(0)
    return zip_buffer.read()