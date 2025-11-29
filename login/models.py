from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

# ----------------------------
# PERFIL (solo para el asistente)
# ----------------------------
class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    profile_image = models.ImageField(upload_to='profiles/', null=True, blank=True)

    def __str__(self):
        return self.user.username


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        try:
            instance.profile.save()
        except ObjectDoesNotExist:
            Profile.objects.create(user=instance)


# ----------------------------
# PACIENTE
# ----------------------------
class Paciente(models.Model):
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    dni = models.CharField(max_length=8, unique=True)
    celular = models.CharField(max_length=9, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def edad(self):
        from datetime import date
        if self.fecha_nacimiento:
            today = date.today()
            return today.year - self.fecha_nacimiento.year - (
                (today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
            )
        return None


# ----------------------------
# MÉDICO
# ----------------------------
class Medico(models.Model):
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    especialidad = models.CharField(max_length=100)
    cmp = models.CharField(max_length=20, unique=True)
    celular = models.CharField(max_length=9, blank=True, null=True)
    correo = models.EmailField(blank=True, null=True)

    def __str__(self):
        return f"Dr. {self.nombres} {self.apellidos} - {self.especialidad}"


# ----------------------------
# CITA  (AQUÍ VIENE EL CAMBIO)
# ----------------------------
class Cita(models.Model):
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, null=True, blank=True)

    # 👇👇👇 AQUI AGREGO EL CAMPO QUE TE FALTABA
    medico = models.ForeignKey(Medico, on_delete=models.SET_NULL, null=True, blank=True)

    fecha = models.DateField()
    hora = models.TimeField()
    motivo = models.TextField()
    sintomas = models.TextField(blank=True, null=True)
    tiempo_enfermedad = models.CharField(max_length=100, blank=True, null=True)
    antecedentes = models.TextField(blank=True, null=True)

    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    ESTADOS = [
        ('En espera', 'En espera'),
        ('Atendida', 'Atendida'),
        ('Cancelada', 'Cancelada'),
    ]
    estado = models.CharField(max_length=20, choices=ESTADOS, default='En espera')

    def __str__(self):
        return f"Cita de {self.paciente} - {self.fecha} {self.hora}"
