import base64

BASE_URL = "http://localhost:5080"
EMAIL = "root@example.com"
PASSWORD = "Complexpass#123"
ORG = "default"

# Base64 encoded credentials for HTTP header
BASIC_AUTH_HEADER = "Basic " + base64.b64encode(f"{EMAIL}:{PASSWORD}".encode()).decode()

AUTH = (EMAIL, PASSWORD)
