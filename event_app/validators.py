from django.core.exceptions import ValidationError
import re


class PasswordStrengthValidator:

    def validate(self, password, user=None):

        if not re.search(r'[A-Z]', password):
            raise ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search(r'[^a-zA-Z0-9\s]', password):
            raise ValidationError(
                "Password must contain at least one special character."
            )

    def get_help_text(self):
        return "Password must contain an uppercase letter and a special character."