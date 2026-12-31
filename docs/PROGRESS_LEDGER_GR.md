# NOESIS — Ζωντανό μητρώο προόδου / Research Progress Ledger

**Τελευταία ενημέρωση:** 2026-12-16  
**Repository:** `georgalaskostas-alt/Noesis`  
**Branch εργασίας:** `research/e06-program-synthesis`  
**Τρέχον ορόσημο:** E32 — Verified Candidate-Cost Routing (Mac mini execution pending; E31-B existing results reanalyzed)

> **Κανόνας αξιοπιστίας:** Διαχωρίζουμε (A) κώδικα που υπάρχει στο GitHub, (B) ελέγχους που εκτελέστηκαν και αναφέρθηκαν, (C) πειραματικά ευρήματα, (D) μη επαληθευμένους ισχυρισμούς. Δεν θεωρούμε «επιτυχία» την ύπαρξη ενός αρχείου ή το πέρασμα unit tests από μόνο του.

## 1. Όραμα

Ανάπτυξη ενός ερευνητικού συστήματος σύνθεσης προγραμμάτων που αξιοποιεί προηγούμενη εμπειρία, learned abstractions και ενεργή επιλογή παρατηρήσεων, ώστε να ανακαλύπτει σωστές λύσεις με λιγότερα δεδομένα και υπολογιστικό κόστος. Η μακροπρόθεσμη φιλοδοξία είναι γενίκευση σε άγνωστες εργασίες. **Δεν** έχει αποδειχθεί γενική νοημοσύνη, πραγματική αυτονομία ή ικανότητα εκτός των συνθετικών benchmarks.

## 2. Συνοπτική κατάσταση

| Στάδιο | Περιεχόμενο | Κατάσταση / τεκμήριο |
|---|---|---|
| E01–E05 | Active queries, transfer, memory, adaptive trust | Υπάρχουν αποτελέσματα και περιγραφές στο κύριο README· E05 research gate απέτυχε |
| E06–E09 | Program synthesis, abstractions, controls, search, transfer | Υπάρχουν scripts/πειράματα· χρειάζεται συγκεντρωτικό audit ανά claim |
| E10.5 | Active Boolean query selection σε κοινό frozen frontier | **Εκτελέστηκε**: αναφέρθηκαν 192 tests OK και benchmark αποτελέσματα |
| E11 | Adaptive stopping όταν απομένει ένας υποψήφιος | **Εκτελέστηκε**: αναφέρθηκαν 198 tests OK και benchmark αποτελέσματα |
| E12 | Confidence-aware, risk-aware stopping και calibration | Φάσεις 1–3 εκτελέστηκαν: 203/207/213 tests OK· Phase 3 coverage 0%, NO-GO |
| E13 | Frontier Quality & Error Diagnosis | **Εκτελέστηκε**: 219 tests OK· shifted membership 31.11%, bitvector 56.67%· όλες οι αποτυχίες target-absent |
| E14 | Paired Frontier Expansion | **Εκτελέστηκε**: 223 tests OK· shifted recall 31.11%→37.78%, bitvector 56.67%→70.00% στο 32k |
| E15 | Efficient Frontier Search | **Εκτελέστηκε**: 228 tests OK· learned/random-first χειρότερα από plain σε αμφότερες τις οικογένειες· **FAIL ως προς recall** |
| E16 | Search Efficiency Diagnostics | **Εκτελέστηκε**: 234 tests OK· plain καλύτερο σε shifted/bitvector, κανένα macro policy δεν βελτίωσε recall· diagnostic PASS, recall FAIL |
| E17 | Cost-Aware Search | **Εκτελέστηκε μετά το infinite-loop fix**: 240 tests OK, Plain ξεπερνά όλες τις macro/adaptive πολιτικές σε shifted και bitvector· recall improvement FAIL |
| E18 | Generator Architecture | **Εκτελέστηκε**: 245 tests OK, cost_ordered και plain ισοδύναμα στις μετρήσεις, learned μία απώλεια bitvector· recall gain FAIL |
| E19 | Semantic Frontier Diversification | **Εκτελέστηκε**: 250 tests OK· νέες signatures αλλά μεγάλη πτώση recall και semantic novelty/work· FAIL |
| E20 | Budget-Efficient Synthesis | **Εκτελέστηκε**: 255 tests OK· random portfolio unique signatures 440→449 αλλά recall χαμηλότερο σε shifted/bitvector· recall FAIL |

### E10.5 — καταγεγραμμένα αποτελέσματα

Τα παρακάτω προέρχονται από την έξοδο τερματικού που δόθηκε στη συζήτηση. Ολόκληρο το JSON αποτελεσμάτων είναι τοπικό/untracked, όχι αποθηκευμένο εδώ.

| Dataset | Query budget | Fixed exact | Random exact | Active exact |
|---|---:|---:|---:|---:|
| shifted | 8 | 0.1100 | 0.0967 | **0.1483** |
| shifted | 12 | 0.2017 | 0.2350 | **0.3183** |
| bitvector_grammar | 8 | 0.2800 | 0.3467 | **0.4550** |
| bitvector_grammar | 12 | 0.4800 | 0.5383 | **0.6000** |

### E11 — καταγεγραμμένα αποτελέσματα

Πηγή: έξοδος `run_e11_adaptive_queries.py` που δόθηκε στη συζήτηση. Tests: **198 OK**. Με budget 16:

| Dataset | Στρατηγική | Exact accuracy | Μέσα queries |
|---|---|---:|---:|
| shifted | fixed | 0.3183 | 10.14 |
| shifted | random | 0.3183 | 10.16 |
| shifted | active | 0.3183 | **9.02** |
| bitvector_grammar | fixed | 0.6000 | 11.29 |
| bitvector_grammar | random | 0.6000 | 10.62 |
| bitvector_grammar | active | 0.6000 | **9.06** |

**Υπολογισμένη εξοικονόμηση queries έναντι fixed:** περίπου 11.0% στο shifted και 19.8% στο bitvector_grammar. Η ισοδυναμία exact accuracy στο budget 16 δεν αποτελεί απόδειξη γενικής υπεροχής.

**Περιορισμοί:** Τα tasks είναι συνθετικά· uniqueness σημαίνει μοναδικότητα μέσα στο *frozen candidate frontier*, όχι εγγύηση σωστής λύσης. Η επιλογή query και η κατασκευή frontier έχουν υπολογιστικό κόστος που δεν περιλαμβάνεται στο mean_queries. Τα unit tests δεν υποκαθιστούν ανεξάρτητη επικύρωση. Τα αρχεία `results_e10_active_queries.json` και `results_e11_adaptive_queries.json` παραμένουν τοπικά εκτός Git, εκτός αν ενσωματωθούν ρητά.

## 3. Τρέχον πλάνο — E12 Confidence-Aware Stopping

**Ερευνητική ερώτηση:** Πότε μπορούμε να σταματήσουμε να ζητάμε παρατηρήσεις με ελεγχόμενο κίνδυνο σφάλματος και μικρότερο συνολικό κόστος;

- [x] Αρχικό εμπειρικό confidence score: Laplace-smoothed P(exact | family, strategy, unique) από calibration tasks. Δεν είναι εγγυημένη πιθανότητα επιτυχίας.
- [x] Φάση 3: τρεις διακριτές ομάδες seeds calibration/validation/test υλοποιήθηκαν· η νέα εκτέλεση εκκρεμεί.
- [x] Brier score, ECE-10, reliability bins και risk–coverage diagnostics υλοποιήθηκαν (Φάση 2 diagnostics εκτελέστηκαν: 207 tests OK).
- [ ] Σύγκριση fixed, random, E10 active, E11 unique-stop, E12 risk-aware σε κοινά seeds/tasks/frontier.
- [ ] Paired uncertainty intervals ανά dataset και αναφορά περιπτώσεων αποτυχίας.
- [ ] Καταγραφή query count **και** CPU/selection/frontier costs.
- [x] E12 Phase 1: tests και benchmark εκτελέστηκαν στο Mac (203 OK), οι μετρικές καταγράφηκαν. Επιπλέον validation και benchmarks εκκρεμούν.
- [ ] Απόφαση **GO / NO-GO** με βάση accuracy, calibration, efficiency και robustness.

**Απαραίτητη προϋπόθεση:** Το E12 δεν πρέπει να χρησιμοποιεί την πραγματική target truth table για την εκτίμηση confidence, πέρα από τα bits που αποκαλύφθηκαν με queries. Η πραγματική λύση επιτρέπεται μόνο για post-hoc evaluation.

### E12 — Φάση 1: κατάσταση υλοποίησης (2026-11-12)

- Κώδικας: `experiments/e06/run_e12_confidence_calibration.py` — commit `c3e4460`.
- Tests: `experiments/e06/tests/test_e12_confidence_calibration.py` — commit `01d8b1a`.
- Εμπειρικό μοντέλο με disjoint calibration/test seeds, Laplace smoothing και fallback prior 0.5 για άγνωστες ομάδες.
- Μετρικές: Brier score, ECE-10, exact rate, mean queries, unique rate.
- **Κατάσταση:** committed και **εκτελέστηκε από τον χρήστη**: 203 tests OK, benchmark έξοδος καταγράφηκε. Δεν πραγματοποιήθηκε ανεξάρτητη αναπαραγωγή.
- **Εκτέλεση:** `cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e12_confidence_calibration.py`.
- **Επόμενο:** διάγνωση χειρότερου Brier της active, calibration/validation/test split, risk–coverage, cost-aware policy και paired evaluation.

### E12 — Φάση 1: αποτελέσματα από Mac (2026-11-12)

Ο χρήστης εκτέλεσε `python3 -m unittest discover -s tests -q`: **203 tests, OK, 1.900 s**, και έπειτα `python3 run_e12_confidence_calibration.py`. Οι παρακάτω τιμές αντιγράφηκαν από την έξοδο, όχι από το πλήρες JSON.

| Dataset | Strategy | Exact | Brier ↓ | ECE-10 ↓ | Mean queries ↓ |
|---|---|---:|---:|---:|---:|
| shifted | fixed | 0.3000 | 0.1818 | 0.0157 | 10.05 |
| shifted | random | 0.3000 | 0.1782 | 0.0184 | 10.11 |
| shifted | active | 0.3000 | 0.2114 | 0.0377 | **9.00** |
| bitvector_grammar | fixed | 0.5933 | 0.1936 | 0.0174 | 11.31 |
| bitvector_grammar | random | 0.5933 | 0.1858 | 0.0122 | 10.59 |
| bitvector_grammar | active | 0.5933 | 0.2414 | 0.0126 | **9.04** |

**Ερμηνεία:** Με ίδια αναφερόμενη exact accuracy, active απαιτεί περίπου 10.4% λιγότερα queries από fixed στο shifted και 20.1% στο bitvector_grammar. Ωστόσο έχει **χειρότερο Brier** από fixed και στα δύο datasets (+0.0296 και +0.0478). Το μικρό ECE-10 δεν αναιρεί τον χειρότερο Brier: η βαθμονόμηση αξιολογείται με περισσότερες από μία μετρικές. Το αρχικό confidence είναι απλή εμπειρική πιθανότητα ανά (family, strategy, unique), όχι εξατομικευμένο αξιόπιστο risk estimator· δεν δικαιολογεί ακόμα autonomous risk-based stopping.

**Ερευνητικό gate:** E12 Phase 1 **PASS (implementation/tests ran)**, **NO-GO για risk-aware deployment** μέχρι να εξεταστούν calibration curves, risk–coverage, proper validation, statistical uncertainty και CPU costs. Το `results_e12_calibration.json` δημιουργήθηκε τοπικά και δεν έχει προστεθεί στο repository.

### E12 — Φάση 2: Calibration diagnostics (2026-11-12)

