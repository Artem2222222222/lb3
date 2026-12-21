from .base import *  # noqa: F401,F403

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Панель отладки подключается только в разработке: в prod её быть не должно.
INSTALLED_APPS += ["debug_toolbar"]  # noqa: F405
MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")  # noqa: F405
INTERNAL_IPS = ["127.0.0.1"]

# SQL-запросы в консоль. Включается точечно: для повседневной работы вывод слишком шумный,
# поэтому блок оставлен закомментированным — постоянное наблюдение удобнее в debug toolbar.
# LOGGING["loggers"]["django.db.backends"] = {  # noqa: F405
#     "handlers": ["console"],
#     "level": "DEBUG",
#     "propagate": False,
# }
