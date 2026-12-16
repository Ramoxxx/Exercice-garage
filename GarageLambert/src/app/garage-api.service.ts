import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

export type ReservationStatus = 'pending' | 'confirmed' | 'rejected' | 'cancelled';
export type ReservationStatusUpdate = Exclude<ReservationStatus, 'pending'>;

export interface AvailabilitySlot {
  time: string;
  available: boolean;
}

export interface AvailabilityResponse {
  service_id: string;
  appointment_date: string;
  slots: AvailabilitySlot[];
  message: string | null;
}

export interface ReservationRequest {
  service_id: string;
  appointment_date: string;
  time: string;
  first_name: string;
  last_name: string;
  phone: string;
  vehicle_make: string;
  vehicle_model: string;
}

export interface ReservationResponse extends Omit<ReservationRequest, 'time'> {
  id: string;
  service_name: string;
  price: number;
  duration_minutes: number;
  start_time: string;
  status: ReservationStatus;
  created_at: string;
}

@Injectable({ providedIn: 'root' })
export class GarageApiService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = 'http://127.0.0.1:8000/api';

  getAvailability(serviceId: string, appointmentDate: string): Observable<AvailabilityResponse> {
    const params = {
      service_id: serviceId,
      appointment_date: appointmentDate,
    };
    return this.http.get<AvailabilityResponse>(`${this.apiUrl}/availability`, { params });
  }

  createReservation(request: ReservationRequest): Observable<ReservationResponse> {
    return this.http.post<ReservationResponse>(`${this.apiUrl}/reservations`, request);
  }

  getReservations(): Observable<ReservationResponse[]> {
    return this.http.get<ReservationResponse[]>(`${this.apiUrl}/reservations`);
  }

  updateReservationStatus(
    id: string,
    status: ReservationStatusUpdate,
  ): Observable<ReservationResponse> {
    return this.http.patch<ReservationResponse>(`${this.apiUrl}/reservations/${id}/status`, {
      status,
    });
  }
}
