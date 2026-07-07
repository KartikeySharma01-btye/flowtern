import api from "./client";

export const signup = (data) => api.post("/auth/signup", data);
export const login = (email, password) =>
  api.post("/auth/login", { email, password });
export const getMe = () => api.get("/auth/me");