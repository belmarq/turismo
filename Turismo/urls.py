
from django.contrib import admin
from django.urls import path
from django.urls import include
from django.contrib.auth.views import LoginView, LogoutView

#from members import views
#from ..members import views
#import members.views
from members import views
from django.views.generic import RedirectView

from django.contrib.auth import views as auth_views
from rest_framework_simplejwt.views import (
   TokenObtainPairView,
   TokenRefreshView,
)
from members.views import CustomTokenObtainPairView

"""path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    #path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    #path('accounts/logout/', members.views.cerrarSesion, name='logout'),
    path('turismo/', include('members.urls')),
    path('', members.views.home, name='home'),"""

urlpatterns = [
    path('admin/', admin.site.urls),
    #path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),  # Utiliza la vista personalizada
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/', include('members.urls')),  # Rutas de la aplicación principal    
    path('inicio-sesion/', LoginView.as_view(), name='login'),  # Nueva vista de inicio de sesión
    path('', views.Inicio.as_view(), name='home'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    #path('access-denied/', views.AccessDenied.as_view(), name='access-denied'),
    #path('api/', RedirectView.as_view(url='/api/access-denied/')),
]