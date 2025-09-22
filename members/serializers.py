from rest_framework import serializers
from drf_extra_fields.fields import Base64ImageField
'''from .models import TuModelo'''
from .models import PuntoTuristico,Usuarios,TipoUsuario,CategoriaTurismo,CategoriaEvento,Ubicaciones,Evento,Lugar,Dia,Multimedio,Calendario,Seguidores,Favoritos,Calificaciones,MultimedioEvento,PuntoFavorito,MultimedioPuntoTuristico,Actualizaciones,ActMultimedioEvento,actualizarUbicacion,ActMultimedioUbicacion
URL = "http://isc.itesca.edu.mx/api"


'''class TuModeloSerializer(serializers.ModelSerializer):
    class Meta:
        model = TuModelo
        fields = '__all__'''

class categoriaTurismoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaTurismo
        exclude = ('catturstatus',)

class multimedioPuntoSerializer(serializers.ModelSerializer):

    class Meta:
        model = MultimedioPuntoTuristico
        exclude = ('mmID','puntoID','mmStatus',)


class puntoTuristicoSerializer(serializers.ModelSerializer):
    puntoCatID = categoriaTurismoSerializer()
    url = serializers.SerializerMethodField()
    #multimedio = serializers.SerializerMethodField()
    class Meta:
        model = PuntoTuristico
        fields = '__all__'
    def get_url(self, obj):
        if obj.url:
            return f"{URL}{obj.url.url}"
        return None
    '''def get_multimedio(self, obj):
        multi_objects = MultimedioPuntoTuristico.objects.filter(puntoID=obj.id,mmStatus=1)
        multi_serializer = multimedioPuntoSerializer(multi_objects, many=True)
        return multi_serializer.data'''


class usuariosSerializer(serializers.ModelSerializer):
    imagen = Base64ImageField()
    class Meta:
        model = Usuarios
        fields = ['id', 'username', 'password', 'email', 'first_name', 'last_name', 'correo', 'imagen', 'telefono', 'tipoUsuarioID', 'usuarioStatus']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = Usuarios.objects.create_user(**validated_data)
        return user
    def get_imagen(self, obj):
        if obj.imagen:
            h = "hola"
            full_url = f"{URL}/{obj.imagen.url}"
            print(f"URL completa: {full_url}")
            return full_url
        return None 

class UpdateUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuarios
        fields = ('tipoUsuarioID', 'correo', 'imagen', 'telefono', 'genero', 'login','password')

    def update(self, instance, validated_data):
        password = validated_data.pop('password')
        if password:
            instance.set_password(password)
        instance = super().update(instance, validated_data)
        return instance

class tipoUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoUsuario
        fields = '__all__'



class categoriaEventoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaEvento
        exclude = ('cateventostatus',)

class ubicacionesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ubicaciones
        fields = '__all__'


class diaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dia
        fields = '__all__'

class calendarioSerializer(serializers.ModelSerializer):
    diaID = diaSerializer(many=False)
    class Meta:
        model = Calendario
        exclude = ('eventoID',)

class multimedioSerializer(serializers.ModelSerializer):
    mmPath = serializers.SerializerMethodField()
    class Meta:
        model = Multimedio
        exclude = ('mmID','ubicacionesID','mmStatus',)
    def get_mmPath(self, obj):
        if obj.mmPath:
            return f"{URL}/{obj.mmPath.url}"
        return None

class multimedio64Serializer(serializers.ModelSerializer):
    mmPath=Base64ImageField()
    class Meta:
        model = Multimedio
        exclude = ('ubicacionesID','mmStatus',)



