import smtplib
from django.conf import settings

try:
    server = smtplib.SMTP('smtp.gmail.com', 587, timeout=20)
    server.set_debuglevel(1)

    server.ehlo()
    server.starttls()
    server.ehlo()

    print("Username:", settings.EMAIL_HOST_USER)
    print("Password loaded:", bool(settings.EMAIL_HOST_PASSWORD))
    print("Password length:", len(settings.EMAIL_HOST_PASSWORD))

    result = server.login(
        settings.EMAIL_HOST_USER,
        settings.EMAIL_HOST_PASSWORD
    )

    print("Authentication successful:", result)

except Exception as e:
    print("Authentication failed:", repr(e))

finally:
    try:
        server.quit()
    except Exception:
        pass