export const meta = {
  name: 'lit-gaps',
  description: 'Map publishable gaps for this repo\'s research line: frame from .mem/, parallel literature search, gap synthesis, Reviewer-2 novelty attack, ranked report. Args: {topic, date, subareas?, maxGaps?, venues?, out?}',
  phases: ['Frame', 'Search', 'Gaps', 'Reviewer 2', 'Write'],
}

// args: { topic: "...", date: "YYYY-MM-DD", subareas?: [..], maxGaps?: 4, venues?: "...", out?: "docs/lit-gaps-<date>.md" }
const A = args || {}
const date = A.date || 'undated'
const maxGaps = Math.min(A.maxGaps || 4, 6)
const venues = A.venues || 'IEEE/ACM Transactions (TNSM, TON, JSAC, TWC, TIFS, TDSC), INFOCOM, SIGCOMM, NSDI, CoNEXT, IMC, NDSS, USENIX Security, CCS, NeurIPS, ICML, ICLR'
const out = A.out || `docs/lit-gaps-${date}.md`

phase('Frame')
const frame = await agent(
  `You frame a literature search for this repository. Read only: .mem/project.md, .mem/strategy.md, ` +
  `the REF and K lines of .mem/conclusions.md (rg -n "^REF|^K"), .mem/infra.md, and the tried/dropped lines of .mem/avenues.md ` +
  `(rg -n "\\| (tried|dropped) \\|"). Topic hint from Pedro: "${A.topic || 'use project.md'}". ` +
  (A.subareas ? `Use exactly these sub-areas: ${JSON.stringify(A.subareas)}. ` : 'Choose 4 sub-areas that together cover the related work a reviewer would expect. ') +
  'If project.md is at the idea stage (no claims or results yet), take the Idea section as the question, propose 2-4 candidate claims, ' +
  'and choose sub-areas that map the field broadly (methods, settings/datasets, evaluation practice, closest applications). ' +
  'If a file is missing, continue without it. ' +
  'For each sub-area give 3 search queries. Also list the repo\'s claims (C#), its experimental assets (simulators, topologies, datasets, models, GPUs) and the keywords of tried/dropped avenues.',
  { label: 'frame', schema: { type: 'object', required: ['question', 'claims', 'assets', 'subareas', 'tried'], properties: {
      question: { type: 'string' },
      claims: { type: 'array', items: { type: 'string' } },
      assets: { type: 'array', items: { type: 'string' } },
      tried: { type: 'array', items: { type: 'string' } },
      subareas: { type: 'array', maxItems: 5, items: { type: 'object', required: ['name', 'queries'], properties: {
        name: { type: 'string' }, queries: { type: 'array', items: { type: 'string' } } } } } } } })
log(`Question: ${frame.question}`)

phase('Search')
const paperSchema = { type: 'object', required: ['papers'], properties: { papers: { type: 'array', maxItems: 10, items: {
  type: 'object', required: ['title', 'year', 'venue', 'link', 'method', 'setting', 'open_problems'], properties: {
    title: { type: 'string' }, year: { type: 'integer' }, venue: { type: 'string' }, link: { type: 'string' },
    method: { type: 'string' }, setting: { type: 'string' }, numbers: { type: 'string' },
    limitations: { type: 'string' }, open_problems: { type: 'string' } } } } } }
const found = await pipeline(frame.subareas.slice(0, 4), sa => agent(
  `Find the 6-10 most relevant peer-reviewed papers (2022-2026; prefer ${venues}; arXiv only if highly cited or very recent) ` +
  `for the sub-area "${sa.name}" of this research question: ${frame.question}. Start from these queries: ${sa.queries.join(' | ')}. ` +
  'Use web search and open the paper pages: never invent titles, venues, DOIs or numbers; if you could not verify a field, write "unverified". ' +
  'For each paper: method, setting (topologies/datasets/scale), headline numbers, stated limitations, and the open problems it leaves.',
  { label: sa.name, schema: paperSchema, model: 'sonnet' }))
const papers = found.filter(Boolean).flatMap(f => f.papers)
log(`${papers.length} papers collected`)

phase('Gaps')
const gaps = await agent(
  `Research question: ${frame.question}\nOur claims: ${frame.claims.join(' ; ')}\nOur assets: ${frame.assets.join(' ; ')}\n` +
  `Already tried or dropped here (do not propose again unless materially different): ${frame.tried.join(' ; ')}\n` +
  `Papers (JSON): ${JSON.stringify(papers)}\n\n` +
  `Identify at most ${maxGaps + 2} research gaps that are (a) supported by what these papers leave open, (b) doable with OUR assets ` +
  '(or with a named open-source dataset/simulator/model), and (c) publishable. For each: the gap, the evidence (paper titles), ' +
  'why it is still open, the first experiment we would run, the claim it would support, and feasibility high/medium/low with the reason. ' +
  `Rank them and keep the top ${maxGaps}.`,
  { label: 'synthesis', schema: { type: 'object', required: ['gaps'], properties: { gaps: { type: 'array', items: {
    type: 'object', required: ['id', 'gap', 'evidence', 'why_open', 'first_experiment', 'claim', 'feasibility'], properties: {
      id: { type: 'string' }, gap: { type: 'string' }, evidence: { type: 'array', items: { type: 'string' } },
      why_open: { type: 'string' }, first_experiment: { type: 'string' }, claim: { type: 'string' },
      feasibility: { type: 'string' } } } } } } })
const top = gaps.gaps.slice(0, maxGaps)

phase('Reviewer 2')
const attacks = await pipeline(top, g => agent(
  `You are Reviewer 2. Try to show this research gap is NOT open: "${g.gap}" (claimed evidence: ${g.evidence.join('; ')}). ` +
  'Search specifically for 2021-2026 work that already solves it, including workshop papers, arXiv and journal versions. ' +
  'Also judge whether the first experiment really tests it: ' + g.first_experiment + '. ' +
  'Verify every paper you cite by opening it. Verdict: open / partially closed / closed, with the closing papers and a one-line reason.',
  { label: `R2 ${g.id}`, model: 'sonnet', schema: { type: 'object', required: ['id', 'verdict', 'reason'], properties: {
    id: { type: 'string' }, verdict: { type: 'string', enum: ['open', 'partially closed', 'closed'] },
    closing_papers: { type: 'array', items: { type: 'string' } }, reason: { type: 'string' },
    experiment_ok: { type: 'boolean' } } } }))

phase('Write')
const report = await agent(
  `Write the report file ${out} (create the folder if needed). Do NOT edit anything under .mem/.\n` +
  `Date: ${date}. Question: ${frame.question}\nGaps: ${JSON.stringify(top)}\nReviewer 2: ${JSON.stringify(attacks.filter(Boolean))}\n` +
  `Papers: ${JSON.stringify(papers)}\n\n` +
  'Structure: title and date; a DIGEST block between the lines <!-- DIGEST START --> and <!-- DIGEST END --> of at most 25 lines ' +
  '(ranked gaps G1.. with verdict after Reviewer 2, feasibility, first experiment, target claim); then one section per gap with evidence ' +
  'and the Reviewer-2 result; then "Proposed avenues" as ready-to-paste lines in this repo\'s avenues.md format with status `proposed` ' +
  '(copy the format from .mem/avenues.md, next free A### ids) — only for gaps that are open or partially closed; then the paper list ' +
  '(title, venue, year, link), marking anything unverified. Be honest: if every gap was closed by Reviewer 2, say so. ' +
  'Reply with at most 12 lines: the ranked gaps with verdicts and the file path.',
  { label: 'report' })
return report
