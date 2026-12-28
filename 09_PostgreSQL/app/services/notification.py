# HERE WE WILL WRITE LOGIC TO MAKE CONNECTION WITH EMAIL SERVER AND EXPOSE A METHOD TO SEND EMAILS
# AFTER WE HAVE CREATED FASTMAIL INSTANCE (WHICH WE USE TO MAKE CONNECTION WITH OUR MAIL SERVER)

from fastapi import BackgroundTasks
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from httpx import Client
from pydantic import EmailStr
from twilio.rest import Client
from app.config import notification_settings
from app.utils import TEMPLATES_DIR

class NotificationService:

    def __init__(self, tasks: BackgroundTasks):
        self.tasks = tasks
        self.fastmail = FastMail(ConnectionConfig(
            **notification_settings.model_dump(
                exclude=["TWILIO_SID", "TWILIO_AUTH_TOKEN", "TWILIO_NUMBER"]
            ),
            TEMPLATE_FOLDER=TEMPLATES_DIR, # loading template in connection - config
        )
        )
    # # NOW WE HAVE LOADED IN TEMPLATES, NOW WE CAN GO AHAED AND MAKE USE OF THE SAME AS WELL WHEN  SENDING MESSAGE USING FASTMAIL 
    #     self.fastmail.send_message(
    #         message=MessageSchema(
    #             template_body={
    #                 "seller": "rainforest",
    #                 "partner": "PHL",
    #             }
    #         ),
    #         template_name = "mail_placed.html",
    #     )
    # send a mail with plain text

        # TWILIO CLIENT Initialization
        self.twilio_client = Client(
            notification_settings.TWILIO_SID,
            notification_settings.TWILIO_AUTH_TOKEN
        )



    async def send_email(self, recipients: list[EmailStr], subject: str, body: str):

        # BACKGROUND TASKS  
        self.tasks.add_task(
                self.fastmail.send_message, 
                message= MessageSchema(
                recipients=recipients,
                subject=subject,
                body=body,
                subtype=MessageType.plain 
            )

        )

    # send a email with template
    async def send_email_with_template(
            self, 
            recipients: list[EmailStr], 
            subject: str, 
            context: dict,
            template_name: str,
    ):
        #send email as background task > so we will create a new task 
        self.tasks.add_task(
            self.fastmail.send_message,
            message= MessageSchema(
                recipients=recipients,
                subject=subject,
                template_body=context,
                subtype=MessageType.html #html subtype
            ),
            template_name=template_name,
        )
        # now we have defined method, let's go and used it inside shipment event service as well 

    async def send_sms(self, to: str, body: str):
        await self.twilio_client.messages.create_async(
            from_ = notification_settings.TWILIO_NUMBER,
            to= to,
            body = body,
        )

        # by default "create" method is synchronous > if we wnat to use asynchrnous version we can use create_async method