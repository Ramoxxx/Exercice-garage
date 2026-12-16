import { HttpErrorResponse } from '@angular/common/http';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AccountUser, AuthService } from './auth.service';

@Component({
  imports: [FormsModule],
  selector: 'app-account-page',
  styleUrl: './account-pages.css',
  templateUrl: './account-page.html',
})
export class AccountPage {
  user: AccountUser | null = null;
  displayName = '';
  email = '';
  newPassword = '';
  errorMessage = '';
  successMessage = '';
  isLoading = true;
  isSaving = false;

  constructor(
    private readonly auth: AuthService,
    private readonly router: Router,
  ) {
    this.loadAccount();
  }

  save(): void {
    this.errorMessage = '';
    this.successMessage = '';
    this.isSaving = true;
    const update: { display_name: string; email: string; password?: string } = {
      display_name: this.displayName,
      email: this.email,
    };
    if (this.newPassword) {
      update.password = this.newPassword;
    }

    this.auth.updateMyAccount(update).subscribe({
      next: (user) => {
        this.user = user;
        this.displayName = user.display_name;
        this.email = user.email;
        this.newPassword = '';
        this.successMessage = 'Ton compte a été mis à jour.';
        this.isSaving = false;
      },
      error: (error: unknown) => {
        this.errorMessage = this.errorText(error, 'Impossible de modifier le compte.');
        this.isSaving = false;
      },
    });
  }

  logout(): void {
    this.auth.logout().subscribe({
      next: () => void this.router.navigateByUrl('/login'),
      error: () => void this.router.navigateByUrl('/login'),
    });
  }

  private loadAccount(): void {
    this.auth.currentUser().subscribe({
      next: (user) => {
        this.user = user;
        this.displayName = user.display_name;
        this.email = user.email;
        this.isLoading = false;
      },
      error: (error: unknown) => {
        this.errorMessage = this.errorText(error, 'Impossible de charger ton compte.');
        this.isLoading = false;
      },
    });
  }

  private errorText(error: unknown, fallback: string): string {
    return error instanceof HttpErrorResponse && typeof error.error?.detail === 'string'
      ? error.error.detail
      : fallback;
  }
}
