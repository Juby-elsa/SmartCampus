from django.contrib import admin
from .models import FoodStall, Category, MenuItem, TimeSlot, Order, OrderItem

@admin.register(FoodStall)
class FoodStallAdmin(admin.ModelAdmin):
    list_display = ('name', 'rating', 'is_active')
    search_fields = ('name',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    pass

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'stall', 'category', 'price', 'is_available')
    list_filter = ('stall', 'category', 'is_available')
    search_fields = ('name', 'stall__name')

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('start_time', 'end_time', 'max_orders')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'stall', 'time_slot', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'stall', 'time_slot')
    inlines = [OrderItemInline]
