import { POST } from "../online/app/api/idea/route.ts";

const PAGES_ORIGIN = "https://9052g.github.io";

export default {
  async fetch(request: Request): Promise<Response> {
    const { pathname } = new URL(request.url);
    if (pathname !== "/api/idea") return new Response("Not found", { status: 404 });
    if (request.headers.get("Origin") !== PAGES_ORIGIN) {
      return new Response("Origin not allowed", { status: 403 });
    }

    const cors = {
      "Access-Control-Allow-Origin": PAGES_ORIGIN,
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Cache-Control": "no-store",
      "Vary": "Origin",
    };
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (request.method !== "POST") {
      return new Response("Method not allowed", { status: 405, headers: { ...cors, Allow: "POST, OPTIONS" } });
    }

    const response = await POST(request);
    const headers = new Headers(response.headers);
    for (const [key, value] of Object.entries(cors)) headers.set(key, value);
    return new Response(response.body, { status: response.status, headers });
  },
};
