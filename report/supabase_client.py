def get_supabase():
    raise RuntimeError("Supabase has been removed from this project. Use Railway Postgres via Django ORM.")


def list_rows(*args, **kwargs):
    raise RuntimeError("Supabase has been removed from this project. Use Django ORM queries instead.")


def upload_file(*args, **kwargs):
    raise RuntimeError("Supabase has been removed from this project. Use your storage of choice.")
