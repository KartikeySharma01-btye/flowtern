import api from "./client";
export const createCampaign = (data) => api.post("/campaigns/", data);
export const getCampaigns = () => api.get("/campaigns/");
export const getCampaign = (id) => api.get(`/campaigns/${id}`);
