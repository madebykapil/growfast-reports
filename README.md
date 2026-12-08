# Growfast Reports

Monthly and quarterly client reporting for the Growfast team: clients, a responsible person per service,
monthly data sheets, an admin team overview, and client-ready reports (HTML download, CSV, email summary).

Live at **https://reports.growfast.agency**

## Agency workspaces (white-label)

Each agency (e.g. Growfast, WMI) has its own **workspace**: clients, team, logo, colours and domain, fully separated
in the database. Nothing from one workspace is visible in another.

- **Growfast** (`teams_linked`) uses GrowFast Teams people and PINs. It is the platform workspace: its admins can create
  agency workspaces in Team overview → Agency workspaces.
- **Other agencies** manage their own people in Team overview → People. Each person creates a PIN at first sign-in
  (edge function `report-pin-auth`).
- **Which workspace opens** depends on the address: a connected domain (e.g. reports.wmi.nl), or
  `https://reports.growfast.agency/?ws=<short-name>`.
- **Branding**: name, logo and two colours per workspace, used in the app, login screen and client reports.
- **Domains**: Team overview → Your domain. The `report-domain` edge function adds the domain to the Vercel project when
  the `VERCEL_TOKEN` secret is set on the function; without it the domain is saved as a request, and the platform admin
  adds it in Vercel and presses "Mark domain connected".

## How it fits with GrowFast Teams

- Uses the same Supabase project as GrowFast Teams (`growfast-teams`, ap-south-1).
- Same people, same name + PIN login (the `pin-auth` edge function from GrowFast Teams).
- Add or remove people in GrowFast Teams → Admin → People. Admins there are admins here.

## What's where

| Path | What it is |
| --- | --- |
| `web/index.html` | The whole app (HTML, CSS and JS in one file). |
| `web/icon*` | Growfast logo and home-screen icons. |
| `supabase/migrations/` | The reports tables, access rules and helper functions (already applied to the live database). |
| `tools/mock-supabase.js` | Fake in-memory backend for testing the UI offline. |
| `vercel.json` | Vercel settings: serve `web/`, no build step. |

## Who can do what (enforced in the database)

| | Admin | Account manager of a client | Responsible person for a service | Other team members |
| --- | --- | --- | --- | --- |
| See clients, data and reports | ✓ | ✓ | ✓ | ✓ |
| Add / edit / archive clients, settings, logo | ✓ | | | |
| Edit a service's monthly sheet | ✓ | ✓ (all services of that client) | ✓ (their service only) | |
| Write highlights, plan, mark report ready | ✓ | ✓ | | |

## Services

Six separate services in three groups, each with its own responsible person, metrics, monthly questions and scope:

| Group | Service | Example scope options |
| --- | --- | --- |
| Website | Conversion (UX/UI) | UX audit, A/B testing, landing pages, checkout |
| Website | Development & speed | Maintenance, new features, speed, tracking setup |
| Traffic | SEO | Technical, on-page, content, local SEO, links |
| Traffic | Social media | Instagram, Facebook, LinkedIn, content creation |
| Paid ads | Google Ads | Search, Shopping, Performance Max, YouTube |
| Paid ads | Meta Ads | Facebook, Instagram, Advantage+ shopping, lead forms |

A client can have any mix (for example Meta Ads only). Brief tabs for ads appear only for the platforms the client runs.
When a client runs both Google and Meta, the report adds a combined "Paid ads overview".

## Questions adapt to platform and business model

- **Website & platform** brief tab: WordPress (page builder, WooCommerce, SEO/cache/form/backup/security plugins),
  Shopify (plan, theme, apps, GA4 connection, Markets, Payments), PrestaShop (version, modules, multi-store),
  Framer (plan, CMS, where forms go, custom code, how people buy).
- **E-commerce vs lead generation**: products, shipping, payments, returns and repeat buying for stores; customer value,
  what counts as a qualified lead, close rate, sales cycle, CRM and who follows up for lead gen.
- **Monthly**: maintenance checklist per platform, plugin/app/module changes, checkout questions for stores,
  form changes and client lead-quality feedback for lead gen. Lead-gen numbers add qualified leads, won leads,
  phone/WhatsApp enquiries, qualified rate, close rate and ad cost per qualified lead.

## Detailed questions

- **Client brief** (Clients → Add / Edit): Basics & team, Business (markets, ages, personas, USP, competitors),
  Goals & targets, Products & offers (best sellers confirmed with sales data, products to avoid),
  Ads setup (only when the client has Google & Meta Ads: budgets, accounts, Pixel, CAPI, Merchant Center, creatives),
  Compliance (claims to avoid, policy history), Access & tracking, Starting point (baseline), Contact & reporting.
- **Monthly update** per service: health, what we completed, results, blockers, what we need from the client,
  next month, links, hours, plus service-specific questions (A/B tests, maintenance checklist, content and backlinks,
  campaign changes). Required questions (*) must be answered before "My part is done".
- **Report ready** needs every service marked done and the summary questions answered.
- Reports show progress vs targets and vs the starting point, service health, and "What we need from you".

## Database tables

`report_settings`, `report_clients`, `report_sheets` (one row per client, month and service),
`report_summaries` (one row per client and month). The brief is `report_clients.brief`; monthly answers are `report_sheets.answers` and `report_summaries.answers` (all jsonb). Helper functions: `report_team()`,
`can_edit_report_sheet()`, `can_edit_report_summary()`, `is_employee()`.

## Testing the UI offline

Copy `web/index.html` to `test.html`, replace the supabase-js `<script src=…>` line with the contents of
`tools/mock-supabase.js` inside a `<script>` tag, and serve it locally (`python3 -m http.server`).
Sign in as Kapil (admin) or Riya Shah (member) with any PIN except `0000`.

## Deploys

Vercel project `growfast-reports` deploys `main` automatically. The publishable Supabase key in
`web/index.html` is meant to be public. Never commit the service-role key.

## Shared clients
In the Growfast (platform) workspace, each client can be linked to its client in Growfast Sales (`report_clients.sales_client_id`), the one client list shared with Projects and Finances. Agency workspaces are not affected.

## Clients come from Growfast Projects
New clients are picked from Growfast Projects (`proj_projects`, projects.growfast.agency) through `report_projects(p_ws)`.
The platform workspace sees every project; an agency workspace sees only the projects whose Sales client matches
`report_workspaces.sales_client_id` (WMI → "We Make It"). The database refuses a new client without an allowed project,
and copies the project's Sales client onto `report_clients.sales_client_id`.

## Dropdowns
`web/gf-select.js` is the shared GrowFast dropdown (same file as in the Teams apps). Every single-choice `<select>`
opens a custom list; with more than 10 options it turns into a search box. Keep the copies identical.

## Changes & impact
`report_changes` holds every task for a project: area, the KPI it should move, expected benefit, and a benefit score
(impact × confidence × ease, out of 125, ease = 6 − effort). The Impact tab ranks open tasks by that score. Once a change
is Live with a date, Before (month before) and After (first full month after) fill in from the monthly numbers, so the
uplift shows on the card and in the report ("What we changed and what it did"). Edit rights follow the monthly sheets.
