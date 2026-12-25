Tutor flashcards MVP
====================

Static Anki-style spaced repetition at /etc/tutor/flashcards/.
No build step. Open index.html through any local HTTP server.

Persistence
-----------
Progress is stored in localStorage under tutor.flashcards.v1.
The UI talks only to storageAdapter (createLocalStorageAdapter).
Swap that adapter later for Supabase, GitHub Gist, or another
cross-device store without rewriting the review screens.

Scheduler
---------
Vendored ts-fsrs 5.4.1 (MIT), which implements FSRS-6.
See third_party/NOTICE.txt and third_party/LICENSE-ts-fsrs.txt.

Tests
-----
node --test etc/tutor/flashcards/tests/*.test.mjs
