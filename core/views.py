import logging

from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, Task
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer, TaskSerializer

# Create your views here.

logger = logging.getLogger("core")


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    queryset = User.objects.all()
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        logger.info("Register attempt path=%s ip=%s", request.path, request.META.get("REMOTE_ADDR"))
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()  # this will now return the user
        refresh = RefreshToken.for_user(user)
        logger.info("User registered id=%s email=%s", user.id, user.email)
        return Response({
            "user": {
                "id": user.id,
                "email": user.email,
            },
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        })


class LoginView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        logger.info("Login attempt email=%s ip=%s", request.data.get("email"), request.META.get("REMOTE_ADDR"))
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        logger.info("Login success user_id=%s email=%s", user.id, user.email)
        return Response(
            {
                "user": UserSerializer(user).data,
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }
        )


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.id


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Task.objects.filter(user=self.request.user)
        # Optional: Filtering by status or due_date
        status_q = self.request.query_params.get("status")
        if status_q:
            qs = qs.filter(status=status_q)
        return qs


class TaskUpdateView(generics.RetrieveUpdateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    queryset = Task.objects.all()

    def get_object(self):
        obj = super().get_object()
        if obj.user_id != self.request.user.id:
            raise PermissionDenied("Not your task.")
        return obj

    # "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzU2MzcwNDAzLCJpYXQiOjE3NTYzNjY4MDMsImp0aSI6IjIzZGQyMDdlMjFkNTRjZmZiNGZlZTI2MTdhYThlMDQ2IiwidXNlcl9pZCI6IjQifQ.kfaYnslGiyy3OmIC6Qy3r6ALNGwgewmbxNKoC5Lnt4Q"
