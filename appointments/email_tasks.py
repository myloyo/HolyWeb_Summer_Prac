from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task
def send_protocol_email_task(patient_email, appointment_id):
    from appointments.models import Appointment
    appointment = Appointment.objects.get(id=appointment_id)

    subject = "Ваш протокол приёма"
    appointment_datetime = f"{appointment.date} {appointment.time_start.strftime('%H:%M')}"
    doctor_name = appointment.doctor.user.get_full_name()

    message = (
        f"Здравствуйте!\n\n"
        f"Ваша запись на {appointment_datetime} у врача {doctor_name} завершена.\n"
        f"Протокол отчета: {appointment.protocol}\n\n"
        f"Будьте здоровы!"
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [patient_email]
    )


@shared_task
def send_cancellation_email_task(patient_email, appointment_id):
    from appointments.models import Appointment
    appointment = Appointment.objects.get(id=appointment_id)

    subject = "Отмена вашей записи"
    appointment_datetime = f"{appointment.date} {appointment.time_start.strftime('%H:%M')}"
    doctor_name = appointment.doctor.user.get_full_name()

    message = (
        f"Здравствуйте!\n\n"
        f"Ваша запись на {appointment_datetime} у врача {doctor_name} отменена.\n"
        f"Причина отмены: {appointment.cancel_reason}\n\n"
        f"Если есть вопросы, свяжитесь с нами."
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [patient_email]
    )
