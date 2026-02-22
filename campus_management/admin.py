from django.contrib import admin
from .models import Block, Classroom

@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display = ('name', 'total_floors')
    search_fields = ('name',)

@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'block', 'capacity', 'room_type', 'is_available')
    list_filter = ('block', 'room_type', 'is_available')
    search_fields = ('room_number', 'block__name')
