from django.urls import path
from . import views

urlpatterns = [
    path('', views.stall_list, name='stall_list'),
    path('stall/<int:stall_id>/', views.stall_detail, name='stall_detail'),
    path('add-to-cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<str:item_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('remove-from-cart/<str:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('place-order/', views.place_order, name='place_order'),
    path('orders/', views.order_history, name='order_history'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('analytics/', views.analytics, name='food_analytics'),
]