- **Κώδικας committed και εκτελέστηκε από τον χρήστη**: `experiments/e06/run_e12_calibration_diagnostics.py` (commit `3007c18`) και `experiments/e06/tests/test_e12_calibration_diagnostics.py` (commit `0ac56e8`).
- Χρησιμοποιεί τα ίδια disjoint calibration/test seeds και το ίδιο confidence model της Φάσης 1.
- Προσθέτει reliability bins (πλήθος/μέσο confidence/accuracy), risk–coverage για **προκαθορισμένα** thresholds και diagnostics ανά stop reason (unique/budget/frontier_empty).
- **Δεν** βελτιστοποιεί threshold στο test set, δεν κάνει ακόμη αυτόνομη διακοπή και δεν εγγυάται επίπεδο κινδύνου.
- Εκτέλεση: `cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e12_calibration_diagnostics.py`.
- Τοπικό output: `results_e12_diagnostics.json` δημιουργήθηκε σύμφωνα με την έξοδο τερματικού (untracked).
- Επόμενο: αξιολόγηση καμπυλών και confidence model, ξεχωριστό validation split, paired uncertainty και μέτρηση CPU.

### E12 — Φάση 2: αναφερθέντα αποτελέσματα (2026-11-12)

Ο χρήστης εκτέλεσε **207 tests σε 3.686 s — OK** και το `run_e12_calibration_diagnostics.py`. Ακολουθούν οι τιμές από το Terminal, όχι από ανεξάρτητη επανεκτέλεση ή από το πλήρες JSON.

| Dataset | Strategy | Brier ↓ | ECE-10 ↓ | Mean queries ↓ | Unique | Frontier empty |
|---|---|---:|---:|---:|---:|---:|
| shifted | fixed | 0.1818 | 0.0157 | 10.05 | 228 | 72 |
| shifted | random | 0.1782 | 0.0184 | 10.11 | 221 | 79 |
| shifted | active | 0.2114 | 0.0377 | **9.00** | 300 | 0 |
| bitvector_grammar | fixed | 0.1936 | 0.0174 | 11.31 | 264 | 36 |
| bitvector_grammar | random | 0.1858 | 0.0122 | 10.59 | 259 | 41 |
| bitvector_grammar | active | 0.2414 | 0.0126 | **9.04** | 300 | 0 |

**Κρίσιμη παρατήρηση:** Η active σταματά με έναν υποψήφιο σε 300/300 tasks ανά οικογένεια, αλλά η Phase 1 αναφέρει exact accuracy μόλις 0.3000 (shifted) και 0.5933 (bitvector). Το frontier uniqueness **δεν** πιστοποιεί correctness. Οι άλλες στρατηγικές έχουν frontier-empty failures. Η active εμφανίζει χειρότερο Brier από fixed και στα δύο datasets, παρά τα λιγότερα queries.

**Εκκρεμότητες:** Δεν έχουμε δει ακόμη τις πραγματικές risk–coverage curves ή τα reliability bins από το JSON· η έξοδος Terminal εμφανίζει μόνο aggregate metrics και stop reasons. Επομένως δεν επιτρέπεται ισχυρισμός για ασφαλές confidence threshold. Επόμενο ερευνητικό βήμα: explicit frontier-miss diagnosis, validation-only threshold selection και paired risk–coverage αξιολόγηση.

### E12 — Φάση 3: Validation-only risk gate (2026-11-12)

- Κώδικας: `experiments/e06/run_e12_risk_gate.py` — commit `a8f270a`.
- Tests: `experiments/e06/tests/test_e12_risk_gate.py` — commit `5d22f2a`.
- **Κατάσταση:** committed στο GitHub, **εκτελέστηκε από τον χρήστη** (213 tests OK).
- Disjoint seed sets: calibration 16000–16007, validation 16008–16013, test 16014–16019.
- Laplace confidence model fitted μόνο στο calibration. Validation επιλέγει threshold με approximate Wilson upper bound <= 0.20, τουλάχιστον 20 accepted tasks. Το test **δεν** χρησιμοποιείται για threshold selection.
- Αν κανένα threshold δεν ικανοποιεί τα κριτήρια, το σύστημα επιλέγει **abstain_all**.
- Διαγνωστικά: coverage, selective risk, approximate Wilson bound, wrong unique και empty frontier.
- **Σημαντικό:** Πρόκειται για post-query **accept/abstain** gate, όχι adaptive early stopping. Τα Wilson intervals δεν αποτελούν formal risk guarantee, ειδικά επειδή τα tasks μοιράζονται seeds.
- Εκτέλεση: `cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e12_risk_gate.py`.
- Local/untracked JSON: `results_e12_risk_gate.json` δημιουργήθηκε σύμφωνα με την έξοδο του χρήστη.
- Επόμενα: αξιολόγηση test risk/coverage, paired seed-level uncertainty, frontier membership audit, CPU accounting και μόνο μετά σχεδιασμός online stopping.

### E12 — Φάση 3: αποτελέσματα risk gate (2026-11-12)

Ο χρήστης εκτέλεσε **213 tests σε 2.006 s — OK** και το `run_e12_risk_gate.py`. Οι τιμές είναι από την έξοδο του Terminal, όχι από ανεξάρτητη αναπαραγωγή.

| Dataset | Strategy | Validation threshold | Test coverage | Test risk | Wrong unique / unique |
|---|---|---|---:|---|---:|
| shifted | fixed | None (abstain_all) | 0.0 | None | 84 / 140 |
| shifted | random | None (abstain_all) | 0.0 | None | 84 / 140 |
| shifted | active | None (abstain_all) | 0.0 | None | 124 / 180 |
| bitvector_grammar | fixed | None (abstain_all) | 0.0 | None | 54 / 156 |
| bitvector_grammar | random | None (abstain_all) | 0.0 | None | 51 / 153 |
| bitvector_grammar | active | None (abstain_all) | 0.0 | None | 78 / 180 |

**Απόφαση: NO-GO για αυτόνομη αποδοχή λύσεων** με το σημερινό confidence model και target risk 20%. Η μηδενική κάλυψη δεν αποτελεί evidence of low risk· το selective risk είναι undefined (δεν έγιναν αποδεκτές λύσεις). Τα λάθη μοναδικότητας δείχνουν ότι η σύγκλιση του frontier δεν συνεπάγεται correctness. Δεν γνωρίζουμε ακόμη αν η πραγματική λύση υπήρχε στο αρχικό frontier — απαιτείται ειδικό audit.

**Επόμενο:** frontier membership / representation audit, error taxonomy, πλουσιότερα non-oracle confidence features, ξεχωριστό validation και ανεξάρτητο test. Δεν αλλάζουμε το 20% risk criterion απλώς για να αυξήσουμε coverage.

### E13 — Frontier Quality & Error Diagnosis (2026-11-12)

**Ερευνητική ερώτηση:** Οι αποτυχίες οφείλονται σε απουσία της ακριβούς target Boolean συνάρτησης από το αρχικό frozen frontier ή σε εσφαλμένη επιλογή μεταξύ διαθέσιμων υποψηφίων;

- Κώδικας: `experiments/e06/run_e13_frontier_audit.py` — commit `047c2b6`.
- Tests: `experiments/e06/tests/test_e13_frontier_audit.py` — commit `54e8b34`.
- **Κατάσταση:** committed και εκτελέστηκε από τον χρήστη: **219 tests OK (1.848 s)**.
- Για κάθε target γίνεται post-hoc έλεγχος αν η 16-bit truth table του υπάρχει στο αρχικό frontier, πριν από filtering με queries.
- Failure taxonomy: exact, target absent, frontier empty despite target present, wrong candidate despite target present, unresolved despite target present.
- Αξιολογούνται fixed/random/active στο ίδιο frozen frontier. Η membership πρέπει να είναι ίδια μεταξύ στρατηγικών στο ίδιο seed/task.
- **Αποφυγή leakage:** το target truth table χρησιμοποιείται στο audit μόνο για post-hoc scoring και ποτέ για κατασκευή frontier ή επιλογή query.
- Εντολή: `cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e13_frontier_audit.py`.
- Local/untracked output: `results_e13_frontier_audit.json` δημιουργήθηκε σύμφωνα με την έξοδο του χρήστη.
- Περιορισμός: membership σημαίνει ισοδύναμη truth table σε 16 εισόδους, όχι ταυτόσημο AST ή γενίκευση σε πραγματικά προγράμματα.
- **Επόμενο gate:** ανάλογα με το ποσοστό target-absent, αποφασίζουμε αν πρέπει πρώτα να αυξηθεί frontier recall ή να βελτιωθεί candidate discrimination. Χωρίς νέα πειραματικά δεδομένα δεν δηλώνεται επιτυχία.

### E13 — Αναφερθέντα αποτελέσματα (2026-11-12)

Ο χρήστης εκτέλεσε **219 tests σε 1.848 s — OK** και `run_e13_frontier_audit.py`. Οι παρακάτω αριθμοί προέρχονται από την έξοδο του Terminal, όχι από ανεξάρτητη επανεκτέλεση ή έλεγχο του πλήρους JSON.

| Dataset | Tasks | Target present | Target absent | Exact | Wrong despite target present |
|---|---:|---:|---:|---:|---:|
| shifted | 180 | 56 (31.11%) | 124 (68.89%) | 56 (31.11%) | 0 |
| bitvector_grammar | 180 | 102 (56.67%) | 78 (43.33%) | 102 (56.67%) | 0 |

Οι τιμές membership και exact είναι ίδιες για fixed/random/active. Οι `wrong_unique` μετρήσεις διαφέρουν ανά στρατηγική: shifted 84/84/124, bitvector 54/51/78 (fixed/random/active). **Και στις δύο οικογένειες, όλες οι μη-exact εργασίες ταξινομήθηκαν target_absent_from_frontier**, χωρίς `wrong_candidate_despite_target_present` ή `frontier_empty_despite_target_present`.

**Ερμηνεία:** Στο συγκεκριμένο frozen-frontier benchmark, ο περιοριστικός παράγοντας είναι το frontier recall. Όταν η σωστή 16-bit Boolean συνάρτηση περιλαμβάνεται στο frontier, όλες οι στρατηγικές την ανακτούν. Αυτό δεν εγγυάται ότι το ίδιο θα ισχύει σε διαφορετικά seeds, search budgets, γλώσσες προγραμμάτων ή πραγματικά tasks.

**Απόφαση:** E13 diagnostic milestone PASS (user-reported tests/benchmark), **NO-GO** για risk-aware autonomous acceptance. Επόμενο πείραμα: frontier expansion σε κοινά seeds και με ελεγχόμενο work/attempt budget, σύγκριση recall, exact, CPU και cost, χωρίς target-aware search.

### E14 — Frontier Expansion (2026-11-17)

- Κώδικας: `experiments/e06/run_e14_frontier_expansion.py` — commit `5b5d5e6`.
- Tests: `experiments/e06/tests/test_e14_frontier_expansion.py` — commit `b23381a`.
- **Κατάσταση:** committed και **εκτελέστηκε από τον χρήστη**: 223 tests OK σε 1.856 s· benchmark results αναφέρθηκαν.
- Paired sweep στο ίδιο seed/task/training: baseline `(work=8000, attempts=2000)`, expanded `(16000,4000)` και `(32000,8000)`. Διατηρείται ίδιο generator και `deep_depth=7`.
- Αναφορά: per-family target truth-table membership/recall, paired gains/losses, frontier build CPU elapsed seconds, actual work, attempts, unique signatures.
- Τα targets **δεν** επηρεάζουν το candidate generation. Χρησιμοποιούνται μόνο στο post-hoc audit.
- **Περιορισμός:** αλλάζουν ταυτόχρονα work budget και attempt cap· δεν μπορεί να αποδοθεί τυχόν διαφορά αποκλειστικά σε έναν πόρο. Δεν περιλαμβάνεται χρόνος εκπαίδευσης και query selection.
- Εκτέλεση: `cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e14_frontier_expansion.py`.
- Local output: `results_e14_frontier_expansion.json` δημιουργήθηκε σύμφωνα με την έξοδο τερματικού (untracked).
- Ερευνητικό gate: αύξηση recall με σαφή καταγραφή πρόσθετου κόστους. Αν η αύξηση budget δεν βελτιώνει ουσιαστικά recall, θα χρειαστεί αλλαγή generator/vocabulary/depth αντί για απλή αύξηση compute.

### E14 — Αποτελέσματα από Mac (2026-11-17)

