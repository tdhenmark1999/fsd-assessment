import { PaginatedProducts, Product, ProductQueryParams } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchApi<T>(path: string, params?: Record<string, string>): Promise<T> {
  const url = new URL(`${API_URL}${path}`);
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, value);
      }
    });
  }

  const res = await fetch(url.toString());
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export async function getProducts(params: ProductQueryParams): Promise<PaginatedProducts> {
  const queryParams: Record<string, string> = {};
  if (params.page) queryParams.page = String(params.page);
  if (params.page_size) queryParams.page_size = String(params.page_size);
  if (params.search) queryParams.search = params.search;
  if (params.category) queryParams.category = params.category;
  if (params.sort_by) queryParams.sort_by = params.sort_by;
  if (params.sort_order) queryParams.sort_order = params.sort_order;
  if (params.min_price !== undefined) queryParams.min_price = String(params.min_price);
  if (params.max_price !== undefined) queryParams.max_price = String(params.max_price);

  return fetchApi<PaginatedProducts>("/api/products", queryParams);
}

export async function getProduct(id: number): Promise<Product> {
  return fetchApi<Product>(`/api/products/${id}`);
}

export async function getCategories(): Promise<string[]> {
  return fetchApi<string[]>("/api/products/categories");
}
