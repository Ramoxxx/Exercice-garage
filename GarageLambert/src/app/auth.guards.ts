import { CanActivateFn, Router } from '@angular/router';
import { inject } from '@angular/core';
import { catchError, map, of } from 'rxjs';
import { AuthService } from './auth.service';

export const signedInGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (!auth.token) {
    return router.createUrlTree(['/login']);
  }
  return auth.currentUser().pipe(
    map(() => true),
    catchError(() => of(router.createUrlTree(['/login']))),
  );
};

export const adminGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (!auth.token) {
    return router.createUrlTree(['/login']);
  }
  return auth.currentUser().pipe(
    map((user) => (user.role === 'admin' ? true : router.createUrlTree(['/compte']))),
    catchError(() => of(router.createUrlTree(['/login']))),
  );
};
