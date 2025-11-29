# ============================================================
# IMPORTS
# ============================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q, Value, F
from django.db.models.functions import Concat, Lower
from django.urls import reverse
from datetime import date, datetime, timedelta
from .models import Medico


# Modelos
from .models import Cita, Profile, Paciente, Medico

# Formularios
from .forms import (
    ClientRegisterForm,
    PerfilForm,
    ProfilePictureForm
)


# ============================================================
# LOGIN
# ============================================================

def login_request(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.info(request, f"Iniciaste sesión como: {user.username}.")
            return redirect("panel")
        else:
            messages.error(request, "Usuario o contraseña inválidos.")
    else:
        form = AuthenticationForm()

    return render(request, "login/login.html", {"form": form})


# ============================================================
# LOGOUT
# ============================================================

def logout_request(request):
    logout(request)
    messages.info(request, "Has cerrado sesión exitosamente.")
    return redirect("login_request")


# ============================================================
# HOME
# ============================================================

def home(request):
    return render(request, "home.html")


# ============================================================
# REGISTRO
# ============================================================

def registro(request):
    if request.method == "POST":
        form = ClientRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Cuenta creada correctamente. Ahora puedes iniciar sesión.")
            return redirect("login_request")
    else:
        form = ClientRegisterForm()

    return render(request, "login/registro.html", {"form": form})


# ============================================================
# INICIO ASISTENTE
# ============================================================

@login_required
def inicio(request):
    citas_hoy = Cita.objects.filter(fecha=date.today()).order_by('hora')
    return render(request, "login/inicio.html", {"citas_hoy": citas_hoy})


# ============================================================
# REGISTRO DE CITAS
# ============================================================
@login_required
def citas(request):

    paciente_id = request.GET.get("paciente")
    paciente_auto = None

    if paciente_id:
        paciente_auto = Paciente.objects.filter(id=paciente_id).first()

    medicos = Medico.objects.all()

    if request.method == 'POST':
        nombres = request.POST.get('nombres')
        apellidos = request.POST.get('apellidos')
        edad = request.POST.get('edad')
        dni = request.POST.get('dni')
        celular = request.POST.get('celular')
        direccion = request.POST.get('direccion')
        motivo = request.POST.get('motivo')
        sintomas = request.POST.get('sintomas')
        tiempo_enfermedad = request.POST.get('tiempo_enfermedad')
        antecedentes = request.POST.get('antecedentes')
        fecha = request.POST.get('fecha')
        hora = request.POST.get('hora')
        medico_id = request.POST.get("medico")

        # Validar médico
        try:
            medico_obj = Medico.objects.get(id=medico_id)
        except:
            messages.error(request, "Debes seleccionar un médico válido.")
            return redirect("citas")

        # Crear o encontrar paciente
        paciente, created = Paciente.objects.get_or_create(
            dni=dni,
            defaults={
                'nombres': nombres,
                'apellidos': apellidos,
                'edad': edad,
                'celular': celular,
                'direccion': direccion,
            }
        )

        # ❗ VALIDACIÓN 1: Paciente ya tiene cita ese día
        if Cita.objects.filter(paciente=paciente, fecha=fecha).exists():
            messages.error(request, f"El paciente {paciente.nombres} ya tiene una cita registrada hoy.")
            return redirect("citas")

        # ❗ VALIDACIÓN 2: Médico ya tiene una cita en esa fecha y hora
        if Cita.objects.filter(medico_id=medico_id, fecha=fecha, hora=hora).exists():
            messages.error(
                request, 
                f"⚠️ El médico ya tiene una cita a las {hora} el día {fecha}."
            )
            return redirect("citas")

        # Guardar cita
        Cita.objects.create(
            paciente=paciente,
            fecha=fecha,
            hora=hora,
            motivo=motivo,
            sintomas=sintomas,
            tiempo_enfermedad=tiempo_enfermedad,
            antecedentes=antecedentes,
            creado_por=request.user,
            medico=medico_obj
        )

        messages.success(request, "✔️ Cita registrada correctamente.")
        return redirect("citas_list")

    citas_list = Cita.objects.select_related('paciente').order_by('-fecha', '-hora')

    return render(request, "login/citas.html", {
        "citas": citas_list,
        "paciente_auto": paciente_auto,
        "medicos": medicos,
    })


# ============================================================
# PANEL
# ============================================================

@login_required
def panel(request):
    hoy = date.today()

    return render(request, "login/panel.html", {
        "citas_hoy": Cita.objects.filter(fecha=hoy).count(),
        "total_citas": Cita.objects.count(),
        "en_espera": Cita.objects.filter(estado="En espera").count(),
        "atendidas": Cita.objects.filter(estado="Atendida").count(),
        "canceladas": Cita.objects.filter(estado="Cancelada").count(),
        "total_pacientes": Paciente.objects.count(),
    })


# ============================================================
# PERFIL
# ============================================================

@login_required
def perfil(request):
    profile = request.user.profile  

    if request.method == "POST":
        form = PerfilForm(request.POST, instance=request.user)
        foto_form = ProfilePictureForm(request.POST, request.FILES, instance=profile)

        if form.is_valid() and foto_form.is_valid():
            form.save()
            foto_form.save()
            messages.success(request, "Perfil actualizado correctamente.")
            return redirect("perfil")

    else:
        form = PerfilForm(instance=request.user)
        foto_form = ProfilePictureForm(instance=profile)

    return render(request, "login/perfil.html", {
        "form": form,
        "foto_form": foto_form
    })

# ============================================================
# MÉDICOS
# ============================================================


# LISTA DE MÉDICOS
@login_required
def medico(request):
    medicos = Medico.objects.all()
    return render(request, "login/medico.html", {"medicos": medicos})


# AGREGAR MÉDICO
@login_required
def agregar_medico(request):

    if request.method == "POST":
        Medico.objects.create(
            nombres=request.POST.get("nombres"),
            apellidos=request.POST.get("apellidos"),
            especialidad=request.POST.get("especialidad"),
            cmp=request.POST.get("cmp"),
            celular=request.POST.get("celular"),
            correo=request.POST.get("correo"),
        )
        messages.success(request, "Médico registrado correctamente.")
        return redirect("medico")

    return render(request, "login/agregar_medico.html")


# EDITAR MÉDICO
@login_required
def editar_medico(request, id):
    medico = get_object_or_404(Medico, id=id)

    if request.method == "POST":
        medico.nombres = request.POST.get("nombres")
        medico.apellidos = request.POST.get("apellidos")
        medico.especialidad = request.POST.get("especialidad")
        medico.cmp = request.POST.get("cmp")
        medico.celular = request.POST.get("celular")
        medico.correo = request.POST.get("correo")
        medico.save()

        messages.success(request, "Médico actualizado correctamente.")
        return redirect("medico")

    return render(request, "login/editar_medico.html", {"medico": medico})



@login_required
def eliminar_medico(request, id):
    medico = get_object_or_404(Medico, id=id)
    medico.delete()
    messages.success(request, "Médico eliminado correctamente.")
    return redirect("medico")

# ============================================================
# PACIENTES
# ============================================================

@login_required
def paciente(request):
    buscar = request.GET.get("buscar", "")
    orden = request.GET.get("orden", "nombre_completo")

    pacientes = Paciente.objects.annotate(
        nombre_completo=Lower(
            Concat(F('nombres'), Value(' '), F('apellidos'))
        )
    ).order_by(orden)

    if buscar:
        pacientes = pacientes.filter(
            Q(nombres__icontains=buscar) |
            Q(apellidos__icontains=buscar) |
            Q(dni__icontains=buscar) |
            Q(celular__icontains=buscar) |
            Q(direccion__icontains=buscar)
        )

    return render(request, "login/paciente.html", {
        "pacientes": pacientes,
        "buscar": buscar,
        "orden": orden,
    })


@login_required
def editar_paciente(request, paciente_id):
    paciente = get_object_or_404(Paciente, id=paciente_id)

    if request.method == "POST":
        paciente.nombres = request.POST.get("nombres")
        paciente.apellidos = request.POST.get("apellidos")
        dni = request.POST.get("dni")

        if Paciente.objects.filter(dni=dni).exclude(id=paciente_id).exists():
            messages.error(request, "Este DNI ya está registrado por otro paciente.")
            return redirect("editar_paciente", paciente_id=paciente.id)

        paciente.dni = dni
        paciente.celular = request.POST.get("celular")
        paciente.direccion = request.POST.get("direccion")
        fecha_nacimiento = request.POST.get("fecha_nacimiento")

        if fecha_nacimiento:
            paciente.fecha_nacimiento = fecha_nacimiento

        paciente.save()

        messages.success(request, "El paciente ha sido actualizado correctamente.")
        return redirect("paciente")

    return render(request, "login/editar_paciente.html", {"paciente": paciente})


@login_required
def eliminar_paciente(request, paciente_id):
    get_object_or_404(Paciente, id=paciente_id).delete()
    messages.success(request, "El paciente ha sido eliminado correctamente.")
    return redirect("paciente")


# ============================================================
# RESERVA
# ============================================================

@login_required
def reserva(request):
    buscar = request.GET.get("buscar", "")
    pacientes = Paciente.objects.all()

    if buscar:
        pacientes = pacientes.filter(
            Q(nombres__icontains=buscar) |
            Q(apellidos__icontains=buscar) |
            Q(dni__icontains=buscar) |
            Q(celular__icontains=buscar) |
            Q(direccion__icontains=buscar)
        )

    return render(request, "login/reserva.html", {"pacientes": pacientes, "buscar": buscar})


# ============================================================
# REGISTRO PACIENTE
# ============================================================

@login_required
def registro_paciente(request):
    if request.method == "POST":
        dni = request.POST.get("dni")

        if Paciente.objects.filter(dni=dni).exists():
            messages.error(request, "Este DNI ya está registrado.")
            return redirect("registro_paciente")

        Paciente.objects.create(
            nombres=request.POST.get("nombres"),
            apellidos=request.POST.get("apellidos"),
            dni=dni,
            celular=request.POST.get("celular"),
            direccion=request.POST.get("direccion"),
            fecha_nacimiento=request.POST.get("fecha_nacimiento"),
        )

        messages.success(request, "Paciente registrado correctamente.")
        return redirect("registro_paciente")

    return render(request, "login/registro_paciente.html")


# ============================================================
# CALENDARIO
# ============================================================

@login_required
def calendario(request):
    return render(request, "login/calendario.html")


@login_required
def calendario_eventos(request):
    eventos = []
    citas = Cita.objects.select_related("paciente").all()

    for c in citas:
        if c.hora:
            dt_start = datetime.combine(c.fecha, c.hora)
            dt_end = dt_start + timedelta(minutes=30)
        else:
            dt_start = datetime.combine(c.fecha, datetime.min.time())
            dt_end = dt_start

        titulo = f"{c.paciente.nombres} {c.paciente.apellidos}" if c.paciente else "Paciente"

        try:
            url = reverse("cita_detalle", args=[c.id])
        except:
            url = ""

        color = "#36a2eb" if c.estado == "En espera" else "#ff6384" if c.estado == "Cancelada" else "#4caf50"

        eventos.append({
            "id": c.id,
            "title": titulo,
            "start": dt_start.isoformat(),
            "end": dt_end.isoformat(),
            "url": url,
            "backgroundColor": color,
            "textColor": "#ffffff",
        })

    return JsonResponse(eventos, safe=False)


# ============================================================
# CITAS LIST / CRUD
# ============================================================

@login_required
def citas_list(request):
    buscar = request.GET.get("buscar", "")

    # Base de citas
    citas = Cita.objects.select_related("paciente", "medico").order_by("-fecha", "-hora")

    # Si hay texto en el buscador → filtra
    if buscar:
        citas = citas.filter(
            Q(paciente__nombres__icontains=buscar) |
            Q(paciente__apellidos__icontains=buscar) |
            Q(medico__nombres__icontains=buscar) |
            Q(medico__apellidos__icontains=buscar)
        )

    return render(request, "login/citas_list.html", {"citas": citas, "buscar": buscar})

@login_required
def editar_cita(request, cita_id):
    cita = get_object_or_404(Cita, id=cita_id)
    medicos = Medico.objects.all()

    if request.method == "POST":

        # Datos POST
        medico_id = request.POST.get("medico")
        fecha = request.POST.get("fecha")
        hora = request.POST.get("hora")

        # ❗ VALIDACIÓN: evitar citas duplicadas
        existe = Cita.objects.filter(
            medico_id=medico_id,
            fecha=fecha,
            hora=hora
        ).exclude(id=cita_id).exists()

        if existe:
            messages.error(request, "⚠️ Ya existe una cita con este médico en esa fecha y hora.")
            return redirect("editar_cita", cita_id=cita_id)

        # Si no existe duplicado → actualizamos
        cita.motivo = request.POST.get("motivo")
        cita.sintomas = request.POST.get("sintomas")
        cita.tiempo_enfermedad = request.POST.get("tiempo_enfermedad")
        cita.antecedentes = request.POST.get("antecedentes")
        cita.fecha = fecha
        cita.hora = hora
        cita.medico_id = medico_id

        cita.save()

        messages.success(request, "✔️ La cita fue actualizada correctamente.")
        return redirect("citas_list")

    return render(request, "login/citas.html", {
        "cita": cita,
        "paciente_auto": cita.paciente,
        "medicos": medicos,
        "editando": True
    })


@login_required
def cancelar_cita(request, cita_id):
    cita = get_object_or_404(Cita, id=cita_id)
    cita.estado = "Cancelada"
    cita.save()

    messages.success(request, "La cita ha sido cancelada.")
    return redirect("citas_list")


@login_required
def atender_cita(request, cita_id):
    cita = get_object_or_404(Cita, id=cita_id)
    cita.estado = "Atendida"
    cita.save()

    messages.success(request, "La cita fue marcada como atendida.")
    return redirect("citas_list")

@login_required
def mensajes(request):
    citas = Cita.objects.select_related("paciente").order_by("-fecha")

    return render(request, "login/mensaje.html", {
        "citas": citas
    })

@login_required
def configuracion(request):
    return render(request, "login/configuracion.html")
