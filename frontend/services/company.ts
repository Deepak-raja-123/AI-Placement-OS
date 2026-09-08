import { apiRequest } from "./api";

export interface CompanyData {
  name: string;
  eligibility: string;
  rounds: string[];
  coding_pattern: string;
  important_topics: string[];
}

export interface CompanyResponse {
  company: CompanyData;
  user_company_readiness: Record<string, number>;
  ai_improvement_plan: string[];
}

export async function getCompanyDetails(
  slug: string
): Promise<CompanyResponse> {
  return apiRequest<CompanyResponse>(`/api/v1/company/${slug}`, {
    method: "GET",
  });
}
