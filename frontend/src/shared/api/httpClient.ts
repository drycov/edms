import axios from "axios";

const API_BASE_URL = "/api/v1";

export const httpClient = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: false,
  timeout: 15_000
});

httpClient.interceptors.request.use((config) => {
  const token = window.localStorage.getItem("dms.accessToken");
  if (token) {
    config.headers = {
      ...config.headers,
      Authorization: `Bearer ${token}`
    };
  }
  return config;
});

httpClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    // TODO: add refresh-token flow here using a shared auth module.
    return Promise.reject(error);
  }
);

