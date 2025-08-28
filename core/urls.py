from django.urls import path

from .views import RegisterView, LoginView, TaskListCreateView, TaskUpdateView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("tasks/", TaskListCreateView.as_view(), name="task-list-create"),  # POST /api/tasks/  | GET /api/tasks/
    path("tasks/<int:pk>/", TaskUpdateView.as_view(), name="task-update"),  # PUT /api/tasks/{id}/
]
