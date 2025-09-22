from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from django.http import JsonResponse
from functools import wraps
from rest_framework_simplejwt.tokens import RefreshToken

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import Token
from rest_framework.response import Response


def login_required(view_func):
    """
    Decorador personalizado para verificar la autenticación del usuario.
    """
    @authentication_classes([TokenAuthentication])
    @permission_classes([IsAuthenticated])
    def _wrapped_view(request, *args, **kwargs):
        # Si el usuario está autenticado, se permite el acceso a la vista
        return view_func(request, *args, **kwargs)

    return _wrapped_view




def jwt_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Obtén el token JWT de la solicitud
        token = request.META.get('HTTP_AUTHORIZATION', '').split('Bearer ')[-1]

        try:
            # Intenta validar el token
            Token(token)  # Esto lanzará una excepción si el token es inválido
        except TokenError:
            # Si el token es inválido, devuelve una respuesta de error
            return Response({'error': 'Token JWT inválido'}, status=401)

        # Si el token es válido, continúa con la vista original
        return view_func(request, *args, **kwargs)

    return _wrapped_view