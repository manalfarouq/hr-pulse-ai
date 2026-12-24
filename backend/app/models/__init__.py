# Importer les modèles ici les enregistre tous dans Base.metadata.
from .base import Base
from .models import Job
from .user import User

__all__ = ["Base", "Job", "User"]
