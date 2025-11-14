from datetime import time

from django.db.models import TextChoices


class DoctorShiftStatus(TextChoices):
    NOT_STARTED = 'not_started', 'Не начата'
    AT_WORK = 'at_work', 'На работе'
    ENDED = 'ended', 'Завершена'
    DAY_OFF = 'day_off', 'Выходной'

class TransactionType(TextChoices):
    APPOINTMENT_PAYMENT = 'appointment_payment', 'Оплата записи на приём'
    APPOINTMENT_REFUND = 'appointment_refund', 'Возврат за запись'
    BALANCE_TOP_UP = 'balance_top_up', 'Пополнение баланса'

class AppointmentStatus(TextChoices):
    PLANNED = 'planned', 'Запланировано'
    IN_PROGRESS = 'acceptance_in_progress', 'Идёт приём'
    COMPLETED = 'completed', 'Завершена'
    PATIENT_NO_SHOW = 'patient_no_show', 'Неявка пациента'
    CANCELED_BY_PATIENT = 'canceled_by_the_patient', 'Отменена пациентом'
    CANCELED_BY_ORG = 'canceled_by_organization', 'Отменена организацией'

class ClinicWorkHours:
    WORK_START = time(9, 0)
    WORK_END = time(18, 0)
    LUNCH_START = time(12, 0)
    LUNCH_END = time(13, 0)

