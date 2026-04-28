import os
import json
import pandas as pd

from datetime import datetime
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.db.models import Avg
from django.conf import settings

from reportlab.pdfgen import canvas

from .models import FlightData, Booking
from .ml_model import train_model, get_base_price, predict_price


# =========================
# DASHBOARD
# =========================
def dashboard(request):
    data = FlightData.objects.all()

    # Booking stats
    bookings = Booking.objects.all().order_by('-booking_date')
    total_bookings = bookings.count()
    confirmed_bookings = bookings.filter(status='CONFIRMED').count()
    cancelled_bookings = bookings.filter(status='CANCELLED').count()

    # Flight stats
    total_flights = data.count()
    avg_price = data.aggregate(avg_price=Avg('price'))['avg_price']
    avg_price = round(avg_price, 2) if avg_price else 0

    routes = data.values('route').distinct().count()

    labels = list(data.values_list('route', flat=True))
    prices = list(data.values_list('price', flat=True))

    return render(request, "dashboard.html", {
        "data": data,

        # booking context
        "bookings": bookings,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "cancelled_bookings": cancelled_bookings,

        # flight stats
        "total": total_flights,
        "avg_price": avg_price,
        "routes": routes,

        # chart
        "labels": json.dumps(labels),
        "prices": json.dumps(prices),
    })

from django.contrib.auth import login, authenticate, logout
from django.shortcuts import render, redirect
from .forms import SignUpForm

# SIGN UP
def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignUpForm()

    return render(request, 'signup.html', {'form': form})


# LOGIN
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# LOGOUT
def user_logout(request):
    logout(request)
    return redirect('login')

# =========================
# BOOKING FORM
# =========================
from django import forms

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            'passenger_name',
            'email',
            'airline',
            'route',
            'departure_date',
            'departure_time',
            'arrival_time',
            'price'
        ]


def book_flight(request):
    initial_data = {
        "route": request.GET.get("route"),
        "airline": request.GET.get("airline"),
        "price": request.GET.get("price"),
        
    }

    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save()
            return render(request, "ticket.html", {"booking": booking})
    else:
        form = BookingForm(initial=initial_data)

    return render(request, "booking.html", {"form": form})
def view_bookings(request):
    bookings = Booking.objects.all()
    return render(request, "view_bookings.html", {"bookings": bookings})


# =========================
# UPLOAD DATA
# =========================
def upload_data(request):
    preview = None
    message = ""
    labels = []
    prices = []

    if request.method == "POST":
        file = request.FILES.get("file")

        if not file:
            return render(request, "upload.html", {"message": "No file selected!"})

        if file.name.endswith(".csv"):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        df["departure_date"] = pd.to_datetime(df["departure_date"])
        df["booking_date"] = pd.to_datetime(df["booking_date"])
        df["days_before"] = (df["departure_date"] - df["booking_date"]).dt.days

        objects = [
            FlightData(
                airline=row["airline"],
                route=row["route"],
                departure_date=row["departure_date"],
                booking_date=row["booking_date"],
                price=row["price"]
            )
            for _, row in df.iterrows()
        ]

        FlightData.objects.bulk_create(objects)

        train_model(df)

        preview = df.head(5).to_dict(orient="records")
        labels = df["route"].tolist()
        prices = df["price"].tolist()

        message = "✅ File uploaded, data saved, and model trained!"

    return render(request, "upload.html", {
        "message": message,
        "preview": preview,
        "labels": json.dumps(labels),
        "prices": json.dumps(prices),
    })


# =========================
# PREDICTION
# =========================
def predict(request):
    result = None

    airlines = FlightData.objects.values_list('airline', flat=True).distinct()
    routes = FlightData.objects.values_list('route', flat=True).distinct()

    if request.method == "POST":
        airline = request.POST.get("airline")
        route = request.POST.get("route")
        departure_date = request.POST.get("departure_date")
        booking_date = request.POST.get("booking_date")

        if departure_date and booking_date:
            dep = datetime.strptime(departure_date, "%Y-%m-%d")
            book = datetime.strptime(booking_date, "%Y-%m-%d")

            days = max((dep - book).days, 0)

            base_price = get_base_price(airline, route)

            if days > 30:
                multiplier = 0.8
                insight = "Best time to book!"
            elif days > 14:
                multiplier = 1.0
                insight = "Good time to book."
            elif days > 7:
                multiplier = 1.2
                insight = "Prices increasing."
            else:
                multiplier = 1.5
                insight = "Late booking - expensive."

            price = round(base_price * multiplier, 2)

            result = {
                "airline": airline,
                "route": route,
                "days": days,
                "price": price,
                "insight": insight
            }

    return render(request, "prediction.html", {
        "result": result,
        "airlines": airlines,
        "routes": routes
    })


# =========================
# EXPORT PDF
# =========================
def export_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="report.pdf"'

    p = canvas.Canvas(response)

    y = 800
    for flight in FlightData.objects.all():
        p.drawString(50, y, f"{flight.airline} | {flight.route} | K{flight.price}")
        y -= 20

    p.save()
    return response


# =========================
# EXPORT EXCEL
# =========================
def export_excel(request):
    flights = FlightData.objects.all().values(
        'airline', 'route', 'price', 'departure_date'
    )

    df = pd.DataFrame(list(flights))

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="flights_report.xlsx"'

    df.to_excel(response, index=False)

    return response