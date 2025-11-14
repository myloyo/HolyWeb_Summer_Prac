import logging
from datetime import timedelta

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from appointments.models import Appointment
from clinic_project.enums import AppointmentStatus, DoctorShiftStatus, TransactionType
from transactions.models import Transaction
from users.models import DoctorShift

from .email_tasks import send_cancellation_email_task

logger = logging.getLogger(__name__)


@shared_task
def auto_cancel_unopened_shifts():
    now = timezone.now()
    one_hour_ago = now - timedelta(hours=1)
    logger.info(f"Запуск auto_cancel_unopened_shifts в {now} UTC")
    logger.info(f"Ищем смены до {one_hour_ago} UTC")

    shifts = DoctorShift.objects.filter(
        start_time__lte=one_hour_ago,
        status=DoctorShiftStatus.NOT_STARTED
    )
    logger.info(f"Найдено смен: {shifts.count()}")

    canceled_count = 0

    for shift in shifts:
        shift_date = shift.start_time.date()
        logger.info(f"Обработка смены {shift.id} от {shift.start_time} UTC")

        appointments = Appointment.objects.filter(
            doctor=shift.doctor,
            date=shift_date,
            time_start__lte=now.time(),
            status=AppointmentStatus.PLANNED
        )
        logger.info(f"Найдено записей для смены: {appointments.count()}")

        for appointment in appointments:
            logger.info(f"Отмена записи {appointment.id}")
            with transaction.atomic():
                appointment.status = AppointmentStatus.CANCELED_BY_ORG
                appointment.cancel_reason = "Врач не открыл смену"
                appointment.canceled_at = now
                appointment.save()

                patient_profile = appointment.user.patient_profile
                patient_profile.balance += appointment.service.price
                patient_profile.save()

                Transaction.objects.create(
                    user=appointment.user,
                    amount=appointment.service.price,
                    transaction_type=TransactionType.APPOINTMENT_REFUND,
                    reason=f"Возврат за отмену записи {appointment.id}"
                )

            send_cancellation_email_task.delay(
                appointment.user.email,
                appointment.id
            )
            canceled_count += 1

    logger.info(f"Отменено {canceled_count} записей, смен: {shifts.count()}")
