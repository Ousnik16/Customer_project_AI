import axios from "axios";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  timeout: 10000,
});

export async function fetchProducts() {
  const { data } = await apiClient.get("/products");
  return data;
}

export async function fetchProductById(productId) {
  const safeId = encodeURIComponent(productId);
  const { data } = await apiClient.get(`/products/${safeId}`);
  return data;
}
