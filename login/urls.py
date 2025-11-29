from django.urls import path
from . import views  # Importamos todas las vistas desde views.py

urlpatterns = [

    # ---------------------------
    # AUTENTICACIÓN
    # ---------------------------
    path("login/", views.login_request, name="login_request"),
    path("registro/", views.registro, name="registro"),
    path("logout/", views.logout_request, name="logout"),

    # ---------------------------
    # PANEL PRINCIPAL
    # ---------------------------
    path("panel/", views.panel, name="panel"),

    # ---------------------------
    # PERFIL DE USUARIO
    # ---------------------------
    path("perfil/", views.perfil, name="perfil"),

    # ---------------------------
    # MÓDULO MÉDICOS
    path("medico/", views.medico, name="medico"),
    path("medico/agregar/", views.agregar_medico, name="agregar_medico"),
    path("medico/editar/<int:id>/", views.editar_medico, name="editar_medico"),
    path("medico/eliminar/<int:id>/", views.eliminar_medico, name="eliminar_medico"),

    # ---------------------------
    # MÓDULO PACIENTES
    # ---------------------------
    path("paciente/", views.paciente, name="paciente"),
    path("editar_paciente/<int:paciente_id>/", views.editar_paciente, name="editar_paciente"),
    path("eliminar_paciente/<int:paciente_id>/", views.eliminar_paciente, name="eliminar_paciente"),
    path("registrar_paciente/", views.registro_paciente, name="registro_paciente"),

    # ---------------------------
    # RESERVA DE CITAS
    # ---------------------------
    path("reserva/", views.reserva, name="reserva"),
    path("citas/", views.citas, name="citas"),

    # ---------------------------
    # CALENDARIO
    # ---------------------------
    path("calendario/", views.calendario, name="calendario"),
    path("calendario/eventos/", views.calendario_eventos, name="calendario_eventos"),

    # ---------------------------
    # GESTIÓN DE CITAS (NUEVO)
    # ---------------------------
    path("citas/lista/", views.citas_list, name="citas_list"),
    path("citas/editar/<int:cita_id>/", views.editar_cita, name="editar_cita"),
    path("citas/cancelar/<int:cita_id>/", views.cancelar_cita, name="cancelar_cita"),
    path("citas/atender/<int:cita_id>/", views.atender_cita, name="atender_cita"),

    path("mensajes/", views.mensajes, name="mensajes"),
    path("configuracion/", views.configuracion, name="configuracion"),

]

