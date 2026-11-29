import { supabase } from "../lib/supabase";
import { api } from "./api";
import type { LoginData, RegisterData, User } from "../types/auth";

export const authService = {
  async register(data: RegisterData) {
    const { data: result, error } = await supabase.auth.signUp({
      email: data.email,
      password: data.password,
      options: {
        data: {
          full_name: data.full_name,
        },
        emailRedirectTo: `${window.location.origin}/verify-email`,
      },
    });

    if (error) throw error;

    // If email confirmation is disabled, a session may be returned.
    if (result.session) {
      await this.syncProfile();
    }

    return result;
  },

  async login(data: LoginData): Promise<User> {
    const { error } = await supabase.auth.signInWithPassword({
      email: data.email,
      password: data.password,
    });

    if (error) throw error;

    return await this.syncProfile();
  },

  async syncProfile(): Promise<User> {
    const response = await api.post<User>("/auth/sync-profile");
    return response.data;
  },

  async resendVerification(email: string) {
    const { error } = await supabase.auth.resend({
      type: "signup",
      email,
    });

    if (error) throw error;

    return {
      message: "If your account needs verification, a new email has been sent.",
    };
  },

  async getMe(): Promise<User> {
    const response = await api.get<User>("/auth/me");
    return response.data;
  },

  async logout() {
    const { error } = await supabase.auth.signOut();
    if (error) throw error;
  },

  async resetPassword(email: string) {
    const { error } = await supabase.auth.resetPasswordForEmail(email, {
      redirectTo: `${window.location.origin}/reset-password`,
    });

    if (error) throw error;
  },
};