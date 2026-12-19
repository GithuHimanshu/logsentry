from supabase import create_client
from app.core.config import settings


if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
    raise ValueError("Supabase URL and server-side key must be provided in the settings.")

if not settings.SUPABASE_BUCKET:
    raise ValueError("Supabase bucket name must be provided in the settings.")

supabase = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_KEY
)

storage = supabase.storage.from_(settings.SUPABASE_BUCKET)