Ο χρήστης ανέφερε `Ran 223 tests in 1.856s — OK` και εκτέλεσε το `run_e14_frontier_expansion.py`. Οι τιμές προέρχονται από την έξοδο Terminal, όχι από ανεξάρτητη αναπαραγωγή ή έλεγχο του πλήρους JSON.

| Dataset | Work / attempts cap | Recall | Gain vs baseline | New targets | Lost targets |
|---|---|---:|---:|---:|---:|
| shifted | 8000 / 2000 | 0.3111 | 0 | 0 | 0 |
| shifted | 16000 / 4000 | 0.3333 | +0.0222 | 4 | 0 |
| shifted | 32000 / 8000 | 0.3778 | +0.0667 | 12 | 0 |
| bitvector_grammar | 8000 / 2000 | 0.5667 | 0 | 0 | 0 |
| bitvector_grammar | 16000 / 4000 | 0.6389 | +0.0722 | 13 | 0 |
| bitvector_grammar | 32000 / 8000 | 0.7000 | +0.1333 | 24 | 0 |

| Work/attempt cap | Mean actual work | Mean attempts | Mean unique signatures | Mean frontier seconds |
|---|---:|---:|---:|---:|
| 8000 / 2000 | 7995 | 1471 | 440 | 0.0015 |
| 16000 / 4000 | 16000 | 2636 | 632 | 0.0026 |
| 32000 / 8000 | 28866 | 4474 | 893 | 0.0048 |

**Ερμηνεία:** 36 additional covered tasks στα 360 συνολικά (12 shifted, 24 bitvector), χωρίς observed lost targets. Το μεγαλύτερο arm κατανάλωσε 28,866 work αντί για 32,000, με ~3.61× baseline work, ~3.04× attempts και ~2.03× unique signatures. Οι χρόνοι είναι μικροί, εξαρτώνται από τη συγκεκριμένη εκτέλεση Mac και **δεν** μετρούν training/query overhead. Αλλάζουν μαζί work cap και attempt cap. Δεν υπάρχει ακόμη confidence interval ή ανεξάρτητο held-out seed replication.

**Απόφαση:** E14 benchmark **PASS ως διαγνωστικό frontier expansion**, αλλά **NO-GO για autonomous risk-aware acceptance** (E12). Επόμενο: συγκρίσιμες πολιτικές παραγωγής frontier κάτω από ίσο πραγματικό compute, και per-seed paired uncertainty. Δεν αποδίδουμε την αύξηση σε καλύτερο αλγόριθμο: ήταν περισσότερο search.

### E15 — Efficient Frontier Search (2026-11-18)

- Κώδικας: `experiments/e06/run_e15_search_policies.py` — commit `1b23cae`.
- Tests: `experiments/e06/tests/test_e15_search_policies.py` — commit `ee9a33a`.
- **Κατάσταση:** committed και εκτελέστηκε από τον χρήστη: **228 tests OK σε 1.945 s**, benchmark ολοκληρώθηκε.
- Τρεις target-blind πολιτικές: `plain` (E14 baseline), `learned_first` (50% caps learned macro stream + remaining plain stream), `random_first` (50% caps random macro stream + remaining plain stream).
- Ίδια source training, test seeds/tasks, `work cap=8000`, `attempt cap=2000`, `deep_depth=7`. Το κόστος επανεκκίνησης και τα duplicates χρεώνονται κανονικά.
- Paired target membership/recall, new/lost targets έναντι plain, actual work/attempts, unique signatures και elapsed frontier time.
- **Κρίσιμη διευκρίνιση:** ίσα **ανώτατα όρια**, όχι απαραίτητα ίση πραγματική κατανάλωση work/attempts. Χωρίς ανεξάρτητο normalization ή confidence intervals, το αποτέλεσμα θα είναι exploratory.
- Τα target truth tables χρησιμοποιούνται μόνο για post-hoc scoring. Το learned vocabulary προέρχεται από source training.
- Εκτέλεση: `cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e15_search_policies.py`.
- Τοπικό output: `results_e15_search_policies.json` δημιουργήθηκε σύμφωνα με την έξοδο τερματικού (untracked).
- Gate: συγκρίνουμε recall και realized cost. Αύξηση recall με μεγαλύτερο πραγματικό work δεν τεκμηριώνει compute efficiency χωρίς πρόσθετο matched-cost audit.

### E15 — Αναφερθέντα αποτελέσματα (2026-11-18)

Ο χρήστης εκτέλεσε το suite και το benchmark: **228 tests OK, 1.945 s**. Τα αποτελέσματα προέρχονται από το Terminal· δεν έγινε ανεξάρτητη επανεκτέλεση ή επιθεώρηση του πλήρους JSON.

| Family | Policy | Recall | Δ vs plain (pp) | New | Lost |
|---|---|---:|---:|---:|---:|
| shifted | plain | 0.3111 | 0 | 0 | 0 |
| shifted | learned_first | 0.2056 | -10.56 | 3 | 22 |
| shifted | random_first | 0.1833 | -12.78 | 3 | 26 |
| bitvector_grammar | plain | 0.5667 | 0 | 0 | 0 |
| bitvector_grammar | learned_first | 0.4611 | -10.56 | 3 | 22 |
| bitvector_grammar | random_first | 0.4444 | -12.22 | 1 | 23 |

| Policy | Mean actual work | Mean attempts | Mean unique signatures | Mean frontier seconds |
|---|---:|---:|---:|---:|
| plain | 7995 | 1471 | 440 | 0.00154 |
| learned_first | 7997.2 | 1461.7 | 329.5 | 0.00149 |
| random_first | 7997 | 1467 | 318.8 | 0.00150 |

**Gate:** E15 benchmark completed, **FAIL για τον στόχο recall improvement**. Το ενιαίο `work cap` είναι περίπου ισότιμο ως προς την πραγματική κατανάλωση, αλλά τα attempts και οι signature counts διαφέρουν. Τα elapsed milliseconds είναι μη αξιόπιστη ένδειξη για μικρές διαφορές performance χωρίς repeated timing.

**Ερμηνεία/υπόθεση, όχι αποδεδειγμένη αιτία:** Οι two-phase στρατηγικές ξεκινούν με macro-vocabulary search που περιέχει και τα βασικά primitives, και κατόπιν επανεκκινούν plain stream. Το κόστος επανάληψης χρεώνεται· πιθανόν χάνεται budget σε επαναλαμβανόμενο search και περιορίζεται η εμβάθυνση. Οι παρόντες counters δεν διαχωρίζουν cross-stream duplicates και gained novelty ανά φάση. Το αποτέλεσμα δεν αποδεικνύει ότι τα learned macros είναι γενικά μη χρήσιμα.

**Επόμενο βήμα προτεραιότητας:** E16 instrumentation + shared-frontier or non-restarting policy controlled experiment. Μετρήσεις ανά phase για novelty, cross-stream duplication, AST-work, depth coverage, paired recall σε χωριστά seeds. Μη χρησιμοποιηθεί το E15 test set για εκπαίδευση ή ad-hoc policy selection χωρίς νέα held-out δεδομένα. **E12 autonomous acceptance παραμένει NO-GO.**

### E16 — Search Efficiency Diagnostics (2026-11-19)

- Κώδικας `experiments/e06/run_e16_search_diagnostics.py` (commit `7704e6f`), tests `experiments/e06/tests/test_e16_search_diagnostics.py` (commit `89c081c`).
- **Κατάσταση:** Github committed και **εκτελέστηκε από τον χρήστη**: 234 tests OK σε 1.825s· benchmark ολοκληρώθηκε.
- Νέα seeds `17000–17005`, χωριστά από E15 (`16014–16019`).
- Πολιτικές: `plain`, `learned_restart`, `learned_continuous`, `random_restart`, `random_continuous`.
- Ίδια global caps (work 8000, attempts 2000) και depth 7. Καταγράφονται per-phase work, attempts, novelty, within-stream duplicate attempts, global duplicate attempts, depth-attempt histogram και frontier time.
- Το `learned_continuous` / `random_continuous` είναι ένα stream με macro vocabulary, **όχι** απολύτως ισοδύναμο με ένα κοινό shared-frontier search. Επομένως δεν αποτελεί από μόνο του αιτιώδη απομόνωση του κόστους restart.
- `duplicates_across_global_frontier` περιλαμβάνει και within-stream duplicates· οι δύο counters δεν πρέπει να αθροίζονται.
- Paired recall και new/lost target membership συγκρίνονται post-hoc. Τα target truth tables δεν επηρεάζουν την αναζήτηση.
- **Εκτέλεση:** `cd ~/Projects/Noesis && git pull origin research/e06-program-synthesis && cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e16_search_diagnostics.py`.
- Local JSON `results_e16_search_diagnostics.json`. Χωρίς ανεξάρτητο replication ή seed-cluster uncertainty, τα αποτελέσματα είναι exploratory. Το E12 NO-GO παραμένει.

### E16 — Αποτελέσματα Terminal (2026-11-19)

**Πηγή:** έξοδος Mac που κοινοποιήθηκε στη συζήτηση. `Ran 234 tests in 1.825s — OK` και `run_e16_search_diagnostics.py` ολοκληρώθηκε, output `results_e16_search_diagnostics.json`. Το πλήρες JSON δεν έχει ελεγχθεί ούτε έγινε ανεξάρτητη επανεκτέλεση.

| Family | Policy | Recall | Gain vs plain (pp) | Newly covered | Lost coverage |
|---|---|---:|---:|---:|---:|
| shifted | plain | 0.3333 | 0 | 0 | 0 |
| shifted | learned_restart | 0.2222 | -11.11 | 6 | 26 |
| shifted | learned_continuous | 0.2111 | -12.22 | 8 | 30 |
| shifted | random_restart | 0.1667 | -16.67 | 2 | 32 |
| shifted | random_continuous | 0.1833 | -15.00 | 7 | 34 |
| bitvector_grammar | plain | 0.5000 | 0 | 0 | 0 |
| bitvector_grammar | learned_restart | 0.4722 | -2.78 | 7 | 12 |
| bitvector_grammar | learned_continuous | 0.4389 | -6.11 | 8 | 19 |
| bitvector_grammar | random_restart | 0.4167 | -8.33 | 1 | 16 |
| bitvector_grammar | random_continuous | 0.4389 | -6.11 | 8 | 19 |

| Policy | Mean work | Mean attempts | Mean unique signatures | Global duplicate attempts | Phase novelty |
|---|---:|---:|---:|---:|---|
| plain | 7995 | 1471 | 440 | 1031 | [440] |
| learned_restart | 7997.2 | 1456.3 | 355.3 | 1101 | [205, 150.3] |
| learned_continuous | 7996.3 | 1158.3 | 321.7 | 836.7 | [321.7] |
| random_restart | 7997.3 | 1470.2 | 314.2 | 1156 | [171.5, 142.7] |
| random_continuous | 7996.3 | 1142.3 | 317.2 | 825.2 | [317.2] |

**Ερμηνεία:** Με περίπου ίδιο actual AST-work (~7995–7997), οι continuous policies καταναλώνουν λιγότερα attempts: learned ~1158 vs plain 1471 και random ~1142. Αυτό συνεπάγεται κατά μέσο όρο ακριβότερες generated expressions, με λιγότερες μοναδικές truth-table signatures. Η πολιτική continuous δεν είναι ελεγχόμενο ablation του restart (αλλάζει vocabulary και allocation). Το `global duplicate attempts` περιλαμβάνει within-stream duplicates, και πρέπει να αποφεύγεται η ανεξάρτητη άθροισή τους.

**Gate:** E16 diagnostic benchmark **PASS**, αλλά στόχος recall improvement **FAIL**. Το plain είναι καλύτερο και στα δύο datasets. Πιθανός μηχανισμός: macro vocabulary αυξάνει average candidate cost / περιορίζει semantic novelty ανά work· πρόκειται για υπόθεση μερικώς υποστηριζόμενη από τη σχέση attempts/work, όχι απόδειξη αιτιότητας. Απαιτείται cost-normalized semantic novelty audit, candidate depth/cost distribution, targeted generator redesign και επανάληψη σε νέα seeds πριν claim transfer. Η αποδοχή λύσεων του E12 παραμένει **NO-GO**.

