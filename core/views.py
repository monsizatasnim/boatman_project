from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta
from .models import (BoatmanProfile, Trip, MaintenanceLog, EmergencyAlert,
                     WeatherUpdate, Route, Announcement)
from .forms import (BoatmanRegistrationForm, TripForm, MaintenanceForm,
                    EmergencyAlertForm, ProfileUpdateForm)
import json


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    weather_alerts = WeatherUpdate.objects.filter(is_active=True, condition="danger")[:3]
    announcements = Announcement.objects.filter(is_active=True)[:3]
    return render(request, "home.html", {"weather_alerts": weather_alerts, "announcements": announcements})


def set_language(request):
    lang = request.GET.get("lang", "bn")
    request.session["language"] = lang
    next_url = request.GET.get("next", "/")
    return redirect(next_url)


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = BoatmanRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
                first_name=form.cleaned_data.get("first_name", ""),
                last_name=form.cleaned_data.get("last_name", ""),
            )
            profile = form.save(commit=False)
            profile.user = user
            profile.save()
            login(request, user)
            messages.success(request, "নিবন্ধন সফল হয়েছে! Registration Successful!")
            return redirect("dashboard")
        else:
            messages.error(request, "তথ্য সঠিক নয়। আবার চেষ্টা করুন।")
    else:
        form = BoatmanRegistrationForm()
    return render(request, "core/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"স্বাগতম, {user.get_full_name() or user.username}!")
            return redirect("dashboard")
        else:
            messages.error(request, "ভুল নাম বা পাসওয়ার্ড / Wrong username or password")
    return render(request, "registration/login.html")


def logout_view(request):
    logout(request)
    messages.info(request, "আপনি বের হয়ে গেছেন। / You have logged out.")
    return redirect("home")


@login_required
def dashboard(request):
    try:
        profile = request.user.boatman_profile
    except BoatmanProfile.DoesNotExist:
        return redirect("register")

    today = timezone.now().date()
    this_month = timezone.now().replace(day=1)
    total_trips = request.user.trips.filter(status="completed").count()
    today_trips = request.user.trips.filter(status="completed", departure_time__date=today).count()
    monthly_earnings = request.user.trips.filter(
        status="completed", departure_time__gte=this_month
    ).aggregate(total=Sum("fare"))["total"] or 0
    total_earnings = request.user.trips.filter(status="completed").aggregate(total=Sum("fare"))["total"] or 0
    recent_trips = request.user.trips.all()[:5]
    active_trip = request.user.trips.filter(status="ongoing").first()
    weather = WeatherUpdate.objects.filter(is_active=True).first()
    upcoming_maintenance = request.user.maintenance_logs.filter(
        next_maintenance_date__gte=today
    ).order_by("next_maintenance_date").first()

    chart_data = []
    for i in range(5, -1, -1):
        month_start = (timezone.now() - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        earning = request.user.trips.filter(
            status="completed", departure_time__gte=month_start, departure_time__lt=month_end
        ).aggregate(total=Sum("fare"))["total"] or 0
        chart_data.append({"month": month_start.strftime("%b %Y"), "earning": float(earning)})

    announcements = Announcement.objects.filter(is_active=True)[:3]
    context = {
        "profile": profile, "total_trips": total_trips, "today_trips": today_trips,
        "monthly_earnings": monthly_earnings, "total_earnings": total_earnings,
        "recent_trips": recent_trips, "active_trip": active_trip, "weather": weather,
        "upcoming_maintenance": upcoming_maintenance, "chart_data": json.dumps(chart_data),
        "announcements": announcements,
    }
    return render(request, "core/dashboard.html", context)


@login_required
def trip_list(request):
    trips = request.user.trips.all()
    status_filter = request.GET.get("status", "")
    if status_filter:
        trips = trips.filter(status=status_filter)
    stats = {
        "total": trips.count(),
        "completed": trips.filter(status="completed").count(),
        "ongoing": trips.filter(status="ongoing").count(),
        "planned": trips.filter(status="planned").count(),
        "total_earnings": trips.filter(status="completed").aggregate(Sum("fare"))["fare__sum"] or 0,
        "total_passengers": trips.filter(status="completed").aggregate(Sum("passenger_count"))["passenger_count__sum"] or 0,
    }
    return render(request, "core/trip_list.html", {"trips": trips, "stats": stats, "status_filter": status_filter})


@login_required
def trip_add(request):
    if request.method == "POST":
        form = TripForm(request.POST)
        if form.is_valid():
            trip = form.save(commit=False)
            trip.boatman = request.user
            trip.save()
            messages.success(request, "যাত্রা যুক্ত হয়েছে! Trip Added!")
            return redirect("trip_list")
    else:
        form = TripForm(initial={"departure_time": timezone.now().strftime("%Y-%m-%dT%H:%M")})
    routes = Route.objects.filter(is_active=True)
    return render(request, "core/trip_form.html", {"form": form, "routes": routes, "action": "add"})


@login_required
def trip_edit(request, pk):
    trip = get_object_or_404(Trip, pk=pk, boatman=request.user)
    if request.method == "POST":
        form = TripForm(request.POST, instance=trip)
        if form.is_valid():
            form.save()
            messages.success(request, "যাত্রা আপডেট হয়েছে!")
            return redirect("trip_list")
    else:
        form = TripForm(instance=trip)
    return render(request, "core/trip_form.html", {"form": form, "trip": trip, "action": "edit"})


@login_required
def trip_delete(request, pk):
    trip = get_object_or_404(Trip, pk=pk, boatman=request.user)
    if request.method == "POST":
        trip.delete()
        messages.success(request, "যাত্রা মুছে গেছে!")
    return redirect("trip_list")


@login_required
@require_POST
def trip_start(request, pk):
    trip = get_object_or_404(Trip, pk=pk, boatman=request.user)
    trip.status = "ongoing"
    trip.departure_time = timezone.now()
    trip.save()
    messages.success(request, "যাত্রা শুরু হয়েছে! Trip Started!")
    return redirect("dashboard")


@login_required
@require_POST
def trip_complete(request, pk):
    trip = get_object_or_404(Trip, pk=pk, boatman=request.user)
    trip.status = "completed"
    trip.arrival_time = timezone.now()
    trip.save()
    messages.success(request, "যাত্রা সম্পন্ন হয়েছে! Trip Completed!")
    return redirect("dashboard")


@login_required
def earnings(request):
    date_from = request.GET.get("from", "")
    date_to = request.GET.get("to", "")
    trips_query = request.user.trips.filter(status="completed")
    if date_from:
        trips_query = trips_query.filter(departure_time__date__gte=date_from)
    if date_to:
        trips_query = trips_query.filter(departure_time__date__lte=date_to)

    total_earnings = trips_query.aggregate(total=Sum("fare"))["total"] or 0
    total_trips = trips_query.count()
    total_passengers = trips_query.aggregate(total=Sum("passenger_count"))["total"] or 0
    avg_fare = trips_query.aggregate(avg=Avg("fare"))["avg"] or 0

    bn_months = ["জানুয়ারি","ফেব্রুয়ারি","মার্চ","এপ্রিল","মে","জুন",
                 "জুলাই","আগস্ট","সেপ্টেম্বর","অক্টোবর","নভেম্বর","ডিসেম্বর"]
    monthly_data = []
    for i in range(11, -1, -1):
        month_date = timezone.now() - timedelta(days=30 * i)
        month_start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_date.month == 12:
            month_end = month_date.replace(year=month_date.year + 1, month=1, day=1)
        else:
            month_end = month_date.replace(month=month_date.month + 1, day=1)
        month_trips = request.user.trips.filter(
            status="completed", departure_time__gte=month_start, departure_time__lt=month_end
        )
        month_earning = month_trips.aggregate(total=Sum("fare"))["total"] or 0
        monthly_data.append({
            "month": month_start.strftime("%b %Y"),
            "month_bn": bn_months[month_start.month - 1],
            "earning": float(month_earning),
            "trips": month_trips.count(),
        })

    today = timezone.now().date()
    today_earnings = request.user.trips.filter(
        status="completed", departure_time__date=today
    ).aggregate(total=Sum("fare"))["total"] or 0
    week_start = today - timedelta(days=today.weekday())
    week_earnings = request.user.trips.filter(
        status="completed", departure_time__date__gte=week_start
    ).aggregate(total=Sum("fare"))["total"] or 0
    recent_trips = trips_query.order_by("-departure_time")[:10]

    context = {
        "total_earnings": total_earnings, "total_trips": total_trips,
        "total_passengers": total_passengers, "avg_fare": avg_fare,
        "today_earnings": today_earnings, "week_earnings": week_earnings,
        "monthly_data": json.dumps(monthly_data), "monthly_data_list": monthly_data,
        "recent_trips": recent_trips, "date_from": date_from, "date_to": date_to,
    }
    return render(request, "core/earnings.html", context)


@login_required
def weather(request):
    weather_updates = WeatherUpdate.objects.filter(is_active=True)
    return render(request, "core/weather.html", {
        "weather_updates": weather_updates,
        "danger_count": weather_updates.filter(condition="danger").count(),
        "caution_count": weather_updates.filter(condition="caution").count(),
    })


@login_required
def emergency(request):
    if request.method == "POST":
        form = EmergencyAlertForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.boatman = request.user
            alert.save()
            messages.success(request, "জরুরি সংকেত পাঠানো হয়েছে! Emergency Alert Sent!")
            return redirect("emergency")
    else:
        form = EmergencyAlertForm()
    my_alerts = request.user.emergency_alerts.all()[:10]
    try:
        profile = request.user.boatman_profile
        emergency_contact = profile.emergency_contact
        emergency_contact_name = profile.emergency_contact_name
    except BoatmanProfile.DoesNotExist:
        emergency_contact = ""
        emergency_contact_name = ""
    return render(request, "core/emergency.html", {
        "form": form, "my_alerts": my_alerts,
        "emergency_contact": emergency_contact,
        "emergency_contact_name": emergency_contact_name,
    })


@login_required
def maintenance(request):
    if request.method == "POST":
        form = MaintenanceForm(request.POST, request.FILES)
        if form.is_valid():
            log = form.save(commit=False)
            log.boatman = request.user
            log.save()
            messages.success(request, "রক্ষণাবেক্ষণ লগ যুক্ত হয়েছে!")
            return redirect("maintenance")
    else:
        form = MaintenanceForm(initial={"date": timezone.now().date()})
    logs = request.user.maintenance_logs.all()
    total_cost = logs.aggregate(total=Sum("cost"))["total"] or 0
    today = timezone.now().date()
    upcoming = logs.filter(next_maintenance_date__gte=today).order_by("next_maintenance_date")[:5]
    overdue = logs.filter(next_maintenance_date__lt=today).exclude(
        next_maintenance_date=None).order_by("next_maintenance_date")[:5]
    return render(request, "core/maintenance.html", {
        "form": form, "logs": logs, "total_cost": total_cost,
        "upcoming": upcoming, "overdue": overdue, "logs_count": logs.count(),
    })


@login_required
def profile(request):
    try:
        boatman_profile = request.user.boatman_profile
    except BoatmanProfile.DoesNotExist:
        return redirect("register")
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=boatman_profile)
        if form.is_valid():
            request.user.first_name = form.cleaned_data.get("first_name", "")
            request.user.last_name = form.cleaned_data.get("last_name", "")
            request.user.save()
            form.save()
            messages.success(request, "প্রোফাইল আপডেট হয়েছে!")
            return redirect("profile")
    else:
        form = ProfileUpdateForm(
            instance=boatman_profile,
            initial={"first_name": request.user.first_name, "last_name": request.user.last_name},
        )
    total_trips = request.user.trips.filter(status="completed").count()
    total_earnings = request.user.trips.filter(status="completed").aggregate(total=Sum("fare"))["total"] or 0
    total_passengers = request.user.trips.filter(status="completed").aggregate(total=Sum("passenger_count"))["total"] or 0
    return render(request, "core/profile.html", {
        "form": form, "profile": boatman_profile,
        "total_trips": total_trips, "total_earnings": total_earnings,
        "total_passengers": total_passengers,
    })


@login_required
def resolve_alert(request, pk):
    alert = get_object_or_404(EmergencyAlert, pk=pk, boatman=request.user)
    alert.status = "resolved"
    alert.resolved_at = timezone.now()
    alert.save()
    messages.success(request, "সংকেত সমাধান হয়েছে!")
    return redirect("emergency")


def api_weather(request):
    data = list(WeatherUpdate.objects.filter(is_active=True).values(
        "region","condition","description_bn","wind_speed_kmh","wave_height_m"
    ))
    return JsonResponse({"weather": data})
