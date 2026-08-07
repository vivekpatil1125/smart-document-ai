import requests
from pathlib import Path

file_path = Path('backend/uploads/AkshatResume.pdf')
with file_path.open('rb') as fh:
    files = {'file': (file_path.name, fh, 'application/pdf')}
    response = requests.post('http://127.0.0.1:8001/upload', files=files, timeout=120)
    print(response.status_code)
    print(response.text)