### E17 — Cost-Aware Search (2026-11-19)

- Κώδικας `experiments/e06/run_e17_cost_aware.py` (commit `8c9a4fa`), tests `experiments/e06/tests/test_e17_cost_aware.py` (commit `b08eb31`).
- **Κατάσταση:** πρώτη προσπάθεια tests διακόπηκε με KeyboardInterrupt· benchmark δεν επαληθεύτηκε. Διορθώθηκε ο βρόχος και προστέθηκαν regression tests· επανεκτέλεση εκκρεμεί.
- Πολιτικές: `plain`, `learned_continuous`, `random_continuous`, `learned_adaptive`, `random_adaptive`. Τα adaptive policies διατηρούν δύο persistent streams, κάνουν προκαθορισμένο warm-up και επιλέγουν επόμενο stream βάσει `novel_global / chunk_AST_work`, χωρίς target labels.
- Νέα exploratory seeds `18000–18005`. Ίδια global work/attempt caps 8000/2000, depth 7, chunk work 500. Καταγράφονται candidate-cost/depth histograms, per-phase novelty, duplicates και actual resource consumption.
- **Περιορισμός σχεδιασμού:** αν το επόμενο candidate δεν χωρά στο chunk, επιτρέπεται single-candidate fallback με διαθέσιμο global work· το chunk είναι στόχος, όχι απόλυτο όριο. Η last-chunk efficiency είναι θορυβώδης και το adaptive policy δεν είναι εκπαιδευμένο ή επικυρωμένο.
- Η σύγκριση γίνεται σε κοινά caps, **όχι υποχρεωτικά ίση actual work**. Τα learned macros έχουν source training cost που δεν προσμετράται. Τα targets χρησιμοποιούνται μόνο για post-hoc recall.
- Εκτέλεση: `cd ~/Projects/Noesis && git pull origin research/e06-program-synthesis && cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e17_cost_aware.py`.
- Local output: `results_e17_cost_aware.json` (untracked).
- Gate: η adaptive πολιτική πρέπει να ξεπεράσει το plain recall χωρίς δυσανάλογο actual work, και να επαληθευτεί σε ανεξάρτητα seeds πριν claim βελτίωσης. E12 autonomous acceptance **NO-GO**.

### E17 — Debugging exhausted-stream infinite loop (2026-11-22)

- Ο χρήστης διέκοψε το test_budget_and_accounting με KeyboardInterrupt στο run_e17_cost_aware.py:47. Δεν ολοκληρώθηκε το test suite ή benchmark.
- Root cause: στις nonadaptive πολιτικές το εξαντλημένο μοναδικό επιλέξιμο stream επανεπιλέγεται χωρίς αύξηση work ή attempts, προκαλώντας infinite loop.
- Fix: explicit guard για exhausted selectable arms και break αντί continue για fixed policies. Commits 749a6cc και 8ba3bfc.
- Regression tests: depth=1 και μεγάλα caps ελέγχουν τερματισμό fixed arms (6 attempts) και adaptive arms (12 attempts), commit e46e5f5.
- Status: τα διορθωμένα tests δεν έχουν ακόμη εκτελεστεί από τον χρήστη ή ανεξάρτητα· καμία δήλωση PASS.
- Εντολές επανεκτέλεσης: cd ~/Projects/Noesis && git pull origin research/e06-program-synthesis && cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e17_cost_aware.py.
- E12 acceptance NO-GO παραμένει.

### E17 — Verified user-run results (2026-11-22)

Μετά τα commits 8ba3bfc / e46e5f5, ο χρήστης έτρεξε `python3 -m unittest discover -s tests -q`: **Ran 240 tests in 1.873s — OK**, και ολοκλήρωσε το `run_e17_cost_aware.py`. Το Terminal ανέφερε output `results_e17_cost_aware.json`· το πλήρες JSON δεν επιθεωρήθηκε ανεξάρτητα.

| Family | Policy | Recall | New vs plain | Lost vs plain |
|---|---|---:|---:|---:|
| shifted | plain | 0.3500 | 0 | 0 |
| shifted | learned_continuous | 0.3000 | 10 | 19 |
| shifted | random_continuous | 0.2056 | 5 | 31 |
| shifted | learned_adaptive | 0.2944 | 5 | 15 |
| shifted | random_adaptive | 0.2333 | 1 | 22 |
| bitvector_grammar | plain | 0.4667 | 0 | 0 |
| bitvector_grammar | learned_continuous | 0.4222 | 7 | 15 |
| bitvector_grammar | random_continuous | 0.4000 | 6 | 18 |
| bitvector_grammar | learned_adaptive | 0.4278 | 3 | 10 |
| bitvector_grammar | random_adaptive | 0.4444 | 2 | 6 |

| Policy | Mean work | Mean attempts | Mean unique | Novel / 1000 work | Mean duplicates |
|---|---:|---:|---:|---:|---:|
| plain | 7995 | 1471 | 440 | 55.03 | 1031 |
| learned_continuous | 7993 | 1133.2 | 321 | 40.16 | 812.2 |
| random_continuous | 7996.2 | 1149.8 | 324.5 | 40.58 | 825.3 |
| learned_adaptive | 7998 | 1446.7 | 364.5 | 45.57 | 1082.2 |
| random_adaptive | 7998.2 | 1491 | 358 | 44.76 | 1133 |

**Gate:** post-fix test suite PASS; benchmark executed; E17 recall-improvement FAIL in both synthetic families. Plain has best recall and most unique signatures per work. New targets under some macro policies show complementary coverage, not net gain. Training expense excluded; equal caps do not ensure equal realized attempts; seed-level uncertainty not calculated. E12 autonomous-acceptance gate remains NO-GO.

**Next:** Avoid more heuristic scheduler tuning on these evaluation seeds. A separate generator-level study should compare cost-ordered enumeration, explicit macro cost regularization, and union/portfolio selection at controlled compute, with source-only policy selection and genuinely unseen evaluation seeds.

### E18 — Generator Architecture (2026-11-22)

- Code `experiments/e06/run_e18_generator_architecture.py`, commit `b5d24b5`; tests `experiments/e06/tests/test_e18_generator_architecture.py`, commit `124e1b6`.
- **Κατάσταση:** μετά το commit ο χρήστης εκτέλεσε **245 tests OK σε 1.856s** και benchmark. Diagnostic execution PASS, recall improvement FAIL.
- Νέα seeds 19000–19005, κοινά resource caps 8000 AST-work / 2000 attempts, max_cost 13, macro_cost_cap 5.
- Policies: E17 plain baseline, cost_ordered (bottom-up by expanded AST cost), cost_ordered_learned, cost_ordered_random.
- Ο cost-ordered enumerator διατηρεί έναν canonical representative ανά 16-bit truth table και συνθέτει μόνο από ήδη αποδεκτές cost layers. Όλες οι candidate attempts, και οι duplicates, χρεώνονται με το πραγματικό expanded AST cost.
- Macros επιτρέπονται ως seeds μόνο αν cost <= 5, χρεώνονται με το πραγματικό cost, δεν συμπιέζονται σε depth=1 ως cost=1. Η μέθοδος δεν αποτελεί ακόμη πλήρες shared-frontier portfolio· συγκρίνει cost-ordering και macro-seed variants.
- Κίνδυνος/περιορισμός: η προετοιμασία candidate batch δεν περιλαμβάνεται στο AST-work counter· μπορεί να διαφέρει το CPU cost. Επίσης η seed ordering και το max_cost επηρεάζουν recall. Τα results είναι exploratory.
- Execution: `cd ~/Projects/Noesis && git pull origin research/e06-program-synthesis && cd experiments/e06 && python3 -m unittest discover -s tests -q && python3 run_e18_generator_architecture.py`.
- Output: `results_e18_generator_architecture.json`. E12 autonomous acceptance NO-GO.

### E18 — Αναφερθέντα αποτελέσματα (2026-11-22)

**Πηγή:** terminal του χρήστη. `Ran 245 tests in 1.856s — OK`, `run_e18_generator_architecture.py` ολοκληρώθηκε και παρήχθη το `results_e18_generator_architecture.json`. Το πλήρες JSON δεν έχει ελεγχθεί ανεξάρτητα.

| Family | Policy | Recall | New vs plain | Lost vs plain |
|---|---|---:|---:|---:|
| shifted | plain | 0.3333 | 0 | 0 |
| shifted | cost_ordered | 0.3333 | 0 | 0 |
| shifted | cost_ordered_learned | 0.3333 | 0 | 0 |
| shifted | cost_ordered_random | 0.3333 | 0 | 0 |
| bitvector_grammar | plain | 0.5833 | 0 | 0 |
| bitvector_grammar | cost_ordered | 0.5833 | 0 | 0 |
| bitvector_grammar | cost_ordered_learned | 0.5778 | 0 | 1 |
| bitvector_grammar | cost_ordered_random | 0.5833 | 0 | 0 |

| Policy | Mean work | Attempts | Unique signatures | Novel/1000 work |
|---|---:|---:|---:|---:|
| plain | 7995 | 1471 | 440 | 55.03 |
| cost_ordered | 7995 | 1471 | 440 | 55.03 |
| cost_ordered_learned | 7996.8 | 1473 | 438.5 | 54.83 |
| cost_ordered_random | 7996.8 | 1473 | 439.5 | 54.96 |

**Source code audit:** το `Stream._candidates()` ήδη παράγει πρώτα atoms, μετά NOT των accepted depth d−1, έπειτα binary compositions από προηγούμενες depth-layers. Επειδή κάθε `Program.cost` ισούται με τον αριθμό expanded AST nodes για τις primitive συνθέσεις, η depth κατάταξη αυτών των candidates συμπίπτει με το expanded cost. Η E18 `cost_ordered()` χρησιμοποιεί ακριβώς αντίστοιχα depth/cost layers και semantic deduplication, επομένως η ισότητα plain/cost_ordered είναι αναμενόμενη και δεν συνιστά ανεξάρτητη αρχιτεκτονική βελτίωση.

**Caution:** Η ισότητα συγκεντρωτικών μετρικών και paired target membership δεν αποδεικνύει αυστηρά ισότητα όλων των frontier signatures/σειράς· χρειάζεται explicit set-equality audit. Η ταξινόμηση macros ως seed candidates, παρότι χρεώνονται στο πραγματικό expanded cost, γίνεται πριν τις cost layers· επομένως το macro variant δεν είναι globally strictly cost-ordered όταν περιέχει macros cost>1.

**Gate:** test suite PASS, benchmark PASS, recall gain FAIL. E12 autonomous acceptance NO-GO. Επόμενη έρευνα: πραγματικά διαφορετική candidate-generation policy με explicit frontier set equality, resource accounting, και νέα evaluation seeds. Αποφυγή επανάληψης ισοδύναμων enumeration orders.

## 4. Ορισμός ολοκλήρωσης / Definition of Done

Ένα milestone χαρακτηρίζεται **ολοκληρωμένο και επαληθευμένο** μόνο όταν:
1. Ο κώδικας και τα tests έχουν γίνει commit στο σωστό branch.
2. Έχει εκτελεστεί το test suite και έχει καταγραφεί το αποτέλεσμα.
3. Υπάρχει reproducible benchmark με seeds/config και baseline.
4. Έχουν αναφερθεί αρνητικά αποτελέσματα, περιορισμοί και πιθανά confounders.
5. Έχει ενημερωθεί το παρόν αρχείο με ημερομηνία, commit και απόφαση.

## 5. Κανόνες συντήρησης

- Ενημέρωση αυτού του αρχείου **σε κάθε ουσιαστικό milestone** και σε κάθε ολοκληρωμένο πείραμα.
- Δεν υπάρχει αυτόματη εκτέλεση ή ενημέρωση στο παρασκήνιο: η ενημέρωση γίνεται όταν συνεχίζουμε την εργασία με πρόσβαση στο repository.
- Πριν από κάθε αλλαγή: ανάγνωση της τρέχουσας έκδοσης στο GitHub, ώστε να μη χαθούν ενδιάμεσες ενημερώσεις.
- Κάθε ενημέρωση προσθέτει εγγραφή στο changelog και αναθεωρεί την κατάσταση/εκκρεμότητες.
- Τα untracked αρχεία αποτελεσμάτων στον Mac **δεν διαγράφονται ούτε προστίθενται μαζικά**.

