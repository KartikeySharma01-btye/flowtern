import api from "./client";
export const getLeads = (campaignId, category) =>
  api.get(`/leads/campaign/${campaignId}`, { params: { category } });
