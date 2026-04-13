from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()


class EmailOrUsernameBackend(ModelBackend):
    """Authenticate using either email or username + password."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None

        # 1. Try email lookup
        try:
            user = User.objects.get(email__iexact=username)
        except User.DoesNotExist:
            user = None
        except User.MultipleObjectsReturned:
            # Duplicate emails — skip email lookup, fall through to username
            user = None

        # 2. Fall back to exact username lookup
        if user is None:
            try:
                user = User.objects.get(username__iexact=username)
            except User.DoesNotExist:
                return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
