import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';
import { HomePage } from './app';
import { GarageApiService, ReservationRequest, ReservationResponse } from './garage-api.service';

const serviceDetails: Record<string, { name: string; price: number; duration: number }> = {
  vidange: { name: 'Vidange & entretien courant', price: 89, duration: 60 },
  'entretien-complet': { name: 'Entretien complet', price: 179, duration: 120 },
  pneus: { name: 'Changement de pneus saisonnier', price: 49, duration: 30 },
  diagnostic: { name: 'Diagnostic', price: 45, duration: 45 },
};

function fakeReservation(request: ReservationRequest): ReservationResponse {
  const service = serviceDetails[request.service_id];
  const { time, ...reservationFields } = request;
  return {
    ...reservationFields,
    id: 'GL-TEST',
    service_name: service.name,
    price: service.price,
    duration_minutes: service.duration,
    start_time: time,
    status: service.duration > 60 ? 'pending' : 'confirmed',
    created_at: '2026-01-01T10:00:00',
  };
}

function createGarageApiStub() {
  return {
    getAvailability: (serviceId: string, appointmentDate: string) =>
      of({
        service_id: serviceId,
        appointment_date: appointmentDate,
        slots: (serviceId === 'pneus'
          ? ['08:00', '08:30', '09:00', '09:30', '10:00', '10:30']
          : ['08:00', '09:30', '11:00', '13:30', '15:00']
        ).map((time) => ({ time, available: true })),
        message: null,
      }),
    createReservation: (request: ReservationRequest) => of(fakeReservation(request)),
  };
}

describe('HomePage', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [HomePage],
      providers: [{ provide: GarageApiService, useValue: createGarageApiStub() }],
    }).compileComponents();
  });

  it('renders the public garage home page and links to the separate workshop route', () => {
    const fixture = TestBed.createComponent(HomePage);
    fixture.detectChanges();
    const compiled = fixture.nativeElement as HTMLElement;

    expect(compiled.querySelector('h1')?.textContent).toContain('CHROME.');
    expect(compiled.querySelectorAll('.service-card').length).toBe(4);
    expect(compiled.querySelector('.planning-trigger')?.getAttribute('href')).toBe('/atelier');
  });

  it('auto-confirms appointments that take one hour or less', () => {
    const home = TestBed.createComponent(HomePage).componentInstance;
    home.openBooking('vidange');
    home.selectedTime = '08:00';

    home.confirmBooking();

    expect(home.bookingStatus).toBe('confirmed');
    expect(home.bookingId).toBe('GL-TEST');
  });

  it('holds appointments longer than one hour for manual validation', () => {
    const home = TestBed.createComponent(HomePage).componentInstance;
    home.openBooking('entretien-complet');
    home.selectedTime = '08:00';

    home.confirmBooking();

    expect(home.bookingStatus).toBe('pending');
  });

  it('offers seasonal Saturday mornings for tyre appointments', () => {
    const home = TestBed.createComponent(HomePage).componentInstance;
    home.openBooking('pneus');

    expect(home.bookingDateOptions.length).toBeGreaterThan(0);
    for (const day of home.bookingDateOptions) {
      const date = new Date(`${day.value}T12:00:00`);
      expect(date.getDay()).toBe(6);
      expect([2, 3, 9, 10]).toContain(date.getMonth());
    }
    expect(home.availableTimes.every((time) => Number(time.slice(0, 2)) < 12)).toBe(true);
  });
});