## 6. Changelog

| Ημερομηνία | Αλλαγή | Επαλήθευση |
|---|---|---|
| 2026-12-07 | E20: 255 tests OK; random portfolio +9 unique signatures, χειρότερο target recall | Mac benchmark· novelty PASS / recall FAIL |
| 2026-12-07 | E19: 250 tests OK· random/diverse frontiers διαφορετικά αλλά πολύ χειρότερο recall, plain καλύτερο | Mac benchmark· diversification PASS / recall improvement FAIL |
| 2026-11-22 | E18: 245 tests OK; cost_ordered ταυτόσημα aggregate metrics με plain, learned lost 1 bitvector, κανένα gain | Mac benchmark· diagnostic PASS / recall gain FAIL |
| 2026-11-22 | E18: cost-ordered generator + expanded-cost macro controls | Commits b5d24b5, 124e1b6· execution pending |
| 2026-11-22 | E17: 240 tests OK after infinite-loop fix; plain wins all recall and novelty/work comparisons | Mac output; diagnostic PASS / improvement FAIL |
| 2026-11-22 | E17: KeyboardInterrupt λόγω exhausted fixed stream· fix και regression tests | Commits 749a6cc, 8ba3bfc, e46e5f5· retest pending |
| 2026-11-19 | E17: cost-aware persistent streams, per-chunk novelty/work, νέες seeds | Commits 8c9a4fa, b08eb31· execution pending |
| 2026-11-19 | E16: 234 tests OK, plain καλύτερο όλων, continuous δεν έλυσε την πτώση recall | Terminal benchmark· diagnostic PASS, recall FAIL |
| 2026-11-19 | E16: instrumentation και continuous/restart policy comparison σε νέα seeds | Commits 7704e6f, 89c081c· tests εκκρεμούν |
| 2026-11-18 | E15: 228 tests OK· plain υπερείχε learned_first/random_first, στόχος recall FAIL | Έξοδος Mac· E16 instrumentation προτεραιότητα |
| 2026-11-18 | E15: three target-blind vocabulary policies, shared caps, paired membership and cost telemetry | Commits 1b23cae, ee9a33a· execution pending |
| 2026-11-17 | E14: 223 tests OK, recall +6.67pp shifted / +13.33pp bitvector στο 32k, κόστος καταγράφηκε | Έξοδος Mac· E14 diagnostic PASS, E12 NO-GO |
| 2026-11-17 | E14: paired frontier budget sweep, cost telemetry και unit tests | Commits 5b5d5e6, b23381a· εκτέλεση εκκρεμεί |
| 2026-11-12 | E13: 219 tests OK, shifted 56/180 και bitvector 102/180 membership/exact, όλες οι αποτυχίες target absent | Έξοδος Mac· frontier recall bottleneck, NO-GO deployment |
| 2026-11-12 | E13: post-hoc frontier membership audit και failure taxonomy προστέθηκαν | Commits 047c2b6, 54e8b34· tests/benchmark εκκρεμούν |
| 2026-11-12 | E12 Phase 3: 213 tests OK, όλα τα thresholds None, coverage 0%, unique-wrong diagnostics | Έξοδος Mac· NO-GO για accept/abstain deployment |
| 2026-11-12 | E12 Phase 3: disjoint calibration/validation/test και validation-selected accept/abstain gate | Commits a8f270a, 5d22f2a· tests/benchmark εκκρεμούν |
| 2026-11-12 | E12 Phase 2: 207 tests OK, aggregate diagnostics και stop reasons καταγράφηκαν | Έξοδος Mac· risk–coverage curves στο JSON δεν έχουν ελεγχθεί |
| 2026-11-12 | E12 Phase 2: reliability bins, risk–coverage και stop-reason diagnostics προστέθηκαν | Commits 3007c18, 0ac56e8· tests/benchmark εκκρεμούν |
| 2026-11-12 | E12 Phase 1: 203 tests OK, held-out Brier/ECE/exact/queries καταγράφηκαν· active Brier χειρότερο | Αναφέρθηκε έξοδος Mac, δεν έγινε ανεξάρτητη αναπαραγωγή |
| 2026-11-12 | E12 Φάση 1: κώδικας calibration και tests στο GitHub· αναμένεται εκτέλεση | Δεν υπάρχουν ακόμη E12 αποτελέσματα |
| 2026-11-12 | Δημιουργία κεντρικού progress ledger, καταγραφή E10.5/E11 και σχεδίου E12 | Τα 192/198 tests και τα metrics αναφέρθηκαν από τον χρήστη· όχι ανεξάρτητη εκτέλεση |


### E19 — Semantic Frontier Diversification (2026-11-30)

- Code commit `4d31d27`, tests `8e23c9c`. Ο χρήστης εκτέλεσε **250 tests OK σε 1.828s** και ολοκλήρωσε το benchmark.
- Plain baseline έναντι random_parent και diverse_parent. Επιλογή δεύτερου parent από έως 8 affordable candidates με μέγιστη Hamming distance των 16-bit truth tables. Χωρίς target access ή macros στον generator.
- Seeds 20000–20005, caps 8000 AST-work / 2000 attempts. Paired recall, new/lost targets, explicit set equality και new/lost signatures, distance evaluations.
- AST-work δεν περιλαμβάνει CPU overhead επιλογής parents. Random control έχει διαφορετική κατανάλωση RNG. Exploratory, όχι ανεξάρτητη επικύρωση. E12 NO-GO.
- Output `results_e19_semantic_diversification.json`, επιβεβαιώθηκε από το Terminal· πλήρες JSON δεν επιθεωρήθηκε ανεξάρτητα. Benchmark ολοκληρωμένο, recall improvement FAIL.


### E19 — Αναφερθέντα αποτελέσματα Terminal (2026-12-07)

**Πηγή:** ο χρήστης κοινοποίησε την έξοδο του Mac: `Ran 250 tests in 1.828s — OK`, επιτυχής ολοκλήρωση `run_e19_semantic_diversification.py`, και εμφάνιση `Full results: results_e19_semantic_diversification.json`. Δεν έγινε ανεξάρτητη εκτέλεση ούτε επιθεώρηση ολόκληρου του JSON.

| Family | Policy | Recall | New vs plain | Lost vs plain |
|---|---|---:|---:|---:|
| shifted | plain | 0.3056 | 0 | 0 |
| shifted | random_parent | 0.0833 | 6 | 46 |
| shifted | diverse_parent | 0.0833 | 2 | 42 |
| bitvector_grammar | plain | 0.5833 | 0 | 0 |
| bitvector_grammar | random_parent | 0.2000 | 1 | 70 |
| bitvector_grammar | diverse_parent | 0.1722 | 1 | 75 |

| Policy | Mean AST-work | Attempts | Unique signatures | Duplicates | Distance evaluations | New signatures vs plain | Lost signatures vs plain |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain | 7995 | 1471 | 440 | 1031 | 0 | 0 | 0 |
| random_parent | 7999.5 | 231.5 | 154.83 | 76.67 | 0 | 109.5 | 394.67 |
| diverse_parent | 7999.5 | 268.5 | 124.17 | 144.33 | 1679.5 | 71.5 | 387.33 |

**Ερμηνεία:** η παραγωγή αλλάζει όντως το frontier (`equal_plain=0` για random/diverse σε όλα τα seeds), αλλά αποκτά πολύ λιγότερες μοναδικές υπογραφές ανά AST-work. Οι stochastic generators συνθέτουν συχνά μεγάλα ASTs, καταναλώνοντας τον ίδιο περίπου προϋπολογισμό με 4–6 φορές λιγότερα attempts. Ο στόχος recall improvement απέτυχε και στις δύο οικογένειες. Το `diverse_parent` επιβαρύνεται με μη χρεωμένο στο AST-work overhead Hamming distance και δεν υπερτερεί του `random_parent`.

**Μεθοδολογικές επιφυλάξεις:** το E19 παράγει target-blind candidates αλλά οι επιλογές γονέων έχουν διαφορετική RNG consumption. AST-work δεν περιλαμβάνει CPU για filtering, sampling και distance evaluations. Δεν υπάρχουν ανεξάρτητα replication seeds, seed-cluster intervals ή ελεγχόμενο cost-matched ablation του Hamming heuristic. Δεν συμπεραίνουμε ότι semantic diversification γενικώς δεν λειτουργεί.

**Gate:** tests PASS, diagnostic diversification PASS, recall improvement **FAIL**, E12 autonomous acceptance **NO-GO**. Επόμενο προτεινόμενο βήμα E20: χαμηλού κόστους bounded-depth synthesis/portfolio με προδιαγεγραμμένη κατανομή budget, explicit πραγματικό AST cost και πλήρες κόστος επιλογής candidates. Οι κανόνες πρέπει να επιλεγούν χωρίς χρήση των E19 test labels και να αξιολογηθούν σε νέα held-out seeds.


### E20 — Budget-Efficient Synthesis (2026-12-07)

- Code `d50bca8`, tests `1c7a1ee`. Ο χρήστης εκτέλεσε **255 tests OK σε 1.891s** και ολοκλήρωσε το benchmark.
- Plain έναντι portfolio_random και portfolio_diverse: κοινό deterministic prefix με 80% του AST-work cap, exploration στο υπόλοιπο πραγματικό budget, max expanded AST cost 9 για exploratory candidates. Cheapest representative replacement, shared semantic dictionary.
- Seeds 21000–21005, 8000 AST-work, 2000 attempts. Paired recall, new/lost targets και signatures, wall-clock search time, distance checks. Training cost excluded. Random/diverse use same sampling rule, different partner selection; trajectories may diverge.
- 80/20 split και cap 9 είναι προδιαγεγραμμένες exploratory επιλογές, όχι validated optimum. Δεν υπάρχει independent replication ή formal risk guarantee. E12 NO-GO.
- Output `results_e20_budget_efficient.json` επιβεβαιώθηκε από το Terminal. Το πλήρες JSON δεν έχει ελεγχθεί ανεξάρτητα. Benchmark completed· recall gain FAIL.


### E20 — Αποτελέσματα Terminal (2026-12-07)

**Πηγή:** αναφερθείσα έξοδος του χρήστη: `Ran 255 tests in 1.891s — OK`, επιτυχής ολοκλήρωση `run_e20_budget_efficient.py`, και `Full results: results_e20_budget_efficient.json`. Χωρίς ανεξάρτητο rerun ή επιθεώρηση του πλήρους JSON.

| Family | Policy | Recall | New vs plain | Lost vs plain |
|---|---|---:|---:|---:|
| shifted | plain | 0.3667 | 0 | 0 |
| shifted | portfolio_random | 0.3278 | 3 | 10 |
| shifted | portfolio_diverse | 0.3222 | 1 | 9 |
| bitvector_grammar | plain | 0.5500 | 0 | 0 |
| bitvector_grammar | portfolio_random | 0.5278 | 3 | 7 |
| bitvector_grammar | portfolio_diverse | 0.5111 | 0 | 7 |

| Policy | Mean work | Attempts | Unique | Duplicates | Base work | Explore attempts | Hamming checks | Seconds | New signatures | Lost signatures |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain | 7995 | 1471 | 440 | 1031 | 7995 | 0 | 0 | 0.001477 | 0 | 0 |
| portfolio_random | 7999.666667 | 1406 | 449 | 957 | 6399 | 201 | 0 | 0.00498 | 67.333333 | 58.333333 |
| portfolio_diverse | 7999.666667 | 1409.5 | 404.166667 | 1005.333333 | 6399 | 204.5 | 1304.333333 | 0.005003 | 23.833333 | 59.666667 |

