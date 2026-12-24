# to send emails, 1st we need to make a connection with the mail server and to do that we can use "FastMail", comming from 
# fastapi-mail package, and then we can use that connection to send emails to the users, 
# and for that we need to create a email template which will be used to send emails to the users, 
# and for that we can use Jinja2 template engine, which is already integrated with FastAPI-Mail package, 
# and we can use that to create email templates, and then we can use that template to send emails to the users.

import asyncio

from app.config import notification_settings
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

# setting connections 
fastmail = FastMail(ConnectionConfig(
    **notification_settings.model_dump(),
    )
)

# once we have connected our mail server, we can send messages with the same

async def send_message():

    await fastmail.send_message(
        message= MessageSchema(
            recipients=["sourav.connectx@gmail.com"],
            subject= "Your Email Delivered with FastShip",
            body= " Things are about to get intresting...",
            subtype=MessageType.plain
        )
    )
    print("Email sent!")

asyncio.run(send_message())
