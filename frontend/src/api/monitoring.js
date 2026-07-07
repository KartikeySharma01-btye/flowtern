import api from "./client";
export const getAgentRuns = (limit = 50) => api.get("/monitoring/runs", { params: { limit } });
export const getStats = () => api.get("/monitoring/stats");
