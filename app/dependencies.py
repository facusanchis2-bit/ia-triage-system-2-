from fastapi import Depends
from .config import get_settings, Settings

def get_cfg() -> Settings:
    return get_settings()
