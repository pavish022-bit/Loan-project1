import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  timeout: 20000,
  headers: { "Content-Type": "application/json" }
});

export async function predictLoan(payload) {
  const endpoint = import.meta.env.VITE_PREDICT_ENDPOINT || "/predict";
  const response = await api.post(endpoint, payload);
  return response.data;
}

export default api;