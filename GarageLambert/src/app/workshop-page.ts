import { HttpErrorResponse } from '@angular/common/http';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  GarageApiService,
  ReservationResponse,
  ReservationStatus,
  ReservationStatusUpdate,
} from './garage-api.service';

@Component({
  imports: [FormsModule],
  selector: 'app-workshop-page',
  styleUrl: './workshop-page.css',
  templateUrl: './workshop-page.html',
})
export class WorkshopPage {
  reservations: ReservationResponse[] = [];
  isLoading = true;
  errorMessage = '';
  searchText = '';
  selectedDate = '';
  updatingReservationId = '';

  constructor(private readonly garageApi: GarageApiService) {
    this.loadReservations();
  }

  get pendingCount(): number {
    return this.reservations.filter((reservation) => reservation.status === 'pending').length;
  }

  get confirmedCount(): number {
    return this.reservations.filter((reservation) => reservation.status === 'confirmed').length;
  }

  get filteredReservations(): ReservationResponse[] {
    const query = this.searchText.trim().toLocaleLowerCase('fr');
    return this.reservations.filter((reservation) => {
      const matchesDate = !this.selectedDate || reservation.appointment_date === this.selectedDate;
      const searchableText = [
        reservation.first_name,
        reservation.last_name,
        reservation.phone,
        reservation.vehicle_make,
        reservation.vehicle_model,
        reservation.service_name,
        reservation.id,
      ]
        .join(' ')
        .toLocaleLowerCase('fr');
      return matchesDate && (!query || searchableText.includes(query));
    });
  }

  refresh(): void {
    this.loadReservations();
  }

  updateStatus(id: string, status: ReservationStatusUpdate): void {
    this.errorMessage = '';
    this.updatingReservationId = id;
    this.garageApi.updateReservationStatus(id, status).subscribe({
      next: (updatedReservation) => {
        this.reservations = this.reservations.map((reservation) =>
          reservation.id === id ? updatedReservation : reservation,
        );
        this.updatingReservationId = '';
      },
      error: (error: unknown) => {
        this.errorMessage = this.getErrorMessage(
          error,
          'Impossible de mettre à jour ce rendez-vous.',
        );
        this.updatingReservationId = '';
      },
    });
  }

  statusLabel(status: ReservationStatus): string {
    const labels: Record<ReservationStatus, string> = {
      pending: 'À valider',
      confirmed: 'Confirmé',
      rejected: 'Refusé',
      cancelled: 'Annulé',
    };
    return labels[status];
  }

  private loadReservations(): void {
    this.errorMessage = '';
    this.isLoading = true;
    this.garageApi.getReservations().subscribe({
      next: (reservations) => {
        this.reservations = reservations;
        this.isLoading = false;
      },
      error: (error: unknown) => {
        this.errorMessage = this.getErrorMessage(
          error,
          'Impossible de charger le planning. Vérifie que le serveur API est lancé.',
        );
        this.isLoading = false;
      },
    });
  }

  private getErrorMessage(error: unknown, fallback: string): string {
    if (error instanceof HttpErrorResponse && typeof error.error?.detail === 'string') {
      return error.error.detail;
    }
    return fallback;
  }
}
