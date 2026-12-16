import { HttpErrorResponse } from '@angular/common/http';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  GarageApiService,
  ReservationRequest,
  ReservationStatus,
} from './garage-api.service';

interface GarageService {
  id: string;
  name: string;
  price: number;
  durationMinutes: number;
  description: string;
}

interface AppointmentDay {
  value: string;
  label: string;
}

@Component({
  imports: [FormsModule],
  selector: 'app-home',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class HomePage {
  readonly services: GarageService[] = [
    {
      id: 'vidange',
      name: 'Vidange & entretien courant',
      price: 89,
      durationMinutes: 60,
      description: 'Entretien courant et contrôles essentiels.',
    },
    {
      id: 'entretien-complet',
      name: 'Entretien complet',
      price: 179,
      durationMinutes: 120,
      description: 'Révision complète selon votre véhicule.',
    },
    {
      id: 'pneus',
      name: 'Changement de pneus saisonnier',
      price: 49,
      durationMinutes: 30,
      description: 'Créneaux dédiés pendant les périodes pneus.',
    },
    {
      id: 'diagnostic',
      name: 'Diagnostic',
      price: 45,
      durationMinutes: 45,
      description: 'Recherche de panne et premier bilan.',
    },
  ];

  isBookingOpen = false;
  bookingStep = 1;
  selectedServiceId = this.services[0].id;
  bookingDateOptions: AppointmentDay[] = [];
  selectedDate = '';
  selectedTime = '';
  availableTimes: string[] = [];
  availabilityMessage = '';
  isAvailabilityLoading = false;
  isBookingLoading = false;
  bookingError = '';
  firstName = '';
  lastName = '';
  phone = '';
  vehicleMake = '';
  vehicleModel = '';
  bookingId = '';
  bookingStatus: ReservationStatus = 'confirmed';

  constructor(private readonly garageApi: GarageApiService) {
    this.updateDateOptions();
  }

  get selectedService(): GarageService {
    return this.services.find((service) => service.id === this.selectedServiceId) ?? this.services[0];
  }

  get selectedDateLabel(): string {
    return this.bookingDateOptions.find((day) => day.value === this.selectedDate)?.label ?? '';
  }

  openBooking(serviceId?: string): void {
    if (serviceId && this.services.some((service) => service.id === serviceId)) {
      this.selectedServiceId = serviceId;
    }

    this.bookingStep = 1;
    this.selectedDate = '';
    this.selectedTime = '';
    this.firstName = '';
    this.lastName = '';
    this.phone = '';
    this.vehicleMake = '';
    this.vehicleModel = '';
    this.bookingId = '';
    this.bookingError = '';
    this.updateDateOptions();
    this.selectedDate = this.bookingDateOptions[0]?.value ?? '';
    this.isBookingOpen = true;
    this.loadAvailability();
  }

  closeBooking(): void {
    this.isBookingOpen = false;
  }

  selectService(serviceId: string): void {
    this.selectedServiceId = serviceId;
    this.selectedTime = '';
    this.updateDateOptions();
    this.selectedDate = this.bookingDateOptions[0]?.value ?? '';
    this.loadAvailability();
  }

  selectDate(date: string): void {
    this.selectedDate = date;
    this.selectedTime = '';
    this.loadAvailability();
  }

  goToCustomerDetails(): void {
    if (
      !this.isAvailabilityLoading &&
      this.selectedDate &&
      this.availableTimes.includes(this.selectedTime)
    ) {
      this.bookingStep = 2;
    }
  }

  returnToAvailability(): void {
    this.bookingStep = 1;
  }

  confirmBooking(): void {
    this.bookingError = '';
    this.isBookingLoading = true;
    const request: ReservationRequest = {
      service_id: this.selectedServiceId,
      appointment_date: this.selectedDate,
      time: this.selectedTime,
      first_name: this.firstName,
      last_name: this.lastName,
      phone: this.phone,
      vehicle_make: this.vehicleMake,
      vehicle_model: this.vehicleModel,
    };
    this.garageApi.createReservation(request).subscribe({
      next: (reservation) => {
        this.bookingId = reservation.id;
        this.bookingStatus = reservation.status;
        this.bookingStep = 3;
        this.isBookingLoading = false;
      },
      error: (error: unknown) => {
        this.bookingError = this.getErrorMessage(
          error,
          'Impossible de réserver ce créneau. Vérifie que le serveur API est lancé.',
        );
        this.isBookingLoading = false;
        this.loadAvailability(false);
      },
    });
  }

  private loadAvailability(clearBookingError = true): void {
    if (clearBookingError) {
      this.bookingError = '';
    }
    this.availabilityMessage = '';
    if (!this.selectedDate) {
      this.availableTimes = [];
      this.isAvailabilityLoading = false;
      return;
    }

    this.isAvailabilityLoading = true;
    this.garageApi.getAvailability(this.selectedServiceId, this.selectedDate).subscribe({
      next: (availability) => {
        this.availableTimes = availability.slots
          .filter((slot) => slot.available)
          .map((slot) => slot.time);
        this.availabilityMessage = availability.message ?? '';
        if (!this.availableTimes.includes(this.selectedTime)) {
          this.selectedTime = '';
        }
        this.isAvailabilityLoading = false;
      },
      error: (error: unknown) => {
        this.availableTimes = [];
        this.selectedTime = '';
        this.bookingError = this.getErrorMessage(
          error,
          'Impossible de charger les créneaux. Vérifie que le serveur API est lancé.',
        );
        this.isAvailabilityLoading = false;
      },
    });
  }

  private getErrorMessage(error: unknown, fallback: string): string {
    if (error instanceof HttpErrorResponse && typeof error.error?.detail === 'string') {
      return error.error.detail;
    }
    return fallback;
  }

  private updateDateOptions(): void {
    const today = new Date();
    const dates: AppointmentDay[] = [];
    const limit = this.selectedService.id === 'pneus' ? 370 : 21;

    for (let offset = 1; offset <= limit && dates.length < 5; offset += 1) {
      const date = new Date(today.getFullYear(), today.getMonth(), today.getDate() + offset);
      const weekday = date.getDay();
      const isWeekday = weekday >= 1 && weekday <= 5;
      const isSeasonalSaturday =
        weekday === 6 && [2, 3, 9, 10].includes(date.getMonth());

      if (
        (this.selectedService.id === 'pneus' && isSeasonalSaturday) ||
        (this.selectedService.id !== 'pneus' && isWeekday)
      ) {
        dates.push({
          value: this.toLocalDateValue(date),
          label: new Intl.DateTimeFormat('fr-BE', {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
          }).format(date),
        });
      }
    }

    this.bookingDateOptions = dates;
  }

  private toLocalDateValue(date: Date): string {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
  }
}
