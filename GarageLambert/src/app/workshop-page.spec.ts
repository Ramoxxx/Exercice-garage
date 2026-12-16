import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';
import { GarageApiService, ReservationResponse, ReservationStatusUpdate } from './garage-api.service';
import { routes } from './app.routes';
import { adminGuard, signedInGuard } from './auth.guards';
import { WorkshopPage } from './workshop-page';

const pendingReservation: ReservationResponse = {
  id: 'GL-PENDING',
  service_id: 'entretien-complet',
  service_name: 'Entretien complet',
  price: 179,
  duration_minutes: 120,
  appointment_date: '2027-03-08',
  start_time: '08:00',
  first_name: 'Camille',
  last_name: 'Demo',
  phone: '0812345678',
  vehicle_make: 'Volvo',
  vehicle_model: '240',
  status: 'pending',
  created_at: '2026-01-01T10:00:00',
};

function createGarageApiStub() {
  return {
    getReservations: () => of([pendingReservation]),
    updateReservationStatus: (id: string, status: ReservationStatusUpdate) =>
      of({ ...pendingReservation, id, status }),
  };
}

describe('WorkshopPage', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [WorkshopPage],
      providers: [{ provide: GarageApiService, useValue: createGarageApiStub() }],
    }).compileComponents();
  });

  it('is configured as a separate /atelier route', () => {
    const workshopRoute = routes.find((route) => route.path === 'atelier');
    const usersRoute = routes.find((route) => route.path === 'admin/utilisateurs');
    const accountRoute = routes.find((route) => route.path === 'compte');

    expect(workshopRoute?.component).toBe(WorkshopPage);
    expect(workshopRoute?.canActivate).toContain(adminGuard);
    expect(usersRoute?.canActivate).toContain(adminGuard);
    expect(accountRoute?.canActivate).toContain(signedInGuard);
  });

  it('renders persisted reservations in the standalone workshop interface', () => {
    const fixture = TestBed.createComponent(WorkshopPage);
    fixture.detectChanges();
    const compiled = fixture.nativeElement as HTMLElement;

    expect(compiled.querySelector('h1')?.textContent).toContain('Planning des rendez-vous');
    expect(compiled.querySelectorAll('.reservation-card').length).toBe(1);
    expect(compiled.querySelector('.client-name')?.textContent).toContain('Camille Demo');
  });

  it('updates a reservation through the API and refreshes the displayed status', () => {
    const page = TestBed.createComponent(WorkshopPage).componentInstance;

    page.updateStatus('GL-PENDING', 'confirmed');

    expect(page.reservations[0].status).toBe('confirmed');
    expect(page.confirmedCount).toBe(1);
    expect(page.pendingCount).toBe(0);
  });
});
