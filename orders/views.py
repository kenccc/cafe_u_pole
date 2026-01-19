from django.shortcuts import render, get_object_or_404, redirect
from .models import Table, DrinkType, Order, Drink
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Order, OrderStatus
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import login
from django.views.decorators.http import require_http_methods
import json
from django.urls import reverse

def table_view(request, table_id):
    table = get_object_or_404(Table, id=table_id)

    orders = Order.objects.filter(table=table).order_by("-created_at")
    for order in orders:
        order.update_status()
        order.save()

    if request.method == "POST":
        drink_type_id = request.POST.get("drink_type")
        drink_type = get_object_or_404(DrinkType, id=drink_type_id)

        Order.objects.create(
            table=table,
            drink_type=drink_type
        )
        return redirect("table_view", table_id=table.id)

    drink_types = DrinkType.objects.all()

    return render(request, "orders/table.html", {
        "table": table,
        "drink_types": drink_types,
        "orders": orders
    })

def staff_dashboard(request):
    tables = Table.objects.all()
    tables_with_url = []

    for table in tables:
        full_url = request.build_absolute_uri(reverse('table_view', args=[table.id]))
        tables_with_url.append({
            'number': table.number,
            'id': table.id,
            'url': full_url,  
        })

    return render(request, "orders/staff.html", {
        'tables': tables_with_url,
    })
from django.views.decorators.http import require_POST

@login_required
def register_staff(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect("staff_dashboard")
    else:
        form = UserCreationForm()

    return render(request, "registration/register.html", {"form": form})
def home(request):
    tables = Table.objects.all().order_by("number")
    return render(request, "home.html", {"tables": tables})

@login_required
@require_POST
def accept_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.status == OrderStatus.CREATED:
        order.status = OrderStatus.ACCEPTED
        order.accepted_at = timezone.now()
        order.save()
    return redirect("staff_dashboard")

@login_required
@require_POST
def reject_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.status == OrderStatus.CREATED:
        order.status = OrderStatus.REJECTED
        order.save()
    return redirect("staff_dashboard")

@login_required
@require_POST
def complete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.status == OrderStatus.ACCEPTED:
        order.status = OrderStatus.COMPLETED
        order.completed_at = timezone.now()
        order.save()
    return redirect("staff_dashboard")
from django.http import JsonResponse

def table_orders_json(request, table_id):
    table = get_object_or_404(Table, id=table_id)
    orders = Order.objects.filter(table=table).order_by("-created_at")
    for order in orders:
        order.update_status()
        order.save()

    data = [
        {
            "id": order.id,
            "drink": f"{order.drink_type.drink.name} - {order.drink_type.name}",
            "status": order.status
        } for order in orders
    ]
    return JsonResponse({"orders": data})
@login_required
def staff_orders_json(request):
    orders = Order.objects.all().order_by("-created_at")

    for order in orders:
        order.update_status()
        order.save()

    data = [
        {
            "id": order.id,
            "table_number": order.table.number,
            "drink": f"{order.drink_type.drink.name} - {order.drink_type.name}",
            "status": order.status
        }
        for order in orders
    ]

    return JsonResponse({"orders": data})
@login_required
def add_table(request):
    if request.method == "POST":
        number = request.POST.get("number")
        if number:
            number = int(number)
            if not Table.objects.filter(number=number).exists():
                Table.objects.create(number=number)
                messages.success(request, f"Table {number} added.")
            else:
                messages.error(request, f"Table {number} already exists.")
        return redirect("staff_dashboard")
    return redirect("staff_dashboard")


@login_required
def remove_table(request, table_id):
    table = Table.objects.filter(id=table_id).first()
    if table:
        table.delete()
        messages.success(request, f"Table {table.number} removed.")
    else:
        messages.error(request, "Table not found.")
    return redirect("staff_dashboard")

@login_required
def manage_drinks(request):
    if request.method == "POST":
      
        name = request.POST.get("name")
        type_name = request.POST.get("type_name")
        if name and type_name:
            drink = Drink.objects.create(name=name)
            DrinkType.objects.create(drink=drink, name=type_name)
        return JsonResponse({"success": True})

    
    drinks = Drink.objects.all().prefetch_related("drinktype_set")
    return render(request, "orders/manage_drinks.html", {"drinks": drinks})

def manage_drinks_json(request):
    drinks = Drink.objects.all().prefetch_related("drinktype_set")
    data = [
        {
            "id": drink.id,
            "name": drink.name,
            "types": [{"id": dt.id, "name": dt.name} for dt in drink.drinktype_set.all()]
        }
        for drink in drinks
    ]
    return JsonResponse({"drinks": data})

@login_required
def remove_drink(request, drinktype_id):
    if request.method == "POST":
        try:
            drink_type = DrinkType.objects.get(id=drinktype_id)
            drink_type.delete()
            return JsonResponse({"success": True})
        except DrinkType.DoesNotExist:
            return JsonResponse({"success": False, "error": "DrinkType does not exist"})
    return JsonResponse({"success": False, "error": "Invalid request"})
@login_required
@require_POST
def add_drink(request):
    name = request.POST.get("name").strip()
    type_name = request.POST.get("type_name").strip()

    if not name or not type_name:
        return JsonResponse({"error": "Missing fields"}, status=400)

   
    drink, _ = Drink.objects.get_or_create(name=name)
    
    dt, _ = DrinkType.objects.get_or_create(drink=drink, name=type_name)

    return JsonResponse({
        "success": True,
        "drink": f"{drink.name} - {dt.name}"
    })


@login_required
def drinks_for_table_json(request):
    data = []

    for dt in DrinkType.objects.select_related("drink").all():
        data.append({
            "id": dt.id,
            "name": f"{dt.drink.name} - {dt.name}"
        })

    return JsonResponse({"drinks": data})
