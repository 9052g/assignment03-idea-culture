# Idea Culture on GitHub Pages

The Pages bundle uses the original interface and calls a Cloudflare Worker for live Gemini responses. It never exposes the Gemini key or substitutes demo text. The existing ChatGPT Sites release is unchanged.

1. Deploy the Worker using `npx wrangler deploy --config pages-worker/wrangler.jsonc`, with Cloudflare account access. Add the existing Gemini key as a Worker secret named `GEMINI_API_KEY` (do not put it in Git or in the Pages site). Use provider-side limits appropriate for a public demo.
2. In GitHub repository settings, set the Actions repository variable `IDEA_API_URL` to the deployed `https://…workers.dev/api/idea` URL. Set Pages > Source to GitHub Actions. If the `github-pages` environment restricts deployments, allow the branch `pages/live-idea-culture`.
3. Run **Publish Idea Culture to Pages** on that branch, or push a reviewed change. It checks browser cross-origin access and one real idea response before publishing. Use the URL from the successful deployment, then try Plant examples and confirm a new idea appears.

The Worker accepts the GitHub Pages origin and keeps the route’s existing basic rate limiter. An origin check is not authentication. Keep the Gemini project’s own quotas in place.