class multimedioEventoSerializer(serializers.ModelSerializer):
    eventoID = serializers.PrimaryKeyRelatedField(queryset=Evento.objects.all(), many=False)
    mmID = serializers.PrimaryKeyRelatedField(queryset=Multimedio.objects.all(), many=False)
    class Meta:
        model = MultimedioEvento
        exclude = ('imagEventosID','eventoID')
    '''def get_mmID(self, obj):
        objeto = Multimedio.objects.filter(esImagen=1)
        serializer = multimedioSerializer(objeto, many=True)
        return serializer.data'''
    def to_representation(self, instance):
        representation = super(multimedioEventoSerializer, self).to_representation(instance)
        multimedio_objects = Multimedio.objects.filter(mmStatus=1, mmID=instance.mmID.mmID)
        multimedio_serializer = multimedioSerializer(multimedio_objects, many=True)
        representation['mmID'] = multimedio_serializer.data
        return representation

class eventoSerializer(serializers.ModelSerializer):
    ubicID = serializers.PrimaryKeyRelatedField(queryset=Ubicaciones.objects.all(), many=False)
    usuarioID = serializers.PrimaryKeyRelatedField(queryset=Usuarios.objects.all(), many=False)
    calendario = serializers.SerializerMethodField()
    catID = serializers.PrimaryKeyRelatedField(queryset=CategoriaEvento.objects.all(), many=False)

    class Meta:
        model = Evento
        fields = '__all__'
    def get_calendario(self, obj):
        calendario_objects = Calendario.objects.filter(eventoID=obj.eventoID)
        calendario_serializer = calendarioSerializer(calendario_objects, many=True)
        return calendario_serializer.data
    '''def get_multiEvento(self, obj):
        multi_objects = MultimedioEvento.objects.filter(eventoID=obj.eventoID)
        multi_serializer = multimedioEventoSerializer(multi_objects, many=True)
        return  multi_serializer.data'''

class eventoSerializer2(serializers.ModelSerializer):
    ubicID = ubicacionesSerializer()
    usuarioID = usuariosSerializer()
    calendario = serializers.SerializerMethodField()
    catID = categoriaEventoSerializer()

    class Meta:
        model = Evento
        fields = '__all__'
    def get_calendario(self, obj):
        calendario_objects = Calendario.objects.filter(eventoID=obj.eventoID, calendarioStatus=1)
        calendario_serializer = calendarioSerializer(calendario_objects, many=True)
        return calendario_serializer.data

class eventoSerializer2(serializers.ModelSerializer):
    ubicID = ubicacionesSerializer()
    usuarioID = usuariosSerializer()
    calendario = serializers.SerializerMethodField()
    catID = categoriaEventoSerializer()

    class Meta:
        model = Evento
        fields = '__all__'
    def get_calendario(self, obj):
        calendario_objects = Calendario.objects.filter(eventoID=obj.eventoID)
        calendario_serializer = calendarioSerializer(calendario_objects, many=True)
        return calendario_serializer.data


class lugarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lugar
        fields = '__all__'





class seguidoresSerializer(serializers.ModelSerializer):
    usuarioID = usuariosSerializer()
    class Meta:
        model = Seguidores
        fields = ('usuarioID',)

class seguidores2Serializer(serializers.ModelSerializer):
    usuarioDosID = usuariosSerializer()
    class Meta:
        model = Seguidores
        fields = ('usuarioDosID',)

class favoritosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favoritos
        fields = '__all__'

class calificacionesSerializer(serializers.ModelSerializer):
    usuarioID =  usuariosSerializer()
    #usuarioID = serializers.ReadOnlyField(source='usuarioID.username')
    class Meta:
        model = Calificaciones
        fields = '__all__'

class puntoFavoritoSerializer(serializers.ModelSerializer):
    puntoID = puntoTuristicoSerializer()
    class Meta:
        model = PuntoFavorito
        fields = ('puntoID',)

class actualizacionesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Actualizaciones
        fields = '__all__'

class actMultimedioEventoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActMultimedioEvento
        fields = '__all__'


class actUbicacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = actualizarUbicacion
        fields = '__all__'

class actMultimedioUbicacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActMultimedioUbicacion
        fields = '__all__'


