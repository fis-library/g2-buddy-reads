"""
URL configuration for buddy_reads project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from buddy_reads.health import health, ready
from reads.controllers.buddy_read_controller import BuddyReadController
from reads.controllers.comment_controller import CommentController
from reads.controllers.participant_controller import ParticipantController
from reads.controllers.reaction_controller import ReactionController

buddy_read_router = DefaultRouter()
buddy_read_router.register(r"", BuddyReadController, basename = "buddy-read")

buddy_router = DefaultRouter()
buddy_router.register(r"participants", ParticipantController, basename = "participant")

comment_router = DefaultRouter()
comment_router.register(r"comments", CommentController, basename = "comment")

reaction_router = DefaultRouter()
reaction_router.register(r"reactions", ReactionController, basename = "reaction")

# Todo lo que está aquí está bajo /api/v1/buddy-reads/
api_v1 = [
    path("health", health, name="health"),
    path("ready", ready, name="ready"),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="schema"),
    path("docs", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("", include(buddy_read_router.urls)),
    path("<int:buddy_read_pk>/", include(buddy_router.urls)),
    path("<int:buddy_read_pk>/checkpoints/<int:checkpoint_pk>", include(comment_router.urls)),
    path("<int:buddy_read_pk>/checkpoints/<int:checkpoint_pk>/comments/<int:comment_pk>", include(reaction_router.urls))
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),
    path("api/v1/buddy-reads/", include(api_v1)),
]