import { Routes } from '@angular/router';
import { HomePage } from './app';
import { AccountPage } from './account-page';
import { adminGuard, signedInGuard } from './auth.guards';
import { LoginPage } from './login-page';
import { UserManagementPage } from './user-management-page';
import { WorkshopPage } from './workshop-page';

export const routes: Routes = [
  { path: '', component: HomePage },
  { path: 'login', component: LoginPage },
  { path: 'compte', component: AccountPage, canActivate: [signedInGuard] },
  { path: 'atelier', component: WorkshopPage, canActivate: [adminGuard] },
  {
    path: 'admin/utilisateurs',
    component: UserManagementPage,
    canActivate: [adminGuard],
  },
  { path: '**', redirectTo: '' },
];
