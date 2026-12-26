# BookBuddy AI — daily demo plan (Dec 26–29, 2026)

Use only the claims that you have personally tested in the live app. A short screen recording with a real user journey is stronger than a long list of unverified features.

## Day 2 — Dec 26 (50–80 seconds)

"Hello! I'm building BookBuddy AI for the Read More Books track of the Sarvam AI Year-End Hackathon as a solo participant with PageForge AI. BookBuddy is designed as a global reading companion. Readers can search book catalogues, check which titles have free or borrowing options, and open the provider's own reading page. They can paste a chapter or upload a document, then use Sarvam-105B to generate a study summary, ask questions grounded in the chapter, and create a short quiz. The app also offers English, Hindi and Punjabi workflows, with Mandarin text output marked experimental because it is outside Sarvam's published language list. My next step is to test the voice and document tools and deploy the app publicly. Thank you!"

On screen: (1) book search; (2) Free / borrowable filter with access labels; (3) chapter summary; (4) one chapter-grounded question; (5) a quiz result. Keep any API key, private email and terminal secrets off-screen.

## Day 3 — Dec 27 (50–70 seconds)

"Day 3 update on BookBuddy AI. Today I'm improving discovery and language access. I can search the Open Library catalogue and Project Gutenberg index by title, author, topic and selected language. The app clearly distinguishes free-to-read or borrowable items from catalogue-only and preview records, and sends readers to the original provider instead of redistributing copyrighted books. I'm testing English, Hindi and Punjabi reading workflows, and checking how the experimental Mandarin text option behaves. I'm also refining saved favourites and the reading-progress experience."

On screen: search two different book subjects; switch language filters; toggle Free / borrowable; save a title; show the reading progress counter. Don't claim that every book in the world is free or available.

## Day 4 — Dec 28 (50–70 seconds)

"Day 4 update. BookBuddy AI is moving beyond text-only reading. I'm testing Mayura translation for supported English, Hindi and Punjabi pairs, Saaras voice transcription for short spoken questions, Bulbul text-to-speech for reading selected summaries aloud, and Sarvam Vision Document AI for extracting text from supported scanned PDFs. These features are designed to make reading material more accessible. Mandarin remains an experimental text-output option, not a supported Sarvam speech or translation feature."

On screen: translate a short sentence; upload a short voice clip and show transcript; play a short generated summary; parse a small supported PDF. Keep each call short to conserve hackathon credits.

## Final build day — Dec 29 (60–80 seconds)

"This is the final build-day walkthrough of BookBuddy AI, my Read More Books hackathon project. A reader can discover titles through external book catalogues, identify legal free or borrowing access, add a chapter to the reading desk, generate a Sarvam-105B summary, ask grounded questions and practise with a quiz. The app also demonstrates supported Indic translation and voice features through Mayura, Saaras and Bulbul, plus scanned-document extraction through Sarvam Vision. I've published the project source, setup guide and deployment, and I'm submitting the final demo for review. The aim is to help more people discover books, understand what they read and build a lasting reading habit."

On screen: start at the public live URL; complete one end-to-end reading journey; show language and voice features; finish with GitHub README and final URL. Only say it is deployed if the public URL is live and tested.

## Publishing checklist for every social post

- Share a distinct, genuine progress update; avoid posting duplicates just to fill the daily quota.
- Tag `@SarvamAI` and `@SarvamForDevs`.
- Include `#SarvamYearEndHackathon`.
- X, Threads, YouTube, Reddit, DEV and Hashnode are listed as eligible by the event page; LinkedIn is not required.
- Copy each public post URL and add it once through the hackathon page's “Add a social post” form with the Luma-registered email.
- The official event FAQ says up to five posts per day count, at four points each, after review.

## Accuracy checklist

- Open Library is a catalogue. Some entries have no digital full text.
- Project Gutenberg's `copyright=false` filter describes public-domain status in the United States; people elsewhere must check local copyright law.
- BookBuddy does not host or redistribute third-party ebooks. It links to provider-controlled read, preview or borrow pages.
- Sarvam's published support lists include English and Indian languages such as Hindi and Punjabi, but not Mandarin Chinese for 105B/Mayura/Bulbul/Saaras/Sarvam Vision. Label Mandarin text generation experimental and do not claim Mandarin voice/OCR/translation support.
- Sarvam products count only when their API integration is genuinely present and used in the public project.
