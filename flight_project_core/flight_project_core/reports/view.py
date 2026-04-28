import pandas as pd
from django.http import HttpResponse
from flights_app.models import FlightData
def export_excel(request):
    data = FlightData.objects.all().values()

    df = pd.DataFrame(data)

    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="report.xlsx"'

    df.to_excel(response, index=False)

    return response