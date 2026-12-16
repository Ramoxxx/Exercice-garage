import { HttpErrorResponse } from '@angular/common/http';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from './auth.service';

@Component({
  imports: [FormsModule],
  selector: 'app-login-page',
  styleUrl: './account-pages.css',
  templateUrl: './login-page.html',
})
export class LoginPage {
  email = '';
  password = '';
  errorMessage = '';
  isLoading = false;

  constructor(
    private readonly auth: AuthService,
    private readonly router: Router,
  ) {}

  submit(): void {
    this.errorMessage = '';
    this.isLoading = true;
    this.auth.login(this.email, this.password).subscribe({
      next: ({ user }) => {
        this.isLoading = false;
        void this.router.navigateByUrl(user.role === 'admin' ? '/atelier' : '/compte');
      },
      error: (error: unknown) => {
        this.errorMessage =
          error instanceof HttpErrorResponse && typeof error.error?.detail === 'string'
            ? error.error.detail
            : 'Connexion impossible. Vérifie que le serveur API est lancé.';
        this.isLoading = false;
      },
    });
  }
}
