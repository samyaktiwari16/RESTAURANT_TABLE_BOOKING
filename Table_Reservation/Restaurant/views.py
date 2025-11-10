from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from .forms import ReservationForm
from .models import Reservation
from .models import MenuItem,Category
from django.http import HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
from .models import Reservation
import json
import stripe

def index(request):
    return render(request,'index.html')

def menu(request):
    categories = Category.objects.prefetch_related('items').all()
    return render(request,'menu.html', {'categories':categories})


def reservation(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reserve=form.save()
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'inr', 
                        'product_data': {
                            'name': 'Table Reservation',
                        },
                        'unit_amount': 50000, 
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=request.build_absolute_uri('/reservation/'),
                cancel_url=request.build_absolute_uri('/reservation/'),
                metadata={
                    'booking_id': reserve.id,
                    'fullname': reserve.fullname,
                    'phone': reserve.phone
                }
            )
            messages.success(request, 'Booking successful')
            return redirect(session.url)
    else:
        form = ReservationForm()
    return render(request,'booking.html',{'form':form})

stripe.api_key = settings.STRIPE_SECRET_KEY 
endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

@csrf_exempt

def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            endpoint_secret
        )
    except ValueError as e:
        return HttpResponseBadRequest(f"Invalid payload: {e}")
    except stripe.error.SignatureVerificationError as e:
        return HttpResponseBadRequest(f"Signature verification failed: {e}")

    event_type = event['type']
    event_data = event['data']['object']

    event_handlers = {
        'checkout.session.completed': handle_checkout_session_completed,
    }

    handler = event_handlers.get(event_type)

    if handler:
        handler(event_data) 
    else:
       
        print(f"Unhandled event type: {event_type}")

    return HttpResponse(status=200)

def handle_checkout_session_completed(session):
    booking_id = session['metadata'].get('booking_id')
    stripe_payment_intent = session.get('payment_intent', '')

    try:
        booking_id = int(booking_id)
        reservation = Reservation.objects.get(id=booking_id)
        reservation.payment_status = True
        reservation.stripe_payment_intent = stripe_payment_intent
        reservation.save()

        message = (
            f"Hi {reservation.fullname}, your table is booked for {reservation.date} at {reservation.time}."
        )

    except (Reservation.DoesNotExist, ValueError, TypeError):
        print(f"Reservation not found or invalid booking ID: {booking_id}")



