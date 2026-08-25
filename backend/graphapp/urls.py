from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("stats/", views.stats),
    path("graph-sample/", views.sample_subgraph),
    path("students/", views.list_students),
    path("alumni/", views.list_alumni),
    path("companies/", views.list_companies),
    path("referral-candidates/", views.referral_candidates),
    path("referral-path/", views.shortest_referral_path),
    path("skill-gap/", views.skill_gap),
    path("interview-experiences/", views.interview_experiences),
]
