import secrets
import uuid

session_token = secrets.token_urlsafe(32)
request_id = uuid.uuid4()
