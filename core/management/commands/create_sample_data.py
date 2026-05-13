from django.core.management.base import BaseCommand
from core.models import Route, WeatherUpdate, Announcement


class Command(BaseCommand):
    help = "Create sample data"

    def handle(self, *args, **options):
        routes = [
            {"name": "সদরঘাট-কেরানীগঞ্জ", "start_point": "সদরঘাট", "end_point": "কেরানীগঞ্জ", "distance_km": 8.5, "base_fare": 30, "estimated_time_minutes": 45},
            {"name": "বাদামতলী-নারায়ণগঞ্জ", "start_point": "বাদামতলী", "end_point": "নারায়ণগঞ্জ", "distance_km": 25, "base_fare": 80, "estimated_time_minutes": 120},
            {"name": "সদরঘাট-চাঁদপুর", "start_point": "সদরঘাট", "end_point": "চাঁদপুর", "distance_km": 90, "base_fare": 250, "estimated_time_minutes": 300},
            {"name": "বরিশাল-ঢাকা", "start_point": "বরিশাল লঞ্চঘাট", "end_point": "সদরঘাট ঢাকা", "distance_km": 180, "base_fare": 400, "estimated_time_minutes": 480},
            {"name": "পাটুরিয়া-দৌলতদিয়া", "start_point": "পাটুরিয়া", "end_point": "দৌলতদিয়া", "distance_km": 2.5, "base_fare": 20, "estimated_time_minutes": 20},
            {"name": "শিমুলিয়া-বাংলাবাজার", "start_point": "শিমুলিয়া", "end_point": "বাংলাবাজার", "distance_km": 5, "base_fare": 15, "estimated_time_minutes": 35},
        ]
        for r in routes:
            obj, created = Route.objects.get_or_create(name=r["name"], defaults={**r, "is_active": True})
            if created:
                self.stdout.write(f"Created route: {obj.name}")

        WeatherUpdate.objects.get_or_create(
            region="ঢাকা বিভাগ",
            defaults={
                "condition": "safe", "description": "Clear skies, safe to sail",
                "description_bn": "আকাশ পরিষ্কার, নৌকা চালানো নিরাপদ।",
                "wind_speed_kmh": 15.0, "wave_height_m": 0.3, "is_active": True,
            },
        )
        Announcement.objects.get_or_create(
            title="নৌকা চালকদের স্বাগতম!",
            defaults={
                "title_bn": "নৌকা চালকদের স্বাগতম!",
                "content": "Welcome to Boatman Management System!",
                "content_bn": "নৌকা ব্যবস্থাপনা সিস্টেমে আপনাকে স্বাগতম! আপনার যাত্রা ও আয় এখানে সংরক্ষণ করুন।",
                "is_active": True, "priority": 10,
            },
        )
        self.stdout.write(self.style.SUCCESS("Sample data created successfully!"))
