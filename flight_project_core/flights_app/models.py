from django.db import models
from django.contrib.auth.models import User
import uuid
from reportlab.pdfgen import canvas
from django.conf import settings
import pandas as pd
from django.http import HttpResponse
import os
import uuid
from django.core.validators import MinValueValidator, MaxValueValidator

class FlightData(models.Model):
    airline = models.CharField(max_length=100)
    route = models.CharField(max_length=100)
    departure_date = models.DateField()
    booking_date = models.DateField()
    price = models.FloatField()

class Prediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    route = models.CharField(max_length=100)
    days_before = models.IntegerField(default=0)
    predicted_price = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
 
    
    
    
# models.py

# models.py



class Booking(models.Model):
    ticket_number = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    # Passenger info
    passenger_name = models.CharField(max_length=100)
    email = models.EmailField()

    # Flight info
    airline = models.CharField(max_length=100)
    route = models.CharField(max_length=100)

    departure_date = models.DateField()
    departure_time = models.TimeField()
    arrival_time = models.TimeField()

    # Booking info
    booking_date = models.DateTimeField(auto_now_add=True)

    # PRICE RANGE FIX (K500 - K2000)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(500),
            MaxValueValidator(2000)
        ]
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('CONFIRMED', 'Confirmed'),
            ('CANCELLED', 'Cancelled'),
        ],
        default='CONFIRMED'
    )

    def __str__(self):
        return f"{self.passenger_name} | {self.route} | {self.ticket_number}"

def export_excel(request):
    flights = FlightData.objects.all().values(
        'airline', 'route', 'price', 'departure_date'
    )

    df = pd.DataFrame(list(flights))

    file_path = os.path.join('media/reports', 'flights_report.xlsx')
    df.to_excel(file_path, index=False)

    # Save to DB
    report = Report.objects.create(
        file='reports/flights_report.xlsx',
        report_type='Excel'
    )

    return HttpResponse("Excel file saved successfully!")


def export_pdf(request):
    file_path = os.path.join(settings.MEDIA_ROOT, 'reports/report.pdf')

    p = canvas.Canvas(file_path)

    y = 800
    for flight in FlightData.objects.all():
        p.drawString(50, y, f"{flight.airline} | {flight.route} | {flight.price}")
        y -= 20

    p.save()

    # Save to DB
    Report.objects.create(
        file='reports/report.pdf',
        report_type='PDF'
    )

    return HttpResponse("PDF saved successfully!")


class FlightData(models.Model):
    airline = models.CharField(max_length=100)
    route = models.CharField(max_length=100)
    price = models.FloatField()
    departure_date = models.DateField()

    def __str__(self):
        return f"{self.airline} - {self.route}"


class Report(models.Model):
    file = models.FileField(upload_to='reports/')
    report_type = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.report_type} - {self.created_at}"