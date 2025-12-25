from django.http import HttpResponse
from django.shortcuts import render
from orders.models import OrderItem
import csv
from django.contrib.auth.decorators import login_required
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
from users.decorators import require_roles

@require_roles('admin')
@login_required
def sales_csv(request):
    items = OrderItem.objects.select_related('medicine','order').all()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="sales_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Order','Medicine','Quantity','Price','Subtotal'])
    for it in items:
        writer.writerow([it.order.id, it.medicine.name if it.medicine else '', it.quantity, it.price, it.subtotal()])
    return response


@require_roles('admin')
@login_required
def index(request):
    return render(request, 'reports/index.html')


@require_roles('admin')
@login_required
def sales_pdf(request):
    items = OrderItem.objects.select_related('medicine','order').all()
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50
    p.setFont('Helvetica-Bold', 14)
    p.drawString(50, y, 'Sales Report')
    y -= 30
    p.setFont('Helvetica', 10)
    p.drawString(50, y, 'Order ID')
    p.drawString(120, y, 'Medicine')
    p.drawString(320, y, 'Qty')
    p.drawString(360, y, 'Price')
    p.drawString(420, y, 'Subtotal')
    y -= 20
    for it in items:
        if y < 50:
            p.showPage()
            y = height - 50
        p.drawString(50, y, str(it.order.id))
        p.drawString(120, y, (it.medicine.name if it.medicine else '')[:30])
        p.drawString(320, y, str(it.quantity))
        p.drawString(360, y, str(it.price))
        p.drawString(420, y, str(it.subtotal()))
        y -= 16

    p.showPage()
    p.save()
    buffer.seek(0)
    resp = HttpResponse(buffer, content_type='application/pdf')
    resp['Content-Disposition'] = 'attachment; filename="sales_report.pdf"'
    return resp
