from django.contrib import admin
from .models import BoatmanProfile, Trip, Route, MaintenanceLog, EmergencyAlert, WeatherUpdate, Announcement


@admin.register(BoatmanProfile)
class BoatmanProfileAdmin(admin.ModelAdmin):
    list_display = ["user","boat_name","boat_type","phone","home_ghat","is_verified"]
    list_filter = ["boat_type","is_verified"]
    search_fields = ["user__username","boat_name","phone"]
    list_editable = ["is_verified"]


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ["boatman","get_start","get_end","departure_time","passenger_count","fare","status"]
    list_filter = ["status","weather_condition"]
    search_fields = ["boatman__username"]
    date_hierarchy = "departure_time"


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ["name","start_point","end_point","distance_km","base_fare","is_active"]
    list_editable = ["is_active","base_fare"]


@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = ["boatman","maintenance_type","date","cost","next_maintenance_date"]
    list_filter = ["maintenance_type"]
    date_hierarchy = "date"


@admin.register(EmergencyAlert)
class EmergencyAlertAdmin(admin.ModelAdmin):
    list_display = ["boatman","alert_type","status","created_at"]
    list_filter = ["alert_type","status"]
    list_editable = ["status"]


@admin.register(WeatherUpdate)
class WeatherUpdateAdmin(admin.ModelAdmin):
    list_display = ["region","condition","wind_speed_kmh","is_active","created_at"]
    list_editable = ["is_active","condition"]


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ["title","is_active","priority","created_at"]
    list_editable = ["is_active","priority"]
