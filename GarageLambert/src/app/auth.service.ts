import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, catchError, of, tap, throwError } from 'rxjs';

export interface AccountUser {
  id: string;
  display_name: string;
  email: string;
  role: 'admin' | 'user';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: 'bearer';
  expires_at: string;
  user: AccountUser;
}

export interface UserCreateRequest {
  display_name: string;
  email: string;
  password: string;
  role: 'admin' | 'user';
}

export interface UserUpdateRequest {
  display_name?: string;
  email?: string;
  password?: string;
  role?: 'admin' | 'user';
  is_active?: boolean;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = 'http://127.0.0.1:8000/api';
  private readonly tokenKey = 'garage-lambert-access-token';

  get token(): string | null {
    return sessionStorage.getItem(this.tokenKey);
  }

  login(email: string, password: string): Observable<LoginResponse> {
    return this.http
      .post<LoginResponse>(`${this.apiUrl}/auth/login`, { email, password })
      .pipe(tap((response) => sessionStorage.setItem(this.tokenKey, response.access_token)));
  }

  currentUser(): Observable<AccountUser> {
    return this.http.get<AccountUser>(`${this.apiUrl}/auth/me`).pipe(
      catchError((error: unknown) => {
        if (error instanceof HttpErrorResponse && error.status === 401) {
          this.clearToken();
        }
        return throwError(() => error);
      }),
    );
  }

  logout(): Observable<void> {
    if (!this.token) {
      this.clearToken();
      return of(undefined);
    }
    return this.http.delete<void>(`${this.apiUrl}/auth/logout`).pipe(
      tap(() => this.clearToken()),
      catchError((error: unknown) => {
        this.clearToken();
        return throwError(() => error);
      }),
    );
  }

  updateMyAccount(update: Omit<UserUpdateRequest, 'role' | 'is_active'>): Observable<AccountUser> {
    return this.http.patch<AccountUser>(`${this.apiUrl}/users/me`, update);
  }

  listUsers(): Observable<AccountUser[]> {
    return this.http.get<AccountUser[]>(`${this.apiUrl}/admin/users`);
  }

  createUser(user: UserCreateRequest): Observable<AccountUser> {
    return this.http.post<AccountUser>(`${this.apiUrl}/admin/users`, user);
  }

  updateUser(id: string, update: UserUpdateRequest): Observable<AccountUser> {
    return this.http.patch<AccountUser>(`${this.apiUrl}/admin/users/${id}`, update);
  }

  clearLocalSession(): void {
    this.clearToken();
  }

  private clearToken(): void {
    sessionStorage.removeItem(this.tokenKey);
  }
}
