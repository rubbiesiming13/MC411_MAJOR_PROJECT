from reportlab.pdfgen import canvas
from django.http import HttpResponse
from flights_app.models import FlightData

def export_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="report.pdf"'

    p = canvas.Canvas(response)

    y = 800
    for flight in FlightData.objects.all():
        p.drawString(50, y, f"{flight.airline} | {flight.route} | PGK {flight.price}")
        y -= 20

        # prevent overflow
        if y < 50:
            p.showPage()
            y = 800

    p.save()
    return response