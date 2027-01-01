from random import randint
from app.config import app_settings


from fastapi import BackgroundTasks

from app.database.models import Shipment, ShipmentEvent, ShipmentStatus
from app.database.redis import add_shipment_verification_code
from app.services.base import BaseService
from app.services.notification import NotificationService
from app.utils import generate_url_safe_token


class ShipmentEventService(BaseService):
    def __init__(self, session, tasks: BackgroundTasks):
        super().__init__(ShipmentEvent, session)
        self.notification_service = NotificationService(tasks)

    async def add(
        self,
        shipment: Shipment,
        location: int = None,
        status: ShipmentStatus = None,
        description: str = None,
    ) -> ShipmentEvent:
        if not location or not status:
            last_event = await self.get_latest_event(shipment)

            location = location if location else last_event.location
            status = status if status else last_event.status

        new_event = ShipmentEvent(
            location=location,
            status=status,
            description=description
            if description
            else self._generate_description(
                status,
                location,
            ),
            shipment_id=shipment.id,
        )

        event = await self._add(new_event)
        await self._notify(shipment, status)
        return event

    async def get_latest_event(self, shipment: Shipment):
        timeline = shipment.timeline
        timeline.sort(key=lambda event: event.created_at)
        return timeline[-1]

    def _generate_description(self, status: ShipmentStatus, location: int):
        match status:
            case ShipmentStatus.placed:
                return "assigned delivery partner"
            case ShipmentStatus.out_for_delivery:
                return "shipment out for delivery"
            case ShipmentStatus.delivered:
                return "successfully delivered"
            case ShipmentStatus.cancelled:
                return "cancelled by seller"
            case _:  # and ShipmentStatus.in_transit
                return f"scanned at {location}"

    async def _notify(self, shipment: Shipment, status: ShipmentStatus):
        
        if status == ShipmentStatus.transit:
            return

        subject: str
        context = {}
        template_name: str

        match status:
            case ShipmentStatus.placed:
                subject="Your Order is Placed 🚛"
                context["id"] = shipment.id
                context["seller"] = shipment.seller.name
                context["partner"] = shipment.delivery_partner.name
                template_name="mail_placed.html"

            case ShipmentStatus.out_for_delivery:
                subject="Your Order is Arriving Soon 🛵"
                context["id"] = shipment.id
                template_name = "mail_out_for_delivery.html"

                code = randint(100_000, 999_999)
                # once we have verification code we can send it to user > but before we do that> we can store that as well > 
                # that is later on when the delivery partner will update the shipment to delivered > we need to check for the verification code that was sent this time

                # so we wil store it in redis database (that is short term storage)
                await add_shipment_verification_code(shipment.id, code)

                # once we have added verification code in database we can simply send it to client 

                if shipment.client_contact_phone:
                    await self.notification_service.send_sms(
                        to=shipment.client_contact_phone,
                        body=f"Your order is arriving soon! Share the {code} code with your "
                        "delivery executive to receive your package."
                    )
                else:
                    context["verification_code"] = code

                # by this we have sent client the verification code > we can verify the same as well >> when the tries to update the a shipment to the delivered status


            case ShipmentStatus.delivered:
                subject = "Your Order is Delivered ✅"
                context["seller"] = shipment.seller.name
                token = generate_url_safe_token({"id": str(shipment.id)})
                context["review_url"] = f"http://{app_settings.APP_DOMAIN}/shipment/review?token={token}"  #at this endpoint we have provide shipment ID as encoded token using secret key > so we can provide that as a query parameter after generating the token 
                template_name = "mail_delivered.html"

            case ShipmentStatus.cancelled:
                subject = "Your Order is Cancelled ❌"
                context["id"] = shipment.id
                template_name = "mail_cancelled.html"

        await self.notification_service.send_email_with_template(
            recipients=[shipment.client_contact_email],
            subject=subject,
            context=context,
            template_name=template_name,
        )
