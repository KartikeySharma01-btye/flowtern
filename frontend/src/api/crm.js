import api from "./client";

export const updateStage = (leadId, stage) =>
  api.patch(`/crm/lead/${leadId}/stage`, { stage });

export const processReply = (leadId, replyText) =>
  api.post(`/crm/lead/${leadId}/reply`, { reply_text: replyText });

export const addNote = (leadId, note) =>
  api.post(`/crm/lead/${leadId}/note`, { note });

export const getHistory = (leadId) =>
  api.get(`/crm/lead/${leadId}/history`);
