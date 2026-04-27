# AEO Content Briefs — Positioning & Business Strategy

> **For:** Co-founder / Business Strategy
> **Idea:** A content intelligence tool that reverse-engineers what makes articles get cited by AI engines, and produces structured briefs telling content teams exactly how to write articles that ChatGPT, Gemini, and Claude will recommend.

---

## One-Line Pitch

"The AEO Brief: reverse-engineered from what LLMs actually cite — it tells content teams the exact headings, entities, questions, and structure needed to get their articles recommended by ChatGPT, Gemini, and Claude."

---

## The Problem

Content teams are writing for a search algorithm that no longer controls the room.

- **SEO tools optimise for Google.** Clearscope, Surfer SEO, Frase, MarketMuse — all of them are built around Google's ranking signals: keyword density, topical authority, backlink anchors. Google's algorithm determines what they optimise for.
- **AI engines cite differently than Google ranks.** An article ranked #1 on Google is not necessarily cited by ChatGPT for the same query. LLMs prefer: factual density, comparison structure, FAQ format, entity coverage, and recency — signals that SEO tools don't measure.
- **Content teams have no AEO guidance.** Ask a content editor "how do I write an article that gets cited by AI?" and they'll either have no answer, or guess. There's no systematic tool.
- **The gap is measurable and costly.** Publishers are investing heavily in content creation (average digital publisher spends 40–60% of budget on editorial) without knowing which of their content will capture the AI-driven audience.
- **The content brief market is proven.** Clearscope reportedly does $20M+ ARR. Surfer SEO crossed $15M ARR. Frase, MarketMuse, ContentHarmony are all subscriptions. Publishers buy content optimisation tools. The category is real. We're building the AI-era version.

---

## Our Solution: AEO Brief

A tool that, given a target topic or URL, produces a structured brief telling a content team:

1. **Recommended structure**: exact H2/H3 headings derived from top AI-cited pages, cluster-mapped from our citation graph
2. **Must-mention entities**: brands, products, locations, prices, organisations that appear in 60%+ of AI-cited pages for this topic — without them, you're unlikely to be cited
3. **Questions to answer**: the 8–12 specific questions that LLMs are actively answering for this topic, pulled from our query pool and Google People Also Ask
4. **Word count and format guidance**: data from the top 20 cited pages (avg word count, reading level, FAQ format prevalence)
5. **Freshness requirements**: how recently does the data need to be? (AI engines heavily prefer recently-updated information)
6. **Competitor gap analysis**: "Your competitor X is being cited for angle Y that your article misses entirely"
7. **Intent alignment**: "This topic attracts 71% commercial intent — structure for comparison, not pure information"

**If the writer provides a draft URL or draft text**, the brief becomes a gap report: "Your draft covers 6/12 recommended questions. Here are the 6 you're missing."

---

## Why This is a Distinct Product (Not Just a Feature)

This is not an add-on to the Attribution Dashboard or Citability Score. It's a workflow tool that sits inside the content team's daily process:

- **Attribution Dashboard**: analytics (look backwards at traffic)
- **ACS**: score (measure current citability)
- **AEO Brief**: workflow (improve before publishing)

The brief is used *before* writing or *during* editing — it's in the creative process, not the analytics layer. This means **different buyer, different session, different pricing, different integration** (into CMS, Google Docs, Notion).

---

## Target Customer

### Primary Buyer
**Content Manager / Editorial Director** at a publisher with an active content team.

- Responsible for content strategy and quality
- Already pays for Clearscope ($150–800/mo), Surfer ($99–299/mo), or Frase ($115/mo)
- Measure of success: articles that rank AND get cited by AI (two-dimensional success)
- Will use the brief directly in their writing workflow

### Secondary Buyer
**SEO Agency** managing content for multiple publisher clients.

- Uses brief generation at scale: 50–100 briefs/month
- Will pay per-brief or for an agency bundle
- Resells the AEO optimisation service to clients as a premium offering

### Distribution opportunities
- **WordPress plugin**: brief generation inside the block editor
- **Google Docs add-on**: brief as a sidebar panel while writing
- **Notion integration**: brief auto-populated into content templates
- **API**: for large publishers with custom CMS

---

## Why Now

- **The SEO industry is at an inflection point.** Google's AI Overviews are cannibalising clicks even from top-ranked pages. Content teams that were purely Google-focused are now asking "what do we need to do for AI?" There's no tool yet.
- **Content marketing budgets are under scrutiny.** CFOs are asking "is our content investment paying off?" A tool that demonstrably increases AI citation rates (= new traffic source) justifies editorial spend.
- **The AEO Brief is the concrete, actionable version of the AEO category.** "AI Citability Score" is a measurement. "AEO Brief" is an action. Action-oriented tools sell better to operational buyers.
- **First-mover opportunity in an established category.** The content brief tool market is $100M+ ARR globally. Zero players optimise for AI.

