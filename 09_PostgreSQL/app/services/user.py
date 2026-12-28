from datetime import timedelta
from webbrowser import BackgroundBrowser
from uuid import UUID

from fastapi import BackgroundTasks, HTTPException, status
from passlib.context import CryptContext
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models import User, Seller
from app.utils import decode_url_safe_token, generate_access_token, generate_url_safe_token
from app.config import app_settings



from .base import BaseService
from .notification import NotificationService


password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService(BaseService):
    def __init__(self, model: User, session: AsyncSession, tasks: BackgroundTasks):
        self.model = model
        self.session = session 
        self.notification_service = NotificationService(tasks)


    # Get User by email
    async def _get_by_email(self, email) -> User | None:
        return await self.session.scalar(
            select(self.model).where(self.model.email == email)
        )
        # after executing this statement, we will get back result. and from the result, we can get the scalar value(i.e our user class)

    async def _add_user(self, data: dict, router_prefix: str):
        existing_user = await self._get_by_email(data["email"])
        if existing_user is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        # User instantation
        user = self.model(
             **data,
             password_hash=password_context.hash(data["password"])
        )

        # adding user to database
        try:
            user = await self._add(user)
        except IntegrityError as exc:
            await self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            ) from exc
        # Token generation

        token = generate_url_safe_token({
            "email": user.email,
            "id": str(user.id) #because UUID is not JSON compatible so we cast it to str # to easily access user from database
        })

        #sending an email on user registration 
        await self.notification_service.send_email_with_template(
            recipients=[user.email],
            subject = "Verify Your Account With FastShip",
            context= {
                "username": user.name,
                "verification_url": f"http://{app_settings.APP_DOMAIN}/{router_prefix}/verify?token={token}"
            },
            template_name="mail_email_verify.html"

        )
        # with that the email will be sent to the user's registered email address with verification link


        return user

    async def verify_email(self, token: str):
        token_data = decode_url_safe_token(token)

        if not token_data:
            raise HTTPException(
                status_code= status.HTTP_400_BAD_REQUEST,
                detail="Invalid token"
            )

        # getting user
        user = await self._get(UUID(token_data["id"]))
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token",
            )

        # setting email_verified filed True
        user.email_verified =  True

        await self._update(user)



    async def token(self, email, password) -> str:
        return await self._generate_token(email, password)

    async def _generate_token(self, email, password) -> str:
        # Validate the credentials
        user = await self._get_by_email(email)

        if user is None or not password_context.verify(
                    password, # plain password (secret)
                    user.password_hash, # password hash
                ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email or password is incorrect",
            )
        if not user.email_verified:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email not verified"
            )
        #with that we have verified filed in place, now we can go ahead and generate a secret token and send it to user email for verification 

        # JWT token generation
        return generate_access_token(data={
            "user": {
                "name": user.name,
                "id": str(user.id),   # UUID values must be converted to strings for JSON encoding
            }
        })
    
    async def send_password_reset_link(self, email, router_prefix):
        user = await self._get_by_email(email)

        token = generate_url_safe_token({"id": str(user.id)}, salt="password-reset") # we can decode as well with same salt as well 

        await self.notification_service.send_email_with_template(
            recipients=[user.email],
            subject="FastShip Account Password Reset",
            context={
                "username": user.name,
                "reset_url": f"http://{app_settings.APP_DOMAIN}{router_prefix}/reset_password_form?token={token}",
            },
            template_name="mail_password_reset.html"
        )

    async def reset_password(self, token: str, password: str) -> bool:
        token_data = decode_url_safe_token(
            token,
            salt="password-reset",
            expiry=timedelta(days=1)
        )

        if not token_data:
            return False
            # raise HTTPException(
            #     status_code=status.HTTP_400_BAD_REQUEST,
            #     details="Invalid or expired token"
            # )
        # turning back id to str and getting the user
        user = await self._get(UUID(token_data["id"]))

        # after getting user we will simply change their password
        user.password_hash = password_context.hash(password) 

        #updating with new password
        await self._update(user)

        return True