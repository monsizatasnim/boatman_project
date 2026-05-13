from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class BoatmanProfile(models.Model):
    BOAT_TYPES = [
        ('small', 'ছোট নৌকা / Small Boat'),
        ('medium', 'মাঝারি নৌকা / Medium Boat'),
        ('large', 'বড় নৌকা / Large Boat'),
        ('ferry', 'ফেরি / Ferry'),
        ('fishing', 'মাছ ধরার নৌকা / Fishing Boat'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='boatman_profile')
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    phone = models.CharField(max_length=15)
    nid_number = models.CharField(max_length=20, blank=True)
    boat_name = models.CharField(max_length=100)
    boat_type = models.CharField(max_length=20, choices=BOAT_TYPES, default='small')
    boat_registration = models.CharField(max_length=50, blank=True)
    home_ghat = models.CharField(max_length=200)
    emergency_contact = models.CharField(max_length=15)
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    years_experience = models.IntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.boat_name}"

    def total_earnings(self):
        return sum(trip.fare for trip in self.user.trips.filter(status='completed'))

    def total_trips(self):
        return self.user.trips.filter(status='completed').count()


class Route(models.Model):
    name = models.CharField(max_length=200)
    name_bn = models.CharField(max_length=200, blank=True)
    start_point = models.CharField(max_length=200)
    end_point = models.CharField(max_length=200)
    distance_km = models.FloatField(default=0)
    estimated_time_minutes = models.IntegerField(default=0)
    base_fare = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.start_point} to {self.end_point}"


class Trip(models.Model):
    STATUS_CHOICES = [
        ('planned', 'পরিকল্পিত / Planned'),
        ('ongoing', 'চলমান / Ongoing'),
        ('completed', 'সম্পন্ন / Completed'),
        ('cancelled', 'বাতিল / Cancelled'),
    ]
    WEATHER_CONDITIONS = [
        ('sunny', 'রোদেলা / Sunny'),
        ('cloudy', 'মেঘলা / Cloudy'),
        ('rainy', 'বৃষ্টি / Rainy'),
        ('stormy', 'ঝড় / Stormy'),
        ('foggy', 'কুয়াশা / Foggy'),
    ]
    boatman = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trips')
    route = models.ForeignKey(Route, on_delete=models.SET_NULL, null=True, blank=True)
    custom_start = models.CharField(max_length=200, blank=True)
    custom_end = models.CharField(max_length=200, blank=True)
    passenger_count = models.IntegerField(default=0)
    fare = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    weather_condition = models.CharField(max_length=20, choices=WEATHER_CONDITIONS, default='sunny')
    notes = models.TextField(blank=True)
    cargo_weight_kg = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-departure_time']

    def __str__(self):
        return f"Trip by {self.boatman.username} on {self.departure_time.date()}"

    def get_start(self):
        return self.custom_start if self.custom_start else (self.route.start_point if self.route else "N/A")

    def get_end(self):
        return self.custom_end if self.custom_end else (self.route.end_point if self.route else "N/A")

    def duration_minutes(self):
        if self.arrival_time and self.departure_time:
            diff = self.arrival_time - self.departure_time
            return int(diff.total_seconds() / 60)
        return None


class MaintenanceLog(models.Model):
    MAINTENANCE_TYPES = [
        ('engine', 'ইঞ্জিন / Engine'),
        ('hull', 'নৌকার কাঠামো / Hull'),
        ('electrical', 'বৈদ্যুতিক / Electrical'),
        ('safety', 'নিরাপত্তা সরঞ্জাম / Safety Equipment'),
        ('painting', 'রং / Painting'),
        ('anchor', 'নোঙ্গর / Anchor'),
        ('general', 'সাধারণ / General'),
    ]
    boatman = models.ForeignKey(User, on_delete=models.CASCADE, related_name='maintenance_logs')
    maintenance_type = models.CharField(max_length=20, choices=MAINTENANCE_TYPES)
    description = models.TextField()
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date = models.DateField()
    mechanic_name = models.CharField(max_length=100, blank=True)
    next_maintenance_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to='maintenance/', blank=True, null=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.maintenance_type} - {self.date}"


class EmergencyAlert(models.Model):
    ALERT_TYPES = [
        ('sos', 'SOS জরুরি / SOS Emergency'),
        ('medical', 'চিকিৎসা / Medical'),
        ('weather', 'আবহাওয়া / Weather'),
        ('mechanical', 'যান্ত্রিক ত্রুটি / Mechanical'),
        ('accident', 'দুর্ঘটনা / Accident'),
    ]
    STATUS_CHOICES = [
        ('active', 'সক্রিয় / Active'),
        ('resolved', 'সমাধান / Resolved'),
        ('false_alarm', 'মিথ্যা সতর্কতা / False Alarm'),
    ]
    boatman = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    location = models.CharField(max_length=500, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.alert_type} - {self.boatman.username}"


class WeatherUpdate(models.Model):
    CONDITION_CHOICES = [
        ('safe', 'নিরাপদ / Safe'),
        ('caution', 'সতর্কতা / Caution'),
        ('danger', 'বিপদ / Danger'),
    ]
    region = models.CharField(max_length=200)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='safe')
    description = models.TextField()
    description_bn = models.TextField(blank=True)
    wind_speed_kmh = models.FloatField(default=0)
    wave_height_m = models.FloatField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.region} - {self.condition}"


class Announcement(models.Model):
    title = models.CharField(max_length=200)
    title_bn = models.CharField(max_length=200, blank=True)
    content = models.TextField()
    content_bn = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    priority = models.IntegerField(default=0)

    class Meta:
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return self.title
