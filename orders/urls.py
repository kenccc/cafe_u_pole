from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("staff/", views.staff_dashboard, name="staff_dashboard"),
    path('table/<int:table_id>/', views.table_view, name='table_view'),
    path('table/<int:table_id>/orders_json/', views.table_orders_json, name='table_orders_json'),
    path("order/<int:order_id>/accept/", views.accept_order, name="accept_order"),
    path("order/<int:order_id>/reject/", views.reject_order, name="reject_order"),
    path("order/<int:order_id>/complete/", views.complete_order, name="complete_order"),
    path('staff/orders_json/', views.staff_orders_json, name='staff_orders_json'),
    path("staff/register/", views.register_staff, name="register_staff"),
    path("table/add/", views.add_table, name="add_table"),
    path("table/<int:table_id>/remove/", views.remove_table, name="remove_table"),
    path("manage_drinks/", views.manage_drinks, name="manage_drinks"),
    path("remove_drink/<int:drinktype_id>/", views.remove_drink, name="remove_drink"),
    path("manage_drinks_json/", views.manage_drinks_json, name="manage_drinks_json"),
    path('add_drink/', views.add_drink, name='add_drink'),
    path("drinks_for_table_json/", views.drinks_for_table_json, name="drinks_for_table_json"),

]
