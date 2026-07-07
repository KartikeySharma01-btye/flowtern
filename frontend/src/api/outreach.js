import api from "./client";
export const getOutreach = (campaignId) => api.get(`/outreach/campaign/${campaignId}`);
export const updateOutreachStatus = (id, status) => api.patch(`/outreach/${id}/status`, { status });
export const generateOutreach = (leadId) => api.post(`/outreach/generate/${leadId}`);
