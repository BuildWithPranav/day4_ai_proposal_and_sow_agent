from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_api_key
from app.db.session import get_db_session


Protected = Depends(require_api_key)
DBSession = Depends(get_db_session)
