# TO SEND MESSAGES, WE NEED TO CONNECT WITH THE SMS SERVER AS CLIENT

from twilio.rest import Client
from app.config import notification_settings


# coonection of client to Twilio Server
client = Client(
    notification_settings.TWILIO_SID,
    notification_settings.TWILIO_AUTH_TOKEN
)
# for creating and sending message
client.messages.create(
    from_ = notification_settings.TWILIO_NUMBER,
    to = "+1010101010",
    body = "" 
)