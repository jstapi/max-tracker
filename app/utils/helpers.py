from datetime import datetime

def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    # Accept ISO format
    return datetime.fromisoformat(value.replace('Z', '+00:00'))

def safe_str(value: any) -> str:
    return str(value) if value is not None else ""