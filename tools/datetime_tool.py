from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DateTimeArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")


def get_current_datetime() -> dict:

    now = datetime.now().astimezone()

    return {
        "datetime": now.isoformat(),
        "date": now.strftime("%d/%m/%Y"),
        "time": now.strftime("%H:%M:%S"),
        "timezone": str(now.tzinfo),
    }