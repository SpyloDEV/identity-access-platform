from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.common import Message
from app.schemas.session import SessionRead
from app.services.session_service import SessionService

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.get("", response_model=list[SessionRead])
async def list_sessions(session: DbSession, user: CurrentUser) -> list[SessionRead]:
    return await SessionService(session).list(user_id=user.id)


@router.post("/{session_id}/revoke", response_model=SessionRead)
async def revoke_session(
    session_id: str,
    session: DbSession,
    user: CurrentUser,
) -> SessionRead:
    user_session = await SessionService(session).revoke(
        actor_id=user.id, session_id=session_id
    )
    await session.commit()
    await session.refresh(user_session)
    return user_session


@router.post("/revoke-others", response_model=Message)
async def revoke_other_sessions(session: DbSession, user: CurrentUser) -> Message:
    count = await SessionService(session).revoke_others(user_id=user.id)
    await session.commit()
    return Message(message=f"Revoked {count} other sessions.")
