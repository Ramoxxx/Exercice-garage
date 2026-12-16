import { HttpErrorResponse } from '@angular/common/http';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AccountUser, AuthService, UserCreateRequest, UserUpdateRequest } from './auth.service';

@Component({
  imports: [FormsModule],
  selector: 'app-user-management-page',
  styleUrl: './account-pages.css',
  templateUrl: './user-management-page.html',
})
export class UserManagementPage {
  users: AccountUser[] = [];
  currentUserId = '';
  newUser: UserCreateRequest = {
    display_name: '',
    email: '',
    password: '',
    role: 'user',
  };
  editingUserId = '';
  editUser: UserUpdateRequest = {};
  errorMessage = '';
  successMessage = '';
  isLoading = true;
  isSaving = false;

  constructor(private readonly auth: AuthService) {
    this.auth.currentUser().subscribe({
      next: (user) => (this.currentUserId = user.id),
      error: () => (this.errorMessage = 'Impossible de vérifier le compte connecté.'),
    });
    this.loadUsers();
  }

  createAccount(): void {
    this.errorMessage = '';
    this.successMessage = '';
    this.isSaving = true;
    this.auth.createUser(this.newUser).subscribe({
      next: (user) => {
        this.users = [...this.users, user].sort((a, b) =>
          a.display_name.localeCompare(b.display_name, 'fr'),
        );
        this.newUser = { display_name: '', email: '', password: '', role: 'user' };
        this.successMessage = `Le compte de ${user.display_name} a été créé.`;
        this.isSaving = false;
      },
      error: (error: unknown) => {
        this.errorMessage = this.errorText(error, 'Impossible de créer ce compte.');
        this.isSaving = false;
      },
    });
  }

  beginEdit(user: AccountUser): void {
    this.editingUserId = user.id;
    this.editUser = {
      display_name: user.display_name,
      email: user.email,
      role: user.role,
      is_active: user.is_active,
      password: '',
    };
    this.errorMessage = '';
    this.successMessage = '';
  }

  cancelEdit(): void {
    this.editingUserId = '';
    this.editUser = {};
  }

  saveUser(user: AccountUser): void {
    this.errorMessage = '';
    this.successMessage = '';
    this.isSaving = true;
    const update: UserUpdateRequest = { ...this.editUser };
    if (!update.password) {
      delete update.password;
    }
    const reauthenticationRequired =
      user.id === this.currentUserId &&
      (update.password !== undefined ||
        update.role !== user.role ||
        update.is_active !== user.is_active);

    this.auth.updateUser(user.id, update).subscribe({
      next: (updatedUser) => {
        this.users = this.users.map((account) =>
          account.id === updatedUser.id ? updatedUser : account,
        );
        this.cancelEdit();
        this.isSaving = false;
        this.successMessage = `Le compte de ${updatedUser.display_name} a été mis à jour.`;
        if (reauthenticationRequired) {
          this.auth.clearLocalSession();
          window.location.assign('/login');
        }
      },
      error: (error: unknown) => {
        this.errorMessage = this.errorText(error, 'Impossible de modifier ce compte.');
        this.isSaving = false;
      },
    });
  }

  private loadUsers(): void {
    this.auth.listUsers().subscribe({
      next: (users) => {
        this.users = users;
        this.isLoading = false;
      },
      error: (error: unknown) => {
        this.errorMessage = this.errorText(error, 'Impossible de charger les comptes.');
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
