import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8001",
  timeout: 60000,
  headers: {
    "Content-Type": "application/json"
  }
});

export const getClaimMetrics = async () => {
  const response = await API.get("/api/claim-metrics");
  return response.data;
};

export const getRiskSummary = async () => {
  const response = await API.get("/api/risk-summary");
  return response.data;
};

export const getInvestigationCases = async (priority, status) => {
  const response = await API.get("/api/investigation-cases", {
    params: { priority, status }
  });
  return response.data;
};

export const getClaimRisk = async (claimId) => {
  const response = await API.get(`/api/claims/${claimId}/risk`);
  return response.data;
};

export const getNotifications = async (status) => {
  const response = await API.get("/api/notifications", {
    params: { status }
  });
  return response.data;
};

export const getSlaReviews = async () => {
  const response = await API.get("/api/sla-reviews");
  return response.data;
};

export default API;
