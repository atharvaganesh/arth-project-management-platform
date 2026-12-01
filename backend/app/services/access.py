from fastapi import HTTPException
from app.authorization.policies import authorize, Action

def require_authorization(user, action: Action, resource):
    if not authorize(user, action, resource):
        raise HTTPException(status_code=403, detail="You are not permitted to perform this action")