---

## Revenue Model

| Tier | Price | Included |
|------|-------|----------|
| **Pay-per-brief** | £15/brief | One-off usage, no subscription needed |
| **Starter** | £199/mo | 20 briefs/month, basic gap analysis |
| **Team** | £499/mo | 60 briefs/month, CMS integrations, 5 seats, draft gap analysis |
| **Agency** | £999/mo | 200 briefs/month, client portfolio management, API access, white-label |
| **Enterprise API** | Custom | Custom brief volume, CMS integration, Slack/Notion workflow |

**Year 1 target:** 1,000 paid briefs at £15 (proof of concept) + 50 Team subscriptions (£30K ARR) = **£45K ARR initial**. Path to £500K ARR via Agency + Enterprise accounts.

**Long-term comparables:** Clearscope at £20M ARR with 1,000 agency clients is the benchmark. AEO Brief is a natural upgrade path for every Clearscope or Surfer customer.

---

## Competitive Landscape

| Tool | What it does | Gap |
|------|-------------|-----|
| Clearscope | Content grader for Google ranking signals | Zero AI citation data; no LLM optimisation |
| Surfer SEO | NLP-based content editor with Google SERP data | Same as Clearscope |
| Frase | AI writing assistant + content brief from SERPs | Scrapes Google SERPs, not AI citation graph |
| MarketMuse | Topic modelling and content strategy | Google-focused topical authority |
| ContentHarmony | Brief generation from SERP analysis | Same fundamental limitation |

**The gap in all of them:** they analyse Google SERPs. We analyse AI citation patterns. These are fundamentally different data sources producing fundamentally different briefs.

**An article optimised purely for Google will not necessarily be cited by ChatGPT. An article optimised with an AEO Brief will have both.**

---

## Our Moat

1. **Citation graph is the brief's raw material**: we know which articles LLMs cite for which queries. Competitors cannot build this by scraping Google.
2. **Improvement feedback loop**: when a publisher uses the brief and their page's ACS rises, we learn which brief recommendations worked → better future briefs.
3. **Data depth**: our brief covers all major LLMs (not just one engine). Multi-engine optimisation is a genuine differentiator.
4. **Integration stickiness**: once the WordPress plugin is installed, content teams use it on every article. Very low churn.

---

## Go-to-Market

### Phase 1 — Product Validation (Months 1–2)
- Build brief for one vertical: UK Automotive (our existing data)
- Test with 5 publisher content teams: free brief in exchange for feedback and case study
- Measure: did the article get cited after following the brief? Track ACS before/after.

### Phase 2 — Content Marketing + SEO (Months 2–4)
- Publish: "AEO Brief vs SEO Brief: A Head-to-Head Comparison" — this is the primary acquisition content piece
- "We ran 50 articles through AEO Brief. Here's what happened to their AI citation rates." (Data-driven case study)
- Target publications: Content Marketing Institute, Search Engine Land, The Media Roundtable (UK)

### Phase 3 — Agency Channel (Months 4–8)
- Outbound to SEO agencies managing publisher clients
- Offer agency tier with white-label option
- "Add AEO as a premium service line to your existing SEO retainer"

### Phase 4 — Integrations (Months 6–12)
- WordPress plugin (largest distribution opportunity)
- Google Docs add-on
- Webflow app marketplace

---

## Risks & Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| LLM citation patterns change faster than briefs update | Medium | Weekly brief refresh; dynamic recommendations not static |
| Publishers don't see ROI (article not cited after brief) | Medium | Clear methodology; A/B test brief vs no-brief within publisher's content |
| Clearscope/Surfer adds AI citability feature | Medium-High (12–18mo) | Citation graph is the moat; they cannot replicate without our infrastructure |
| Content teams resist changing workflow | Low | CMS integrations reduce friction; brief is additive, not replacement |

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–15 | Top-cited page scraper + content analysis pipeline (word count, headings, entities, FAQ detection) |
| 16–30 | Brief generation engine: heading clusters, entity extraction, question synthesis |
| 31–45 | Brief UI MVP: web form → generated brief (PDF + web view) |
| 46–60 | Pilot with 5 publisher content teams; measure and track outcomes |
| 61–75 | Draft gap analysis feature (upload draft → get gap report) |
| 76–90 | Pay-per-brief monetisation + Stripe; basic CMS export (Markdown, Google Docs) |