**Συμπέρασμα:** Random portfolio αυξάνει τις unique Boolean signatures κατά μέσο όρο +9 (+2.05%) με ~ίσο AST-work, αλλά χάνει περισσότερα target hits από όσα κερδίζει και στις δύο οικογένειες. Diverse portfolio υπολείπεται και σε signatures και σε recall. Τα timings μικρής διάρκειας είναι exploratory, χωρίς repeated timing / CI.

**Source inspection:** E20 `frontier()` uses a shared dictionary `programs` και deterministic prefix 80%, followed by stochastic sampling. Το budget/attempt cap εφαρμόζεται και στους δύο βρόχους. Το `seconds` καλύπτει την παραγωγή frontier, όχι training/target scoring. Στο `portfolio_random` η επιλογή από sample 8 candidates δεν είναι ομοιόμορφο random από *όλο* το feasible set υπό απαραίτητα ίδια κατανάλωση RNG με diverse· χρειάζεται controlled ablation. Το fixed 80/20 split δεν είναι tuned σε validation data. Σύγκριση plain vs portfolio αλλάζει ταυτόχρονα την κατανομή work και τον search policy· δεν απομονώνει αιτιώδη αποτελέσματα.

**Gate:** 255 tests PASS, exploration/unique gain PASS μόνο για random, recall improvement **FAIL**. E12 autonomous acceptance **NO-GO**. Πριν από νέο adaptive policy, προτεραιότητα σε strict held-out evaluation, seed-cluster intervals, και analysis της κατανομής target AST cost / semantic coverage. Δεν ισχυριζόμαστε γενίκευση.


### E21 — Target Distribution & Frontier Audit (2026-12-07)

- Code `717f508`, tests `d870d8d`. Εκτέλεση εκκρεμεί.
- Frozen E20 policies, seeds 22000–22011, 30 targets ανά family/seed, 8000 AST-work / 2000 attempts. Frontier generation πριν την πρόσβαση στα targets.
- Post-hoc strata: source AST cost, Boolean support (essential variables), truth-table popcount, minimum semantic AST cost through exhaustive cost-7 enumeration (right-censored >7). Oracle diagnostic only, never used in search.
- Paired seed-cluster bootstrap 2000 draws for recall differences vs plain, exploratory 95% percentile intervals. Report distinct Boolean targets. Fresh seed IDs do not ensure semantic disjointness. Bitvector grammar scored as Boolean membership, not actual 8-bit execution. No multiplicity correction; oracle compute excluded from search budget.
- Output `results_e21_target_audit.json`. Tests and benchmark pending. E12 NO-GO.


### E21 — Αποτελέσματα (2026-12-07)

- User terminal: 260 tests OK σε 1.959s, results_e21_target_audit.json. Δεν έγινε ανεξάρτητο rerun.
- Shifted 360 targets (300 distinct): plain 112/360, random 100/360 (new 1 lost 13), diverse 99/360 (new 0 lost 13).
- Bitvector grammar 360 targets (270 distinct): plain 200/360, random 190/360 (new 7 lost 17), diverse 189/360 (new 3 lost 14).
- Paired seed bootstrap 95% delta intervals: shifted random [-0.05278,-0.01389], diverse [-0.04722,-0.025]; bitvector random [-0.05,-0.00278], diverse [-0.06111,-0.00556]. Exploratory, not formal guarantees.
- Combined plain support 0: 23/23, 1:17/17, 2:110/110, 3:162/297, 4:0/273. Minimum semantic cost 1–5:177/177, 6:135/141, 7:0/67, >7:0/335. Cost oracle censored above 7.
- Portfolio sacrifices cost-6 coverage for sparse higher-cost gains. E21 diagnostic PASS; E20 policy recall regression replicated. E12 autonomous acceptance NO-GO.
- Proposed E22: deterministic semantic deduplication/pruning before AST construction, charge all considered candidates and measure repeated wall time; verify complete low-cost layers and support-4 recall on fresh seeds. No target access during generation. Compare under both original AST-work and actual compute metrics; do not claim equivalence of budgets.


### E22 — Semantic Pruning (2026-12-07)

- Code `b302185`, tests `15e18c3`. Εκτέλεση εκκρεμεί.
- Lazy cost-layer enumeration, plain control, precheck_same_charge, precheck_discount. Semantic duplicate check before AST construction. Same-charge frontier equality and legacy baseline equality tests. Discount charges duplicate offers 1 unit, novel offers expanded AST cost; not equivalent to original AST-work budget.
- Seeds 23000–23011, 720 targets, 8000 proxy units, 2000 accepted offers, max cost 9. 21 repeated timings per policy, median; plain also precomputes signatures, not legacy timing. Counts exclude rejected terminal offer and loop overhead; wall time includes them. Oracle checks complete layers through cost 7. Support-4 recall and paired seed bootstrap.
- No target access during enumeration. Synthetic Boolean membership only; no independent execution yet. Output results_e22_semantic_pruning.json. E12 NO-GO.


### E22 — Αποτελέσματα Mac mini (2026-12-14)

- User terminal: 266 tests OK (1.325s), benchmark completed, JSON 197K; no independent rerun or full JSON inspection.
- Plain / same-charge / discount: unique 440/440/526, attempts 1471/1471/2000, AST-work 7995/2372/2936, median seconds 0.000889583/0.000448/0.000540833. Complete layers 5/5/6. Discount reaches attempt cap with proxy work 4410/8000.
- Shifted recall 119/360 for all; bitvector grammar 193/360 plain and same-charge, 208/360 discount (+15, no losses), paired delta interval [0.025,0.05833]. Support-4 0/267 across families. Boolean membership only.
- Same-charge equivalence and construction efficiency PASS; discount partial recall gain PASS, support-4 FAIL. Timings exploratory, proxy budgets not equivalent. E12 NO-GO.
- Proposed E23: isolate attempt cap with target-blind cap sweep, report complete layers, actual time, semantic checks and AST work; preserve E22 configuration and use fresh evaluation seeds. No claim of independent semantic holdout.


### E23 — Attempt-Cap Scaling: Mac mini results (2026-12-14)

- Terminal: 268 tests OK in 1.389s; benchmark completed, output `results_e23_attempt_scaling.json` 231K. Full JSON not independently inspected or committed; results are reported by the user.
- Fixed discount proxy budget 8000 and E22 frontier implementation; cap sweep [2000,4000,8000,16000,32000], seeds 24000–24011, 360 targets per family, 21 repeated timing runs per cap.
- Cap 2000: attempts 2000, work 4410, unique 526, constructed 526, AST-work 2936, complete layer 6, median 0.00051925s.
- Caps 4000–32000: attempts 3953, work 7995, unique 798, constructed 798, AST-work 4840, complete layer 6, median approximately 0.00100s; budget now binds.
- Shifted recall 116/360 (0.32222) → 148/360 (0.41111); +32 hits, 0 lost; support-4 0/174 → 1/174; seed-cluster exploratory delta interval [0.06111,0.11667].
- Bitvector grammar recall 222/360 (0.61667) → 244/360 (0.67778); +22 hits, 0 lost; support-4 0/95 → 7/95; exploratory delta interval [0.04167,0.07778].
- Conclusion: attempt cap is binding at 2000, proxy budget binds at ~3953 offers, no gains from caps above 4000 at same budget. Conditional expansion PASS; high-order support remains low (8/269). Complete layer remains 6. E12 autonomous acceptance NO-GO.
- Caveats: fresh seed IDs do not ensure semantic independence, no multiplicity correction, deterministic frontier makes target-level gains across this benchmark non-independent; latency measured with fixed cap order; proxy charges are not CPU-equivalent; only Boolean membership for bitvector grammar; E23 result JSON still local to Mac mini.
- Next: E24 should vary proxy work budget under cap sufficiently high, record completed layers and first support-4 coverage, compare AST work / timings and test strict budget accounting. Avoid overclaiming generalization.


### E24 — Budget Scaling: Mac mini results (2026-12-14)

- Terminal output: 270 unit tests OK in 1.478s; experiment completed; local `results_e24_budget_scaling.json` ~232 KB. Full JSON not independently inspected or committed; results are reported by user.
- Fresh seeds 25000–25011; 360 synthetic targets per family, 21 time trials per budget. `precheck_discount`; budget sweep 8k/16k/32k/64k/128k; attempt cap 128000; max_cost 9.
- Unique signatures 798/1522/2604/4380/4500; completed_cost 6/7/8/8/9; work 7995/16000/31992/64000/66068; attempts 3953/6985/15175/32975/34083; median seconds 0.000996667/0.001847/0.003670125/0.007491916/0.007656417.
- Shifted recall 139/360 (38.61%), 179/360 (49.72%), 237/360 (65.83%), 264/360 (73.33%), 264/360. Support-4 hits 1/188,18/188,65/188,92/188,92/188.
- Bitvector grammar recall 240/360 (66.67%),288/360 (80.00%),311/360 (86.39%),322/360 (89.44%),322/360. Support-4 hits 8/100,31/100,52/100,63/100,63/100. No baseline hits lost across sweep.
- All oracle completeness checks reported true up to cost 7. Cost layers 8–9 were NOT independently checked against oracle. `completed_cost=9` means code finished traversal of its own generated frontier, not full semantic completeness for all programs of size 9.
- The 128k run ends early at work 66068 because max_cost=9, not because of budget/attempt cap; max_cost ceiling is the next explicit bottleneck.
- Limitation: target distribution is synthetic, fixed deterministic frontier repeated across seeds, Boolean-membership semantics for bitvector grammar, bootstrap intervals exploratory, no independent generalization or autonomous acceptance; E12 remains NO-GO.
- Next: a controlled max_cost sweep (9/10/11) with budget and attempt cap safeguards, explicit resource reporting, and complete-layer verification at least through cost 7, ideally independent oracle for added layers if tractable. Check whether frontier actually expands at cost 10/11 and whether support-4 recall increases; investigate semantic representability ceiling vs target distribution. Avoid uncontrolled combinatorial blow-up.


### E25 — AST Cost Ceiling Expansion (reported 2026-12-14)

- Mac mini terminal: 273 tests OK in 1.676 s; E25 JSON produced locally (`results_e25_depth_expansion.json`, 189 KB). Full JSON was not uploaded or independently audited.
- E25 12 synthetic evaluation seeds 26000–26011, 360 targets per family; cost ceilings 9/10/11, budget 1,000,000 discounted proxy units and attempt cap 1,000,000.
- Unique Boolean truth tables: 4500 / 10264 / 17481 (out of 65536), work: 66068 / 179822 / 387728, attempts: 34083 / 95961 / 231697, AST-work 36485 / 94125 / 173512, median seconds .007971375 / .020565750 / .046676958. All three completed their configured ceiling; neither cap binds.
- Shifted recall: 277/360 (76.944%), 302/360 (83.889%), 328/360 (91.111%). Support-4: 104/186 (55.91%), 128/186 (68.82%), 154/186 (82.80%).
- Bitvector grammar recall: 313/360 (86.944%), 341/360 (94.722%), 355/360 (98.611%). Support-4: 57/104 (54.81%), 85/104 (81.73%), 99/104 (95.19%). All frontier comparisons nested, zero lost baseline hits.
- Cost 11 coverage of entire Boolean four-input space: 17481/65536 = 26.675%. This is coverage of truth tables only, not universal program synthesis or true 8-bit bitvector semantics.
- Oracle independently checks complete layers only to cost 7; `completed_cost=11` is internal traversal completion not external completeness proof for cost 8–11. The search uses semantic deduplication and representative-only construction, which must be audited for completeness/shortest-cost guarantees at higher costs.
- Interpretation: Strong within-grammar synthetic frontier expansion; no E12 autonomous acceptance improvement proven (NO-GO). Fresh seeds are not guaranteed semantic holdout. Next highest-value step is semantic audit of unseen truth tables and independent oracle/cost minimality checks before simply increasing max_cost.


### E26 — Independent Semantic Completeness & Minimality Audit (Mac mini, 2026-12-14)

