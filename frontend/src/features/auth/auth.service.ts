import api from "@/src/lib/api"

import {
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    RegisterResponse,
    User
} from "@/src/types"

export const login = async (data: LoginRequest): Promise<TokenResponse> =>{
    const response = await api.post<TokenResponse>(
        "/auth/login",
        data
    )

    if (typeof window !== "undefined"){
        sessionStorage.setItem("access_token", response.data.access_token)
    }

    return response.data;
}

export const register = async (data: RegisterRequest): Promise<RegisterResponse> =>{
    const response = await api.post<RegisterResponse>(
        "/auth/register",
        data
    )

    return response.data
}

export const getCurrentUser = async (): Promise<User> =>{
    const response = await api.get<User>("/auth/me")

    return response.data
}

export const logout = (): void => {
  if (typeof window !== "undefined") {
    sessionStorage.removeItem("access_token");
  }
};