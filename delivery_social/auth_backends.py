from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

class EmailOrPhoneOrUsernameBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        
        try:
            # Check username, email, or phone number
            user = UserModel.objects.filter(
                Q(username__iexact=username) |
                Q(email__iexact=username) |
                Q(phone_number=username)
            ).first()
            
            if user and user.check_password(password):
                return user
        except Exception:
            return None
        return None