- User-provided terminal output: 276 tests OK (1.712 s). `results_e26_completeness_audit.json` 2.6 KB generated locally; not independently downloaded/replayed.
- E26 independent exact-size truth-table dynamic programming oracle (no global semantic pruning or production AST constructors) agrees with production frontier at every cumulative cost 1–11. All eleven layers: 0 missing and 0 extra functions. Minimality mismatches 0, `pass_audit=True`. Independent oracle generation time ~0.02834 s.
- Cumulative oracle/production unique by cost: 1=6, 2=10, 3=28, 4=70, 5=154, 6=478, 7=893, 8=2376, 9=4500, 10=10264, 11=17481. Exact-size counts: 6, 6, 28, 52, 154, 394, 893, 2129, 4500, 9838, 17481.
- Minimum cost histogram: 1:6, 2:4, 3:18, 4:42, 5:84, 6:324, 7:415, 8:1483, 9:2124, 10:5764, 11:7217. Covered by support 0:2, 1:8, 2:60, 3:872, 4:16539. Uncovered: support 4 only, 48055. Thus all support <=3 truth tables are present by cost 11.
- Scope: Boolean truth tables on four variables, fixed constructors AND/OR/XOR/NOT/constants and AST-cost definition. Independent implementation shares grammar semantics, not an external proof of arbitrary-program synthesis. E12 autonomous acceptance still NO-GO.
- Research decision: E26 within-grammar semantic correctness PASS. Next: targeted study of complexity/support-4 uncovered functions and resource scaling and independent semantic benchmarks; do not generalize to true 8-bit bitvector execution.


### E27 — Exhaustive Complexity Frontier Census (Mac mini, 2026-12-14)

- User terminal: 279 tests OK (2.230 s), `results_e27_complexity_frontier.json` generated locally (~5.2 MB). Full row-level JSON not independently inspected or committed; stdout summary inspected.
- Exhaustive support-4 census without sampling: 64,594 targets; 16,539 represented with minimum AST cost <=11; 48,055 right-censored (true minimal AST cost >11 in the audited Boolean grammar).
- Algebraic degree strata: degree1=2/2 (100%), degree2=1256/1616 (77.72%), degree3=8390/30208 (27.77%), degree4=6891/32768 (21.03%).
- Nonlinearity strata coverage: 0=2/2, 1=380/512 (74.22%), 2=2398/3328 (72.06%), 3=4687/17920 (26.16%), 4=6600/27600 (23.91%), 5=1824/14336 (12.72%), 6=648/896 (72.32%); nonmonotone relationship.
- ANF term count coverage: terms 1-3=100%; 4=93.34%; 5=71.28%; 6=44.40%; 7=25.38%; 8=16.47%; 9=12.49%; 10=11.28%; 11=10.26%; then increases 12=13.74%, 13=23.93%, 14=37.5%, 15=68.75%, 16=100%. Thus term count alone is nonmonotonic and cannot proxy minimum AST cost.
- Hamming weight 1 and 15 both 100% covered, weight 7=17.43%, weight 9=16.66%, and weight 8=26.74%. Compositional/Boolean symmetry may explain descriptive trends but not causally verified.
- Observed cost means computed *only for covered functions*; do not treat as true means of all bins due to right censoring. Study concerns 4-variable Boolean truth tables, not genuine bitvector semantics.
- Decision: E27 diagnostic PASS; prioritize controlled E28 comparisons of algebraic factorization, Shannon cofactoring, and compositional reuse with a common cost model, executable witnesses, and exact truth-table checks; use held-out stratified target comparisons and avoid confusing compression with reduced AST cost.


### E28 — Fix evaluator / remote Mac mini failure (2026-12-15)

- User remote Mac mini GitHub pull to f6ef23b succeeded. Test suite: 282 tests run, three errors: test_benchmark, test_reuse, test_witnesses. All fail at E28 `evaluate()` because `p.op.startswith("x")` incorrectly treats `xor` as a variable and attempts `int("or")`. Subsequent benchmark command did NOT run due to shell `set -e`.
- Fix commit `9c85052`: restrict variable recognition to x0,x1,x2,x3. Regression test commit `5adcdc4`: test_xor_not_parsed_as_variable. These commits have not yet been rerun on Mac mini; no claim of tests passing after fix.
- Next: git pull and execute all tests before selected E28 benchmark; confirm no conflicting result JSON before running because E28 uses exclusive-create and fails if output exists. E12 autonomous acceptance NO-GO.


### E28 — Επιβεβαιωμένα αποτελέσματα Mac mini (2026-12-15)

- Μετά το fix `9c85052` και regression test `5adcdc4`: user terminal `Ran 283 tests in 2.358s`, `OK`. E28 benchmark ολοκληρώθηκε (`===== COMPLETE =====`), το τοπικό αρχείο `experiments/e06/results_e28_compositional.json` δημιουργήθηκε, 113 KB. Δεν έχει επιθεωρηθεί το row-level JSON ή γίνει ανεξάρτητο rerun.
- E28 εξετάζει 360 επιλεγμένα συνθετικά 4-variable Boolean truth-table targets, stratified across algebraic degrees (όχι population-weighted): factorization 360/360, Shannon 360/360, library XOR reuse 238/360 (66.11%).
- AST costs **μόνο επί επιτυχών προγραμμάτων**: factor mean 21.6667, Shannon 27.2333, reuse 13.10084. <=15: factor 38, Shannon 1, reuse 238. <=21: factor 206, Shannon 35, reuse 238. Reuse 122 missing, so mean-cost comparisons biased by different coverage.
- Reported accumulated synthesis seconds: factor 0.01026267, Shannon 0.02105546, reuse 0.01140554; 893-entry library setup 0.00448971 sec excluded. Warm caches and different search work mean time comparisons are descriptive only.
- Witness validation includes cost=AST node count, truth-table equality and per-input evaluation on all 16 Boolean assignments; sampled targets were from truth tables uncovered at cost <=11 in the E26 oracle. Thus factorization/Shannon produce valid programs for these *fully specified* targets, NOT observational learning from partial examples nor proof of minimum cost, real-world generalization, or real 8-bit bitvector synthesis.
- Conclusion E28 within-benchmark constructive witness generation PASS; factorization has lower mean cost than Shannon among their common fully covered targets; reuse has limited coverage but smaller solutions on its successful subset. Next E29: paired per-target cost comparisons on common successes, combined minimum-cost policy, transparent library setup and warm/cold timing, additional stratified held-out seeds, and verify complete row JSON; E12 autonomous acceptance NO-GO.


### E29 — Hybrid Compositional Synthesis (2026-12-15)

- Code `3f2d589`, tests `bbf0bfb`, order-independent test fix `dfaf0a5`. Execution pending.
- Original design requested three seeds 29000–29002, 120 targets per degree 2/3/4 per seed (1080); **not feasible for unique degree-2 targets** after E28 exclusion. E27 census has only 360 uncovered degree-2 tables, E28 excluded 120, leaving 240, whereas 360 new were requested. Fixed E29 uses a balanced per-degree quota across seeds, expected 80 degree-2 + 120 degree-3 + 120 degree-4 per seed (320/seed, **960 total**, pending runtime verification). Strictly distinct from reconstructed default E28 sample and from other E29 seeds; not necessarily from all earlier experiments. Full truth table supplied.
- Validate all candidate witnesses; deterministic minimum cost selection with ties factor, Shannon, reuse. Paired savings on common successes, strict wins, threshold coverage and degree strata. Minimum among candidates guaranteed, not global optimum.
- Warm per-seed caches vs per-target cold factor/Shannon caches, resident library in both; setup reported separately. Timing includes validation and summed component durations plus selection overhead, not end-to-end wall time. No independent execution or external replication. Output results_e29_hybrid.json exclusive create. E12 NO-GO.


### E29 — Fix finite-stratum oversampling (2026-12-15)

- User remote Mac mini `git pull` completed, all 287 tests passed (2.598 s), but the main E29 benchmark crashed in `random.sample` with `ValueError: Sample larger than population or is negative` at seed-dependent sampling. No E29 benchmark results or output JSON were reported.
- Root cause: degree-2 uncovered population 360, 120 reconstructed E28 targets excluded, leaving only 240 unique degree-2 tables for three E29 seeds. Requested 3×120=360 distinct degree-2 targets impossible. Original E29 small unit tests used n_per_degree=2 and missed this boundary.
- Implementation fix commit `76ef672`: compute fixed feasible per-degree quotas before benchmark; fail explicitly if no target in a degree; add `sampling` metadata and stdout; expected 3×(80 degree2 + 120 degree3 + 120 degree4)=960 distinct E29 targets instead of claimed 1080. No repeated targets, and degree distribution is no longer equal; macro averaged metrics must account for this. Regression tests commit `9369d54` cover quota bound, per-seed disjointness and explicit oversampling failure.
- After fix execution pending; 289 expected tests, benchmark result yet to be verified on Mac mini. No autonomous acceptance claim; E12 remains NO-GO.


### E29 — Mac mini results, verified from user terminal (2026-12-16)

- Mac mini sync successful to `a663567`. All 289 tests ran OK in 2.604 s. Benchmark completed and wrote `experiments/e06/results_e29_hybrid.json`, 594 KB, local timestamp Dec 16 12:45 (Europe/Athens). Only terminal summary inspected; full row-level JSON not independently loaded or rerun.
- Sampling validated: requested per degree/seed 120, available after reconstructed E28 exclusion degree2=240, degree3=21698, degree4=25757; per-seed quotas 80/120/120, 960 total, **960 distinct tables**. Seeds 29000–29002. Full truth-table targets; no partial-observation inductive synthesis.
- Paired totals 960: factor 960 hits, mean AST cost **22.3416667**, <=15 **96**, <=21 **466**, hybrid cost savings **5.2395833** AST nodes, strict hybrid wins **741**. Shannon 960 hits, mean **27.2302083**, <=15 **4**, <=21 **109**, hybrid savings **10.128125**, strict wins **838**. Library XOR reuse hits **637/960**, mean **13.3799058 on hits only**, <=15=637, <=21=637, paired hybrid saving on reuse hits **0**, strict wins 0. Hybrid hits **960/960**, mean **17.1020833**, <=15 **637**, <=21 **688**. 23.45% reduction in mean AST cost vs factor on the common 960 targets; 37.19% vs Shannon. Mean reuse cost **not directly comparable** to full-coverage means.
- Hybrid selected factor **219**, Shannon **107**, reuse **634**; reuse returned programs on 637 targets but tie-break (factor, Shannon, reuse order) means reuse selected on only 634. Hybrid never strictly improved on the best returned reuse candidate; that is expected because reuse programs are cheap when available.
- Degree2 (n240): factor 17.6083, Shannon 28.4333, reuse 228 hits/mean 12.4649, hybrid 13.0167, winner factor12/shannon0/reuse228. Degree3 (n360): factor22.5278, Shannon27.0722, reuse244 hits/mean13.6311, hybrid17.1028, winner factor87/shannon30/reuse243. Degree4 (n360): factor25.3111, Shannon26.5861, reuse165 hits/mean14.2727, hybrid19.825, winner factor120/shannon77/reuse163.
- User-reported cumulative timed execution, includes witness validation, library setup excluded: warm factor 0.0663892s, Shannon 0.1035252s, reuse 0.0455556s, hybrid sum incl selection 0.2159084s; cold factor 0.1651065s, Shannon 0.4549008s, reuse 0.0461927s, hybrid 0.6666645s. Library setup 0.0045364s. Cold only clears factor/Shannon caches, not library, and timing sums per-method durations; not real end-to-end externally replicated wall clock. Hybrid incurs extra evaluation overhead.
- E29 **PASS for deterministic candidate selection and within-benchmark paired AST-cost reduction**, not evidence of globally minimal programs, general problem solving, AGI, or production reliability. All targets fully specified. Next experiment: resource-normalized adaptive method selection (e.g. reuse-first fallback), paired cost–latency/coverage tradeoff and held-out verification; full JSON review before claims about tail behaviour. E12 autonomous acceptance gate still NO-GO.


### E30 — Adaptive Hybrid Synthesis (2026-12-16)

