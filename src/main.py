class Garage:
    def __init__(self):
        # ... existing code ...
        self.reservations = {}

    def reserve(self, client, vehicle, service, duration):
        # ... existing code ...
        if service == 'pneus':
            if duration > 30:
                # ... existing code ...
                if self.schedule_conflict(duration, vehicle):
                    # ... existing code ...
                    return "Appel reçu par Sophie"

        # ... existing code ...
        return "Réservation confirmée"

    def schedule_conflict(self, duration, vehicle):
        # ... existing code ...
        return False

    def update_reservation(self, reservation_id, status):
        # ... existing code ...
        pass

    def cancel_reservation(self, reservation_id):
        # ... existing code ...
        pass

    def get_reservation(self, reservation_id):
        # ... existing code ...
        return self.reservations.get(reservation_id)