- Code `ead6688`, tests `a791ea6`, execution pending. 720 distinct degree 3/4 targets, seeds 30000–30002, 120 per degree per seed. Reconstruct and exclude E28/E29 default samples; degree 2 exhausted, excluded. Not disjoint from all earlier experiments.
- Full evaluates reuse/factor/Shannon; reuse_first returns reuse if available else min(factor,Shannon); reuse_factor skips Shannon; adaptive returns reuse if available else factor if cost<=21 else min(factor,Shannon). Threshold fixed before evaluation, not learned. All invoked witnesses validated. Compare paired regret, equal-full count, cost thresholds, calls and warm/cold wall-clock solve durations. Resident library, setup separate, single fixed-order timing pass. No global optimum claim, fully specified Boolean targets, E12 NO-GO.
- Expected 293 tests; no independent execution yet. Output results_e30_adaptive.json exclusive create.


### E30 — Mac mini results reported (2026-12-16 12:52 Europe/Athens)

- Mac mini synchronized to `500f928`, 293 tests **OK** in 2.820 seconds. Benchmark completed and wrote `experiments/e06/results_e30_adaptive.json`, 654 KB, timestamp 2026-12-16 12:52. Summary below was supplied by user terminal; full JSON rows not independently inspected, and no independent replication.
- 720 distinct degree-3/4 Boolean targets, 360 each, seeds 30000–30002; cost<=11 and reconstructed E28/E29 samples excluded. Full truth table supplied, not partial-observation inductive synthesis.
- Full: 720/720 equal-to-baseline, mean AST **18.4763889**, within15=395, within21=473, calls=3, aggregate warm **0.1700688s**, cold **0.4977914s**.
- **Reuse-first:** 720/720 identical AST cost to full, **zero regret** for all 720, mean AST **18.4763889**, within15=395, within21=473, mean calls **1.90278**, warm **0.1106700s** (34.92% reduction), cold **0.2510896s** (49.56% reduction). This is an empirical sample result, not a proof of universal no-regret routing.
- **Reuse-factor:** mean AST **19.0680556**, equal full **614/720**, mean regret **0.5916667**, max regret **16**, within15=395, within21=456, calls **1.45139**, warm **0.0600570s**, cold **0.0939552s**. Quality deteriorates on 106 targets.
- **Adaptive (threshold 21, prespecified):** mean AST **18.4875**, equal full **715/720**, mean regret **0.0111111**, max regret **3**, within15=395, within21=473, calls **1.81806**, warm **0.1026020s**, cold **0.2227259s**. Quality deteriorates on five targets.
- Degree3 n=360: full/reuse-first mean AST **16.68056** (360/360 agreement), adaptive **16.69167** (358/360 agreement), reuse-factor **17.05** (327/360 agreement). Degree4 n=360: full/reuse-first **20.27222** (360/360 agreement), adaptive **20.28333** (357/360 agreement), reuse-factor **21.08611** (287/360 agreement).
- Library setup 0.0041272s excluded from times. Each policy has one sequential warm/cold timing pass, cache clearing differs by mode, library remains resident, policy ordering may influence warm-up and system noise; reported ~millisecond totals over 720 tasks are not statistically robust latency estimates. Do not equate aggregate timings with benchmark-independent end-to-end throughput.
- **Interpretation:** E30 PASS within-benchmark: reuse-first preserves exactly the best of the evaluated three candidates with fewer calls and lower observed aggregate time. It does NOT prove global optimality or guarantee that future reuse candidates cannot be improved by factor/Shannon. E12 autonomous acceptance NO-GO unchanged. Next E31: statistically replicated, order-balanced cost-latency evaluation; counterexamples and separate true prospective holdout; inspect row-level artifacts.


### E31 — Robustness & Counterexample Audit (2026-12-16)

- Code `5550159`, tests `0d89e68`; expected 296 tests, execution pending. Exhaustive XOR-pair census of fixed cost<=7 library, excluding exact cost<=11 frontier; compare minimum reuse pair cost against validated factor and Shannon witnesses, retain all strict counterexamples. This is exhaustive only within the specified reuse-hit domain and three algorithms, not global AST optimality.
- Fresh 240-target holdout, degree3/4 120 each, seed31000; excludes reconstructed default E28/E29/E30 samples, not all prior tasks. Eight repeats per warm/cold mode, alternate full/reuse-first order, same shuffled targets per paired repeat, report paired median time reduction, raw timings and regret. Timing before census. Library resident, setup separate, cache clearing outside measured durations. Repeated timings not independent target samples.
- Full truth tables supplied, no inductive learning; no independent execution or row-level verification yet. Output results_e31_robustness.json exclusive create. E12 NO-GO.


### E31 — Exhaustive Routing Verification

- Exhaustive audit of all 65,536 four-variable Boolean truth tables.
- Compare Full Hybrid against Reuse First.
- Record every positive-regret counterexample.
- Timing sample: 720 tables, seed 31000.
- Eight paired repetitions per cache mode, alternating policy order.
- Fully specified targets; no inductive learning.
- No claim of global AST optimality.
- E12 autonomous acceptance NO-GO remains.
- Benchmark results pending.


### E31 — Exhaustive Routing Verification Mac mini results (2026-12-16 13:01 Europe/Athens)

- Mac mini fast-forwarded from `500f928` to `64a1786` which already contained **another E31** named `run_e31_robustness.py` (code `5550159`, tests `0d89e68`). User-installed independent additional benchmark `run_e31_routing_audit.py`, tests, and ledger via push commit **`6bdaae7`**. Both E31 variants coexist; do **not** confuse their scopes or results. Entire test suite 299 tests **OK** in 3.102s. This is not a reported run of `run_e31_robustness.py`.
- Exhaustive fixed-domain routing audit on all **65,536 four-variable truth tables** using library `enumerate_programs(7)` and fixed `full` vs `reuse_first` implementations: 43,680 reuse hits, **64,895 equal AST cost**, **641 strict counterexamples (0.9781%)**, max regret **3**. First counterexample truth table 0: Full cost 1, Reuse-first cost 3, regret 2. Other early examples 8, 11, 13, 32, 35, 47, 49, 59, 64. Source user stdout, row-level 76KB result JSON not independently opened.
- 720-target uniform timing sample seed 31000, 8 alternating-order paired repeats per warm/cold mode: warm Full median **0.1325135964s**, Reuse First **0.0823276645s**, median speedup **1.61073326x**, range **1.57947125x–1.61450086x**. Cold Full **0.4626795727s**, Reuse First **0.2060259972s**, speedup median **2.24729102x**, range **2.24268135x–2.27812527x**. Setup **0.0052724160s**, excluded from timing. Fixed target set, resident library, no independent timing runs.
- Interpretation: **E31 PASS as falsification/diagnostic**: E30 zero regret on its sample does not generalize to all 65,536 truth tables. The policy's empirical speed advantage is replicated within the specified timing protocol, not hardware-independent. Relative to the full three-method baseline, no claim of global program minimality. Fully specified truth tables, E12 autonomy NO-GO.
- Next: use the **separate** `run_e31_robustness.py` experiment for degree3/4 holdout, focused XOR-pair reuse-hit census and additional timing, then design safe lower-bound/verification gate from observed counterexamples. Avoid marking that distinct experiment complete without results.

### E31 — Robustness & Counterexample Audit Mac mini results (2026-12-20)

- User-reported Mac mini run of the distinct `run_e31_robustness.py`: 299 tests OK (3.164s). Degree3/4 holdout: **240/240 equal full**, max regret **0**. Eight order-balanced paired repeats per cache mode; median time reduction **36.5945989% warm**, **49.5070469% cold** (resident library).
- Focused reuse census outside audited cost<=11 frontier: **26,775 hits** (degree2=344, degree3=15,182, degree4=11,249); **8 strict counterexamples**, all degree3, reuse cost 14 vs factor cost 13. Tables: 554, 1100, 4208, 5888, 6143, 8063, 14207, 22399. This is a different domain from the 641 counterexamples in the full E31 routing audit; do not combine the counts as if they were identical measures.
- Source: user-provided terminal output and summary, `results_e31_robustness.json` on Mac mini (32KB); raw JSON not independently opened. E31 PASS as robustness/falsification, not a universal zero-regret claim. E12 autonomous acceptance remains NO-GO.

### E32 — Verified Candidate-Cost Routing (2026-12-20)

- New independent benchmark `run_e32_verified_routing.py` and 13 tests; E28–E31 implementations unchanged. Exact scalar recurrences mirror E28 factor/Shannon simplifications and scan the existing XOR reuse library for cheapest pair, preserving E30 full tie order (reuse, factor, Shannon). Factor recurrence uses ANF bitset and Shannon recurrence uses replicated cofactors; semantic bit masks are derived from the input, without any precomputed target-answer table. Only the winning top-level AST candidate is requested, then its actual cost and truth table are validated. Recursive factor/Shannon constructor can still explore alternatives.
- Audit checks each predicted candidate cost against independently constructed E28 witnesses, validates all baseline witnesses and compares the selected AST itself against full selection (including tie order). Reproduces old E31 legacy counts: 43,680 reuse hits, 641 positive-regret cases, max regret 3. E32 PASS requires all 65,536 equal, no certificate mismatches, and min/max regret zero.
- Timing: new uniform 720-target sample seed 32000, 12 paired repeats per cache mode; all six orders of full, full-select-only, verified occur twice, with identical shuffled target batches per repeat. Timing before census; both witness and scalar caches reset at policy boundary and for each cold target. Cache clearing/library setup excluded, but scalar cost computation counted. Full-select-only control constructs all candidates and validates only the winner, isolating the cost of constructing rejected candidates from full's extra validations. No claim of independent prospective holdout (E31 covered the domain).
- Local Linux x86_64/Python 3.12.16 execution: **13/13 new tests OK**, exhaustive **65,536/65,536 equal full**, **0 certificate mismatches**, **min/max regret 0**. Winners reuse=43,039, factor=14,523, Shannon=7,974. All 641 legacy inferior selections eliminated. Local E32 `PASS_AUDIT: True`, not a Mac mini run.
- Local median paired speedups vs E30 full: **2.2757x warm**, **3.6770x cold**; vs full-select-only: **1.4677x warm**, **3.2771x cold**. Local observed speedup ranges vs full-select-only warm 1.1635–1.6064x, cold 2.8683–3.6182x. Results depend on hardware, load, cache regime, fixed grammar and library; performance not guaranteed. Mac mini full regression (expected 312 tests) and independent E32 execution pending.
- Scope: exact equality to min of three fixed candidate generators, not global AST minimality; fully specified four-variable truth tables, not general or inductive program synthesis. E12 autonomous acceptance NO-GO remains unchanged.


### E31-B — Existing artifact reanalysis on Mac mini (user terminal, 2026-12-31)

- Mac mini synchronized at `e3cd3c5`; entire test suite **312 tests OK** in **3.319s**. `results_e31_robustness.json` already existed (32KB, timestamp **2026-12-20 12:41**) and was **preserved, not regenerated**. The subsequent Python script loaded existing JSON and reported the metrics below. This is not a new experimental replication.
- Reanalysis: fixed XOR reuse-hit census outside exact cost<=11 frontier: **26,775 targets**, **8** strict counterexamples (**0.029879%**), all degree3, regret **1** (reuse cost14, factor13). Tables **554, 1100, 4208, 5888, 6143, 8063, 14207, 22399**. No counterexample within this census for degree2 or 4.
- Degree3/4 holdout: **240/240** same AST cost as Full, **max regret 0**. Eight repeated paired order-balanced timings per cache mode; median time reduction **36.5946% warm**, **49.5070% cold** on the saved artifact.
- Scope distinction: full-domain E31-A found 641 counterexamples across all 65536 tables, whereas E31-B excludes the <=11 frontier and restricts to reuse hits. They measure different populations; no contradiction. The original E31-B benchmark is documented as executed on 2026-12-20; 2026-12-31 only reanalyzed the existing file.
- E32 source/tests already present in branch at `e3cd3c5` and independently inspected using GitHub. Ledger records Linux x86_64 local exhaustive PASS and 13 new tests, but **Mac mini E32 benchmark execution not yet reported**. Next action: run current E32 after tests, preserving pre-existing results, then record Mac mini outputs. E12 autonomous acceptance NO-GO.
